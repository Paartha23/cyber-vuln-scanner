
import requests
import secrets
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

# Configuration
REQUEST_TIMEOUT = 10
MAX_RESPONSE_SIZE = 1_000_000  # 1 MB


def validate_url(url):
    """Validate the target URL before scanning."""
    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are supported.")

    if not parsed.netloc or not parsed.hostname:
        raise ValueError("Invalid URL.")

    if parsed.username or parsed.password:
        raise ValueError("URLs containing credentials are not supported.")

    return parsed


def get_response_text(response):
    """Read a limited amount of response content."""
    content = bytearray()

    for chunk in response.iter_content(chunk_size=8192):
        content.extend(chunk)

        if len(content) > MAX_RESPONSE_SIZE:
            raise ValueError("Response exceeded the 1 MB scanning limit.")

    return content.decode(response.encoding or "utf-8", errors="replace")


def scan_xss(url):
    """
    Check whether unique test markers are reflected in URL parameters.

    Reflection is an indicator, not proof of executable XSS.
    """

    findings = []

    try:
        parsed_url = validate_url(url)
    except ValueError as error:
        return [{
            "type": "error",
            "message": str(error)
        }]

    query_params = parse_qs(
        parsed_url.query,
        keep_blank_values=True
    )

    if not query_params:
        return [{
            "type": "info",
            "message": "No URL query parameters found to test."
        }]

    print("\n[+] Starting XSS reflection scan...")

    for param in query_params:

        # Generate a unique, harmless test marker.
        marker = "xss_probe_" + secrets.token_hex(6)

        # Preserve the original parameter values.
        test_params = {
            key: values.copy()
            for key, values in query_params.items()
        }

        # Replace one value at a time.
        test_params[param][0] = marker

        test_query = urlencode(test_params, doseq=True)

        test_url = urlunparse(
            parsed_url._replace(query=test_query)
        )

        print(f"[*] Testing parameter: {param}")

        try:
            response = requests.get(
                test_url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True,
                headers={
                    "User-Agent": "CyberVulnScanner/1.0"
                }
            )

            try:
                response_text = get_response_text(response)
                status_code = response.status_code
            finally:
                response.close()

            if marker in response_text:

                finding = {
                    "type": "potential_xss",
                    "parameter": param,
                    "severity": "Medium",
                    "status": "Reflected input detected",
                    "evidence": marker,
                    "url": test_url,
                    "description": (
                        "The supplied test marker was found in the "
                        "HTTP response. Further browser-based testing "
                        "is required to determine whether it creates "
                        "an executable XSS vulnerability."
                    )
                }

                findings.append(finding)

                print(
                    f"[!] Reflected input detected in parameter: {param}"
                )

            else:
                print(
                    f"[-] No reflection detected in parameter: {param}"
                )

        except requests.RequestException as error:
            findings.append({
                "type": "error",
                "parameter": param,
                "message": str(error)
            })

        except ValueError as error:
            findings.append({
                "type": "error",
                "parameter": param,
                "message": str(error)
            })

    if not any(f.get("type") == "potential_xss" for f in findings):
        findings.append({
            "type": "info",
            "message": "No reflected test markers were detected."
        })

    print("[+] XSS reflection scan completed.")

    return findings
