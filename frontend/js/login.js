const API_BASE_URL = "http://localhost:5000";

const loginForm = document.getElementById("loginForm");
const loginButton = document.getElementById("loginButton");
const message = document.getElementById("message");

loginForm.addEventListener("submit", async function (event) {
    console.log("Login form submit handler triggered");
    
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    message.textContent = "";
    message.style.color = "#dc2626";
    loginButton.disabled = true;
    loginButton.textContent = "Logging in...";

    try {
        const response = await fetch(`${API_BASE_URL}/api/users/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email: email,
                password: password
            })
        });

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
                    : data.message || "Login failed. Check your credentials."
            );
        }

        if (!data.token) {
            throw new Error("Login response did not contain an authentication token.");
        }

        sessionStorage.setItem("smartlms_token", data.token);
        sessionStorage.setItem("smartlms_name", data.name || "");
        sessionStorage.setItem("smartlms_email", data.email || "");
        sessionStorage.setItem("smartlms_role", data.role || "STUDENT");

        message.style.color = "#15803d";
        message.textContent = "Login successful! Opening dashboard...";

        window.location.href = "dashboard.html";

    } catch (error) {
        message.style.color = "#dc2626";

        if (error instanceof TypeError) {
            message.textContent =
                "Cannot connect to the server. Make sure the backend is running.";
        } else {
            message.textContent = error.message;
        }
    } finally {
        loginButton.disabled = false;
        loginButton.textContent = "Login";
    }
});
