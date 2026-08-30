const API_BASE_URL = "http://127.0.0.1:5000/api";

const loginForm = document.getElementById("login-form");
const loginButton = document.getElementById("login-button");
const messageElement = document.getElementById("login-message");


loginForm.addEventListener("submit", handleLogin);


async function handleLogin(event) {
    event.preventDefault();

    clearMessage();

    const email = document
        .getElementById("email")
        .value
        .trim();

    const password = document
        .getElementById("password")
        .value;

    const rememberMe = document
        .getElementById("remember-me")
        .checked;


    if (!email || !password) {
        showMessage(
            "Vui lòng nhập email và mật khẩu.",
            true
        );

        return;
    }


    try {
        setLoading(true);

        const response = await fetch(
            `${API_BASE_URL}/login`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email,
                    password,
                    remember_me: rememberMe
                })
            }
        );


        const data = await response.json();


        if (!response.ok) {
            showMessage(
                data.message || "Đăng nhập thất bại.",
                true
            );

            return;
        }


        /*
         * Nếu backend dùng JWT:
         *
         * localStorage.setItem(
         *     "access_token",
         *     data.access_token
         * );
         *
         * Nhưng tốt hơn là Flask dùng HttpOnly cookie.
         */


        localStorage.setItem("users", JSON.stringify(data.user));

        window.location.href =
            "/frontend/components/home/index.html";

    } catch (error) {

        console.error(
            "Login error:",
            error
        );

        showMessage(
            "Không thể kết nối đến máy chủ.",
            true
        );

    } finally {

        setLoading(false);

    }
}


function showMessage(message, isError = false) {
    messageElement.textContent = message;

    messageElement.classList.toggle(
        "error",
        isError
    );

    messageElement.classList.toggle(
        "success",
        !isError
    );
}


function clearMessage() {
    messageElement.textContent = "";

    messageElement.classList.remove(
        "error",
        "success"
    );
}


function setLoading(isLoading) {
    loginButton.disabled = isLoading;

    loginButton.textContent =
        isLoading
            ? "Đang đăng nhập..."
            : "Đăng nhập";
}
