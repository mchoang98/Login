const API_BASE_URL = "http://127.0.0.1:5000/api";

document.addEventListener("DOMContentLoaded", () => {

    console.log("signup.js loaded");

    const signupForm =
        document.getElementById("signup-form");

    const signupButton =
        document.getElementById("signup-button");

    const messageElement =
        document.getElementById("signup-message");

    console.log("signupForm:", signupForm);

    if (!signupForm) {
        console.error(
            'Không tìm thấy form có id="signup-form"'
        );

        return;
    }


    signupForm.addEventListener(
        "submit",
        async (event) => {

            // Quan trọng: chặn browser submit form mặc định
            event.preventDefault();

            console.log("Submit signup");

            messageElement.textContent = "";

            const fullName =
                document
                    .getElementById("full-name")
                    .value
                    .trim();

            const email =
                document
                    .getElementById("email")
                    .value
                    .trim();

            const password =
                document
                    .getElementById("password")
                    .value;

            const confirmPassword =
                document
                    .getElementById("confirm-password")
                    .value;

            const className =
                document
                    .getElementById("student-class")
                    .value;

            const acceptTerm =
                document
                    .getElementById("accept-term")
                    .checked;


            // Validate
            if (
                !fullName ||
                !email ||
                !password ||
                !confirmPassword ||
                !className
            ) {
                showMessage(
                    "Vui lòng nhập đầy đủ thông tin.",
                    true
                );

                return;
            }


            if (password.length < 6) {
                showMessage(
                    "Mật khẩu phải có ít nhất 6 ký tự.",
                    true
                );

                return;
            }


            if (password !== confirmPassword) {
                showMessage(
                    "Mật khẩu xác nhận không khớp.",
                    true
                );

                return;
            }


            if (!acceptTerm) {
                showMessage(
                    "Bạn phải đồng ý với điều khoản sử dụng.",
                    true
                );

                return;
            }


            const payload = {
                full_name: fullName,
                email: email,
                password: password,
                class_name: className
            };


            console.log(
                "Sending signup:",
                payload
            );


            try {

                setLoading(true);

                const response = await fetch(
                    `${API_BASE_URL}/signup`,
                    {
                        method: "POST",

                        headers: {
                            "Content-Type": "application/json"
                        },

                        body: JSON.stringify(payload)
                    }
                );


                console.log(
                    "Response status:",
                    response.status
                );


                const data =
                    await response.json();


                console.log(
                    "Response data:",
                    data
                );


                if (!response.ok) {
                    showMessage(
                        data.message || "Đăng ký thất bại.",
                        true
                    );

                    return;
                }

                showMessage(
                    "Đăng ký thành công. Đang chuyển đến trang đăng nhập..."
                );

                console.log("Signup successful");

                const loginUrl = new URL(
                    "/frontend/components/authenticator/login/login.html",
                    window.location.origin
                );

                console.log("Redirecting to:", loginUrl.href);
                window.location.assign(loginUrl.href);


            } catch (error) {

                console.error(
                    "Signup API Error:",
                    error
                );

                showMessage(
                    "Không thể kết nối đến API.",
                    true
                );


            } finally {

                setLoading(false);

            }

        }
    );


    function showMessage(
        message,
        isError = false
    ) {

        messageElement.textContent =
            message;

        messageElement.className =
            isError
                ? "error"
                : "success";
    }


    function setLoading(isLoading) {

        signupButton.disabled =
            isLoading;

        signupButton.textContent =
            isLoading
                ? "Đang đăng ký..."
                : "Đăng ký";
    }

});
