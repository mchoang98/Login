const API_BASE_URL = "http://127.0.0.1:5000/api";
const ARTICLES_PER_PAGE = 12;

let articles = [];
let topics = [];
let selectedTopicStyle = "";
let currentPage = 1;

function escapeHtml(value) {
    const element = document.createElement("div");
    element.textContent = value ?? "";
    return element.innerHTML;
}

function normalizeText(value) {
    return String(value || "")
        .normalize("NFD")
        .replace(/[\u0300-\u036f]/g, "")
        .toLocaleLowerCase("vi");
}

function renderTopics(topics) {
    document.getElementById("topic-list").innerHTML = topics.map(topic => `
        <a href="#" class="topic-card ${escapeHtml(topic.style)}" data-topic-style="${escapeHtml(topic.style)}">
            <span class="topic-card-icon">${escapeHtml(topic.icon)}</span>
            <span class="topic-card-info">
                <strong>${escapeHtml(topic.name)}</strong>
                <small>${Number(topic.article_count).toLocaleString("vi-VN")} bài viết</small>
            </span>
        </a>
    `).join("") + `
        <a href="#" class="topic-card more" data-topic-style="">
            <span class="topic-card-info"><strong>Xem tất cả</strong><small>chủ đề</small></span>
            <span class="topic-arrow">→</span>
        </a>
    `;
}

function articleCard(article) {
    const saved = Number(article.is_saved) === 1;
    const detailUrl = `/frontend/components/articles/article-detail/article-detail.html?id=${encodeURIComponent(article.id)}`;
    return `
        <article class="article-card">
            <a class="article-detail-link" href="${detailUrl}" aria-label="Xem bài viết ${escapeHtml(article.title)}">
                <div class="article-cover">
                    <img src="${escapeHtml(article.image)}" alt="${escapeHtml(article.title)}">
                    <span class="category-tag ${escapeHtml(article.category_style)}">${escapeHtml(article.subject)}</span>
                </div>
                <div class="article-content">
                    <h2>${escapeHtml(article.title)}</h2>
                    <p>${escapeHtml(article.summary)}</p>
                </div>
            </a>
            <div class="article-meta">
                <div class="author">
                    <img src="${escapeHtml(article.author_avatar)}" alt="${escapeHtml(article.author_name)}">
                    <div>
                        <strong>${escapeHtml(article.author_name)}</strong>
                        <span>${escapeHtml(article.published_at)}</span>
                    </div>
                </div>
                <button type="button" class="save-article" aria-label="${saved ? "Bỏ lưu" : "Lưu"} bài viết" aria-pressed="${saved}">
                    ${saved ? "♥" : "♡"}
                </button>
            </div>
        </article>
    `;
}

function filteredArticles() {
    const search = normalizeText(document.getElementById("article-search").value.trim());
    return articles.filter(article => {
        const matchesTopic = !selectedTopicStyle
            || article.category_style === selectedTopicStyle;
        const content = normalizeText(`${article.title} ${article.summary} ${article.author_name}`);
        return matchesTopic && (!search || content.includes(search));
    });
}

function renderPagination(totalPages) {
    const pagination = document.getElementById("article-pagination");
    if (totalPages <= 1) {
        pagination.innerHTML = "";
        return;
    }

    pagination.innerHTML = Array.from({ length: totalPages }, (_, index) => {
        const page = index + 1;
        return `<a href="#" class="page-number ${page === currentPage ? "active" : ""}" data-page="${page}" ${page === currentPage ? 'aria-current="page"' : ""}>${page}</a>`;
    }).join("");
}

function renderArticles() {
    const result = filteredArticles();
    const totalPages = Math.ceil(result.length / ARTICLES_PER_PAGE);
    if (currentPage > totalPages) currentPage = 1;

    const start = (currentPage - 1) * ARTICLES_PER_PAGE;
    const visibleArticles = result.slice(start, start + ARTICLES_PER_PAGE);
    document.getElementById("article-list").innerHTML = visibleArticles.length
        ? visibleArticles.map(articleCard).join("")
        : "<p>Không tìm thấy bài viết phù hợp.</p>";
    renderPagination(totalPages);
}

async function loadArticles() {
    const articleList = document.getElementById("article-list");
    articleList.innerHTML = "<p>Đang tải bài viết...</p>";

    try {
        const response = await fetch(`${API_BASE_URL}/articles`);
        if (!response.ok) throw new Error("Không thể tải dữ liệu bài viết.");

        const data = await response.json();
        articles = data.articles || [];
        topics = data.topics || [];
        renderTopics(topics);
        renderArticles();
    } catch (error) {
        articleList.innerHTML = `<p>${escapeHtml(error.message)}</p>`;
        console.error("Load articles error:", error);
    }
}

document.getElementById("topic-list").addEventListener("click", event => {
    const card = event.target.closest("[data-topic-style]");
    if (!card) return;
    event.preventDefault();
    selectedTopicStyle = card.dataset.topicStyle;
    currentPage = 1;
    renderArticles();
});

document.getElementById("article-search").value =
    new URLSearchParams(window.location.search).get("search") || "";

document.getElementById("article-search").addEventListener("input", () => {
    currentPage = 1;
    renderArticles();
});

document.getElementById("article-pagination").addEventListener("click", event => {
    const pageLink = event.target.closest("[data-page]");
    if (!pageLink) return;
    event.preventDefault();
    currentPage = Number(pageLink.dataset.page);
    renderArticles();
    document.querySelector(".articles-area").scrollIntoView({ behavior: "smooth" });
});

document.getElementById("article-list").addEventListener("click", event => {
    const button = event.target.closest(".save-article");
    if (!button) return;
    const isSaved = button.getAttribute("aria-pressed") === "true";
    button.setAttribute("aria-pressed", String(!isSaved));
    button.setAttribute("aria-label", `${isSaved ? "Lưu" : "Bỏ lưu"} bài viết`);
    button.textContent = isSaved ? "♡" : "♥";
});

loadArticles();
