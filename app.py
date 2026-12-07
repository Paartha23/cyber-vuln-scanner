
from flask import Flask, render_template, request
from scanner.tech_stack_detector import detect_tech_stack
from scanner.security_header_scanner import scan_security_headers
from scanner.xss_scanner import scan_xss

app = Flask(__name__)

@app.route('/xss-test')
def xss_test():
    value = request.args.get('q', '')

    # Deliberately reflects input for local scanner testing.
    return f"<html><body><h1>Search Result: {value}</h1></body></html>"


@app.route('/frameworks')
def frameworks():
    return render_template('frameworks.html')


@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'POST':

        url = request.form.get('url', '').strip()

        if not url:
            return render_template(
                'index.html',
                results=None,
                error="Please enter a URL."
            )

        try:
            results = {
                'url': url,
                'tech_stack': detect_tech_stack(url),
                'headers': scan_security_headers(url),
                'xss': scan_xss(url)
            }

            return render_template(
                'result.html',
                url=results['url'],
                headers=results['tech_stack'],
                security_headers=results['headers'],
                xss_result=results['xss'],
                report_path=None
            )

        except Exception as error:
            return render_template(
                'index.html',
                results=None,
                error=f"Scan failed: {error}"
            )

    return render_template('index.html', results=None)


if __name__ == '__main__':
    app.run(debug=True)
