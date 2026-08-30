const API_BASE_URL = "http://127.0.0.1:5000/api";
let schedulesData = [];
let selectedScheduleDate = null;

window.history.replaceState({}, "", "/");

document.querySelector("#information-login a").addEventListener("click", () => {
    window.location.href = "/frontend/components/authenticator/login/login.html";
});

function getCurrentUser() {
    try {
        return JSON.parse(localStorage.getItem("users"));
    } catch (error) {
        localStorage.removeItem("users");
        return null;
    }
}

function renderUser() {
    const user = getCurrentUser();
    const information = document.getElementById("information");
    const login = document.getElementById("information-login");

    if (!user) {
        information.style.display = "none";
        login.style.display = "flex";
        return;
    }

    information.style.display = "flex";
    login.style.display = "none";
    document.querySelector(".user-name").textContent = `Chào, ${user.full_name}`;
    document.querySelector(".class-name").textContent = user.class_name || "";
    document.getElementById("welcome-message").textContent = `Xin chào ${user.full_name}! 👋`;
}

function formatNumber(value) {
    return new Intl.NumberFormat("vi-VN", { notation: "compact" }).format(value);
}

function statusId(status) {
    if (status === "Đã diễn ra") return "after";
    if (status === "Đang học") return "ongoing";
    return "before";
}

function formatStudyDate(value) {
    if (!value) return "";
    return new Intl.DateTimeFormat("vi-VN", {
        weekday: "long", day: "2-digit", month: "2-digit", year: "numeric"
    }).format(new Date(`${value}T00:00:00`));
}

function changeScheduleDate(dayOffset) {
    if (!selectedScheduleDate) return;

    const date = new Date(`${selectedScheduleDate}T00:00:00`);
    date.setDate(date.getDate() + dayOffset);
    selectedScheduleDate = [
        date.getFullYear(),
        String(date.getMonth() + 1).padStart(2, "0"),
        String(date.getDate()).padStart(2, "0")
    ].join("-");
    renderSchedules();
}

function renderTopics(topics) {
    document.getElementById("topic-list").innerHTML = topics.map(topic => `
        <div class="topic-ideas ${topic.style}">
            <span class="topic-icon" aria-hidden="true">${topic.icon}</span>
            <div class="info">
                <span class="main-info">${topic.name}</span>
                <span>${topic.article_count.toLocaleString("vi-VN")} bài viết</span>
            </div>
        </div>
    `).join("");
}

function renderFeaturedPosts(posts) {
    document.getElementById("featured-post-list").innerHTML = posts.map(post => `
        <article class="featured">
            <img src="${post.image}" alt="${post.title}">
            <div class="info">
                <span class="subject">${post.subject}</span>
                <span class="featured-title">${post.title}</span>
                <span>${post.summary}</span>
            </div>
            <div class="author-post-acc">
                <div class="avatar">
                    <img src="${post.author_avatar}" alt="${post.author_name}">
                    <div class="private-information">
                        <span class="author-name">${post.author_name}</span>
                        <span>${post.published_at}</span>
                    </div>
                </div>
                <div class="interactions">
                    <div class="viewers"><span>👁️ ${formatNumber(post.view_count)} lượt xem</span></div>
                    <div class="saved-post"><input type="checkbox" ${post.is_saved ? "checked" : ""} aria-label="Lưu bài viết"></div>
                </div>
            </div>
        </article>
    `).join("");
}

function renderSchedules() {
    const schedules = schedulesData.filter(item => item.study_date === selectedScheduleDate);
    document.getElementById("schedule-date").textContent = formatStudyDate(selectedScheduleDate);

    if (!schedules.length) {
        document.getElementById("schedule-list").innerHTML = `
            <div class="schedule-empty">Không có lịch học trong ngày này.</div>
        `;
        return;
    }

    document.getElementById("schedule-list").innerHTML = schedules.map(item => `
        <div class="room">
            <div class="time"><span>${item.start_time}</span></div>
            <div class="right-table">
                <div class="subject"><span>${item.subject}</span><span class="classroom">${item.classroom}</span></div>
                <div class="status"><span id="${statusId(item.status)}">${item.status}</span></div>
            </div>
        </div>
    `).join("");
}

function renderSavedPosts(posts) {
    document.getElementById("saved-post-list").innerHTML = posts.map(post => `
        <div class="saved_post">
            <img src="${post.image}" alt="${post.title}">
            <div class="topic-saved"><span class="main-ideas">${post.title}</span><span>${post.subject}</span></div>
            <div class="saved-post"><input type="checkbox" checked aria-label="Bỏ lưu bài viết"></div>
        </div>
    `).join("");
}

function renderActivities(activities) {
    document.getElementById("activity-list").innerHTML = activities.map(activity => `
        <div class="activities-acc">
            <img src="${activity.avatar}" alt="${activity.user_name}">
            <div class="main-info-acc">
                <span><span class="name-acc">${activity.user_name}</span> ${activity.action}</span>
                <a href="#">${activity.post_title}</a>
                <span class="after-time">${activity.happened_at}</span>
            </div>
        </div>
    `).join("");
}

async function loadHomeData() {
    try {
        const response = await fetch(`${API_BASE_URL}/home`);
        if (!response.ok) throw new Error("Không thể tải dữ liệu trang chủ.");

        const data = await response.json();
        renderTopics(data.topics);
        renderFeaturedPosts(data.featured_posts);
        schedulesData = data.schedules;
        selectedScheduleDate = schedulesData[0]?.study_date || new Date().toISOString().slice(0, 10);
        renderSchedules();
        renderSavedPosts(data.saved_posts);
        renderActivities(data.activities);
    } catch (error) {
        console.error("Load home data error:", error);
    }
}

renderUser();
document.getElementById("schedule-prev-date").addEventListener("click", () => changeScheduleDate(-1));
document.getElementById("schedule-next-date").addEventListener("click", () => changeScheduleDate(1));
loadHomeData();
