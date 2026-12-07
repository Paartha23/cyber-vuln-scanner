
document.addEventListener("DOMContentLoaded", function () {

    const scanBtn = document.getElementById("scan-btn");
    const urlInput = document.getElementById("url-input");
    const errorMessage = document.getElementById("error-message");

    const form = scanBtn.closest("form");

    form.addEventListener("submit", function (event) {

        let url = urlInput.value.trim();

        // Add HTTPS if the user hasn't specified a protocol.
        if (!/^https?:\/\//i.test(url)) {
            url = "https://" + url;
        }

        try {
            const parsedURL = new URL(url);

            // Allow only HTTP and HTTPS.
            if (!["http:", "https:"].includes(parsedURL.protocol)) {
                throw new Error("Invalid protocol");
            }

            // Reject URLs containing embedded credentials.
            if (parsedURL.username || parsedURL.password) {
                throw new Error("Credentials are not allowed in URLs");
            }

            // Ensure a hostname exists.
            if (!parsedURL.hostname) {
                throw new Error("Missing hostname");
            }

            // Normalize the URL in the input field.
            urlInput.value = url;

            errorMessage.style.display = "none";

        } catch (error) {

            errorMessage.textContent =
                "❌ Invalid URL. Please enter a valid HTTP or HTTPS URL.";

            errorMessage.style.display = "block";

            event.preventDefault();
        }

    });

});
