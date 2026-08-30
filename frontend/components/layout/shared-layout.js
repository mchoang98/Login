function getSharedLayoutUser() {
    try {
        return JSON.parse(localStorage.getItem("users"));
    } catch (error) {
        localStorage.removeItem("users");
        return null;
    }
}

function escapeSharedHtml(value) {
    const element = document.createElement("div");
    element.textContent = value ?? "";
    return element.innerHTML;
}

function sharedNavLink(href, icon, label, active) {
    return `
        <a class="shared-nav-link ${active ? "active" : ""}" href="${href}" ${active ? 'aria-current="page"' : ""}>
            <span aria-hidden="true">${icon}</span><span>${label}</span>
        </a>
    `;
}

function renderSharedLayout() {
    const path = window.location.pathname.toLowerCase();
    const isHome = path.includes("/home/") || path === "/" || path.endsWith("/index.html");
    const isArticles = path.includes("/articles/");
    const isAuth = path.includes("/authenticator/");
    const isLogin = path.endsWith("/login/login.html");
    const user = getSharedLayoutUser();

    document.body.classList.add("shared-layout");
    if (isAuth) document.body.classList.add("shared-auth-page");
    if (isLogin) document.body.classList.add("shared-no-header");

    const header = document.createElement("header");
    header.className = "shared-header";
    header.innerHTML = `
        <div class="shared-header-inner">
            <a class="shared-logo" href="/frontend/components/home/index.html" aria-label="Blog Học Sinh">
                <img src="/frontend/assets/logo.jpg" alt="Blog Học Sinh">
            </a>

            <nav class="shared-nav" aria-label="Điều hướng chính">
                ${sharedNavLink("/frontend/components/home/index.html", "🏠", "Trang chủ", isHome && !isAuth)}
                ${sharedNavLink("/frontend/components/articles/articles.html", "📄", "Bài viết", isArticles)}
                ${sharedNavLink("#", "🧠", "Chủ đề", false)}
                ${sharedNavLink("#", "📝", "Bài tập", false)}
            </nav>

            <div class="shared-header-actions">
                <form class="shared-search" id="shared-search-form" role="search">
                    <input id="shared-search-input" type="search" placeholder="Tìm kiếm bài viết..." aria-label="Tìm kiếm bài viết">
                    <button type="submit" aria-label="Tìm kiếm">🔍</button>
                </form>

                <button type="button" class="shared-notification" aria-label="Thông báo">
                    <span class="shared-notification-icon">🔔</span>
                    <span class="shared-notification-count">3</span>
                </button>

                ${user ? `
                    <div class="shared-user">
                        <img src="/frontend/assets/DON-CUTE.jpg" alt="${escapeSharedHtml(user.full_name || "Tài khoản")}">
                        <span><strong>Chào, ${escapeSharedHtml(user.full_name || "bạn")}</strong><small>${escapeSharedHtml(user.class_name || "Học sinh")}</small></span>
                        <button type="button" id="shared-logout" title="Đăng xuất">▼</button>
                    </div>
                ` : `
                    <a class="shared-login" href="/frontend/components/authenticator/login/login.html">Đăng nhập</a>
                `}
            </div>

            <button type="button" class="shared-menu-toggle" aria-label="Mở menu" aria-expanded="false">☰</button>
        </div>
    `;

    const footer = document.createElement("footer");
    footer.className = "shared-footer";
    footer.innerHTML = `
        <div class="shared-footer-inner">
            <a class="shared-footer-brand" href="/frontend/components/home/index.html">
                <img src="/frontend/assets/logo.jpg" alt=""><span>Blog Học Sinh</span>
            </a>
            <p>Học hỏi mỗi ngày, phát triển mỗi ngày.</p>
            <nav aria-label="Điều hướng cuối trang">
                <a href="/frontend/components/home/index.html">Trang chủ</a>
                <a href="/frontend/components/articles/articles.html">Bài viết</a>
                <a href="#">Chủ đề</a>
                <a href="#">Bài tập</a>
            </nav>
            <small>© 2026 Blog Học Sinh</small>
        </div>
    `;

    if (!isLogin) document.body.prepend(header);
    document.body.append(footer);

    if (!isLogin) {
        const searchInput = document.getElementById("shared-search-input");
        searchInput.value = new URLSearchParams(window.location.search).get("search") || "";
        document.getElementById("shared-search-form").addEventListener("submit", event => {
            event.preventDefault();
            const search = searchInput.value.trim();
            window.location.href = `/frontend/components/articles/articles.html${search ? `?search=${encodeURIComponent(search)}` : ""}`;
        });

        document.getElementById("shared-logout")?.addEventListener("click", () => {
            localStorage.removeItem("users");
            window.location.href = "/frontend/components/home/index.html";
        });

        const toggle = header.querySelector(".shared-menu-toggle");
        toggle.addEventListener("click", () => {
            const opened = header.classList.toggle("menu-open");
            toggle.setAttribute("aria-expanded", String(opened));
        });
    }
}

renderSharedLayout();
