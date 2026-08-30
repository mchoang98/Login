const API_BASE_URL =
    "http://127.0.0.1:5000/api";


const forgotForm =
    document.getElementById("forgot-form");

const forgotButton =
    document.getElementById("forgot-button");

const backButton =
    document.getElementById("back-button");

const messageElement =
    document.getElementById("forgot-message");


forgotForm.addEventListener(
    "submit",
    handleForgotPassword
);


backButton.addEventListener(
    "click",
    () => {

        window.location.href =
            "../login/login.html";

    }
);


async function handleForgotPassword(event) {

    event.preventDefault();

    clearMessage();


    const email =
        document
            .getElementById("email")
            .value
            .trim();


    if (!email) {

        showMessage(
            "Vui lòng nhập email.",
            true
        );

        return;
    }


    try {

        setLoading(true);


        const response = await fetch(
            `${API_BASE_URL}/forgot-password`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    email
                })
            }
        );


        const data =
            await response.json();


        if (!response.ok) {

            showMessage(
                data.message ||
                "Không thể gửi yêu cầu.",
                true
            );

            return;
        }


        /*
         * Không nên cho biết email
         * có tồn tại hay không.
         */

        showMessage(
            "Nếu email tồn tại trong hệ thống, liên kết đặt lại mật khẩu sẽ được gửi đến email của bạn.",
            false
        );


    } catch (error) {

        console.error(
            "Forgot password error:",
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


function showMessage(
    message,
    isError = false
) {

    messageElement.textContent =
        message;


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

    forgotButton.disabled =
        isLoading;


    forgotButton.textContent =
        isLoading
            ? "Đang gửi..."
            : "Gửi liên kết";

}