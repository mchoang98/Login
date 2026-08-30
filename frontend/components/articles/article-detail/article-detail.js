const API_BASE_URL = "http://127.0.0.1:5000/api";
const ARTICLE_LIST_URL = "/frontend/components/articles/articles.html";
const DEFAULT_AVATAR = "/frontend/assets/don.png";

let currentArticleId = null;
let currentCommentPage = 1;

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value ?? "";
    return element.innerHTML;
}

function articleUrl(id) {
    return `/frontend/components/articles/article-detail/article-detail.html?id=${encodeURIComponent(id)}`;
}

function renderContent(sections) {
    const content = document.getElementById("article-content");
    const tableOfContents = document.getElementById("table-of-contents");

    content.innerHTML = sections.map((section, index) => `
        <section class="article-section" id="section-${index + 1}">
            <h2>${escapeHtml(section.heading)}</h2>
            ${(section.paragraphs || []).map(paragraph => `<p>${escapeHtml(paragraph)}</p>`).join("")}
            ${(section.items || []).length ? `
                <ul>${section.items.map(item => `<li>${escapeHtml(item)}</li>`).join("")}</ul>
            ` : ""}
            ${section.tip ? `<div class="tip">💡 <strong>Mẹo nhỏ:</strong> ${escapeHtml(section.tip)}</div>` : ""}
        </section>
    `).join("");

    tableOfContents.innerHTML = sections.map((section, index) => `
        <a class="toc-item ${index === 0 ? "active" : ""}" href="#section-${index + 1}">
            ${escapeHtml(section.heading)}
        </a>
    `).join("");
}

function renderRelatedArticles(articles) {
    const container = document.getElementById("related-articles");
    container.innerHTML = articles.length ? articles.map(article => `
        <a class="related-item" href="${articleUrl(article.id)}">
            <img class="related-thumb" src="${escapeHtml(article.image)}" alt="${escapeHtml(article.title)}">
            <span>
                <span class="related-title">${escapeHtml(article.title)}</span>
                <span class="related-meta">${escapeHtml(article.author_name)} • ${escapeHtml(article.subject)}</span>
            </span>
        </a>
    `).join("") : '<p class="empty-related">Chưa có bài viết liên quan.</p>';
}

function renderArticle(article, relatedArticles) {
    document.title = `${article.title} — Blog Học Sinh`;
    document.getElementById("breadcrumb-subject").textContent = article.subject;
    document.getElementById("breadcrumb-title").textContent = article.title;
    document.getElementById("article-subject").textContent = article.subject;
    document.getElementById("article-title").textContent = article.title;
    document.getElementById("article-summary").textContent = article.summary;
    document.getElementById("published-at").textContent = article.published_at;
    document.getElementById("read-time").textContent = article.read_time;
    document.getElementById("view-count").textContent = Number(article.view_count).toLocaleString("vi-VN");
    document.getElementById("author-name").textContent = article.author_name;
    document.getElementById("author-class").textContent = article.author_class;

    const image = document.getElementById("article-image");
    image.src = article.image;
    image.alt = article.title;

    const avatar = document.getElementById("author-avatar");
    avatar.src = article.author_avatar;
    avatar.alt = article.author_name;

    const saveButton = document.getElementById("save-article");
    const isSaved = Number(article.is_saved) === 1;
    saveButton.dataset.saved = String(isSaved);
    saveButton.innerHTML = `${isSaved ? "♥" : "♡"} &nbsp; ${isSaved ? "Đã lưu" : "Lưu bài viết"}`;

    renderContent(article.content || []);
    renderRelatedArticles(relatedArticles || []);
    document.getElementById("article-loading").hidden = true;
    document.getElementById("article-layout").hidden = false;
}

function getCurrentUser() {
    try {
        return JSON.parse(localStorage.getItem("users"));
    } catch (error) {
        localStorage.removeItem("users");
        return null;
    }
}

function setupCommentForm() {
    const user = getCurrentUser();
    const form = document.querySelector(".comment-form");
    const loginMessage = document.getElementById("comment-login-message");

    form.hidden = !user;
    loginMessage.hidden = Boolean(user);
    if (user) {
        document.getElementById("current-user-avatar").src = DEFAULT_AVATAR;
    }
}

function formatCommentTime(value) {
    const createdAt = new Date(String(value).replace(" ", "T") + "Z");
    if (Number.isNaN(createdAt.getTime())) return value;

    const seconds = Math.max(0, Math.floor((Date.now() - createdAt.getTime()) / 1000));
    if (seconds < 60) return "Vừa xong";
    if (seconds < 3600) return `${Math.floor(seconds / 60)} phút trước`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)} giờ trước`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)} ngày trước`;
    return createdAt.toLocaleDateString("vi-VN");
}

