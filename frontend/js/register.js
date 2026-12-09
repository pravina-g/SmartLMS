
const API_BASE_URL = "http://localhost:5000";

const registerForm = document.getElementById("registerForm");
const registerButton = document.getElementById("registerButton");
const message = document.getElementById("message");

registerForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const name = document.getElementById("name").value.trim();
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    message.textContent = "";
    message.style.color = "#dc2626";

    registerButton.disabled = true;
    registerButton.textContent = "Creating account...";

    try {
        const response = await fetch(
            `${API_BASE_URL}/api/users/register`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name: name,
                    email: email,
                    password: password
                })
            }
        );

        const responseText = await response.text();

        let data = {};

        try {
            data = responseText ? JSON.parse(responseText) : {};
        } catch {
            data = {};
        }

        if (!response.ok) {
            throw new Error(
                typeof data === "string"
                    ? data
                    : data.message || "Registration failed."
            );
        }

        message.style.color = "#15803d";
        message.textContent =
            "Account created successfully! Redirecting to login...";

        registerForm.reset();

        setTimeout(function () {
            window.location.href = "index.html";
        }, 1500);

    } catch (error) {
        message.style.color = "#dc2626";

        if (error instanceof TypeError) {
            message.textContent =
                "Cannot connect to the server. Check whether the backend is running.";
        } else {
            message.textContent = error.message;
        }
    } finally {
        registerButton.disabled = false;
        registerButton.textContent = "Create Account";
    }
});