function commentTemplate(comment) {
    return `
        <article class="comment-item">
            <img class="comment-user-avatar" src="${DEFAULT_AVATAR}" alt="${escapeHtml(comment.full_name)}">
            <div class="comment-body">
                <div class="comment-user-info">
                    <span class="comment-user-name">${escapeHtml(comment.full_name)}</span>
                    ${comment.class_name ? `<span class="comment-user-class">• ${escapeHtml(comment.class_name)}</span>` : ""}
                    <span class="comment-time">• ${escapeHtml(formatCommentTime(comment.created_at))}</span>
                </div>
                <p class="comment-text">${escapeHtml(comment.content)}</p>
                <div class="comment-actions">
                    <span class="comment-action">♡ ${Number(comment.like_count || 0)} lượt thích</span>
                </div>
            </div>
        </article>
    `;
}

async function loadComments(reset = false) {
    if (reset) currentCommentPage = 1;

    const list = document.getElementById("comment-list");
    const loading = document.getElementById("comments-loading");
    const empty = document.getElementById("comments-empty");
    const loadMore = document.getElementById("load-more-comments");
    const sort = document.getElementById("comment-sort").value;

    loading.hidden = false;
    empty.hidden = true;
    loadMore.hidden = true;

    try {
        const response = await fetch(
            `${API_BASE_URL}/articles/${currentArticleId}/comments?sort=${encodeURIComponent(sort)}&page=${currentCommentPage}`
        );
        const data = await response.json();
        if (!response.ok) throw new Error(data.message || "Không thể tải bình luận.");

        const html = (data.comments || []).map(commentTemplate).join("");
        if (reset) list.innerHTML = html;
        else list.insertAdjacentHTML("beforeend", html);

        document.getElementById("comment-count").textContent = data.total || 0;
        empty.hidden = Number(data.total) > 0;
        loadMore.hidden = !data.has_more;
    } catch (error) {
        if (!reset) currentCommentPage = Math.max(1, currentCommentPage - 1);
        if (reset) list.innerHTML = `<p class="comments-empty">${escapeHtml(error.message)}</p>`;
        console.error("Load comments error:", error);
    } finally {
        loading.hidden = true;
    }
}

async function submitComment() {
    const user = getCurrentUser();
    const input = document.getElementById("comment-input");
    const button = document.getElementById("submit-comment");
    const content = input.value.trim();

    if (!user || !content) return;

    button.disabled = true;
    try {
        const response = await fetch(`${API_BASE_URL}/articles/${currentArticleId}/comments`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: user.id, content })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.message || "Không thể gửi bình luận.");

        input.value = "";
        document.getElementById("comment-sort").value = "newest";
        await loadComments(true);
    } catch (error) {
        alert(error.message);
    } finally {
        button.disabled = false;
    }
}

async function loadArticle() {
    const articleId = new URLSearchParams(window.location.search).get("id");
    const loading = document.getElementById("article-loading");

    if (!articleId || !/^\d+$/.test(articleId)) {
        loading.innerHTML = `Không xác định được bài viết. <a href="${ARTICLE_LIST_URL}">Quay lại danh sách</a>.`;
        return;
    }

    currentArticleId = Number(articleId);

    try {
        const response = await fetch(`${API_BASE_URL}/articles/${articleId}`);
        const data = await response.json();
        if (!response.ok) throw new Error(data.message || "Không thể tải bài viết.");
        renderArticle(data.article, data.related_articles);
        setupCommentForm();
        await loadComments(true);
    } catch (error) {
        loading.innerHTML = `${escapeHtml(error.message)} <a href="${ARTICLE_LIST_URL}">Quay lại danh sách</a>.`;
        console.error("Load article detail error:", error);
    }
}

document.getElementById("save-article").addEventListener("click", event => {
    const button = event.currentTarget;
    const isSaved = button.dataset.saved === "true";
    button.dataset.saved = String(!isSaved);
    button.innerHTML = `${isSaved ? "♡" : "♥"} &nbsp; ${isSaved ? "Lưu bài viết" : "Đã lưu"}`;
});

document.getElementById("comment-sort").addEventListener("change", () => {
    loadComments(true);
});

document.getElementById("load-more-comments").addEventListener("click", () => {
    currentCommentPage += 1;
    loadComments();
});

document.getElementById("submit-comment").addEventListener("click", submitComment);

document.getElementById("comment-input").addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        submitComment();
    }
});

loadArticle();
