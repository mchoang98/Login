from pathlib import Path
import json
import sqlite3


DATABASE = Path(__file__).resolve().parent / "users.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                class_name TEXT
            )
        """)

        conn.executescript("""
            CREATE TABLE IF NOT EXISTS topics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                image TEXT NOT NULL,
                article_count INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subject TEXT NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                image TEXT NOT NULL,
                author_name TEXT NOT NULL,
                author_avatar TEXT NOT NULL,
                published_at TEXT NOT NULL,
                view_count INTEGER NOT NULL DEFAULT 0,
                is_featured INTEGER NOT NULL DEFAULT 0,
                is_saved INTEGER NOT NULL DEFAULT 0,
                content TEXT NOT NULL DEFAULT '[]',
                read_time INTEGER NOT NULL DEFAULT 5,
                author_class TEXT NOT NULL DEFAULT 'Học sinh'
            );

            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                study_date TEXT NOT NULL,
                start_time TEXT NOT NULL,
                subject TEXT NOT NULL,
                classroom TEXT NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_name TEXT NOT NULL,
                avatar TEXT NOT NULL,
                action TEXT NOT NULL,
                post_title TEXT NOT NULL,
                happened_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                like_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            );

            CREATE INDEX IF NOT EXISTS idx_comments_post_id
            ON comments(post_id);
        """)

        ensure_post_detail_columns(conn)
        seed_home_data(conn)
        seed_post_details(conn)


def ensure_post_detail_columns(conn):
    columns = {row[1] for row in conn.execute("PRAGMA table_info(posts)")}
    if "content" not in columns:
        conn.execute("ALTER TABLE posts ADD COLUMN content TEXT NOT NULL DEFAULT '[]'")
    if "read_time" not in columns:
        conn.execute("ALTER TABLE posts ADD COLUMN read_time INTEGER NOT NULL DEFAULT 5")
    if "author_class" not in columns:
        conn.execute("ALTER TABLE posts ADD COLUMN author_class TEXT NOT NULL DEFAULT 'Học sinh'")


def seed_post_details(conn):
    details = {
        "TOÁN": [
            {
                "heading": "1. Hiểu chắc kiến thức cơ bản",
                "paragraphs": ["Nền tảng vững chắc là chìa khóa để học tốt Toán. Hãy bắt đầu từ việc nắm vững các định nghĩa, công thức và định lý cơ bản."],
                "items": ["Ôn tập lý thuyết sau mỗi bài học.", "Ghi chú công thức quan trọng vào sổ tay.", "Làm các bài tập cơ bản để ghi nhớ lâu hơn."],
                "tip": "Dành 15–20 phút mỗi ngày để ôn lại lý thuyết đã học."
            },
            {
                "heading": "2. Luyện tập thường xuyên",
                "paragraphs": ["Luyện tập đều đặn giúp bạn thành thạo cách giải và phản xạ nhanh hơn khi gặp dạng bài quen thuộc."],
                "items": ["Làm bài tập từ dễ đến khó.", "Giải lại các bài đã làm sai.", "Thử sức với các dạng bài nâng cao."],
                "tip": "Hoàn thành ít nhất 5–10 bài tập mỗi ngày để duy trì thói quen tốt."
            }
        ],
        "VĂN": [
            {
                "heading": "Cách đọc và cảm nhận tác phẩm",
                "paragraphs": ["Đọc kỹ văn bản, xác định hình ảnh nổi bật và đặt chúng trong hoàn cảnh sáng tác để hiểu cảm xúc mà tác giả gửi gắm."],
                "items": ["Gạch chân từ ngữ giàu sức gợi.", "Liên kết hình ảnh với tâm trạng nhân vật trữ tình.", "Dẫn chứng ngắn gọn, đúng trọng tâm."]
            }
        ],
        "ANH": [
            {
                "heading": "Học cụm từ theo tình huống",
                "paragraphs": ["Ghi nhớ cụm từ trong một câu hoàn chỉnh giúp bạn sử dụng tiếng Anh tự nhiên và đúng ngữ cảnh hơn."],
                "items": ["Đọc thành tiếng mỗi cụm từ.", "Tự đặt một câu mới.", "Ôn lại bằng hội thoại ngắn."]
            }
        ]
    }

    rows = conn.execute("SELECT id, subject, content FROM posts").fetchall()
    for row in rows:
        if row["content"] and row["content"] != "[]":
            continue

        normalized_subject = row["subject"]
        for encoding in ("cp1252", "latin1"):
            try:
                normalized_subject = normalized_subject.encode(encoding).decode("utf-8")
                break
            except (UnicodeEncodeError, UnicodeDecodeError):
                continue

        content = details.get(normalized_subject.upper(), [{
            "heading": "Nội dung bài viết",
            "paragraphs": ["Nội dung chi tiết của bài viết đang được cập nhật."],
            "items": []
        }])
        conn.execute(
            "UPDATE posts SET content = ? WHERE id = ?",
            (json.dumps(content, ensure_ascii=False), row["id"])
        )


def seed_home_data(conn):
    if conn.execute("SELECT COUNT(*) FROM topics").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO topics (name, image, article_count) VALUES (?, ?, ?)",
            [
                ("Toán", "/frontend/assets/Tam-&-GiaHuy.png", 1248),
                ("Văn", "/frontend/assets/Tam-&-GiaHuy.png", 986),
                ("Anh", "/frontend/assets/Tam-&-GiaHuy.png", 1102),
                ("Python", "/frontend/assets/Tam-&-GiaHuy.png", 642),
                ("Khoa học", "/frontend/assets/Tam-&-GiaHuy.png", 798),
            ]
        )

    if conn.execute("SELECT COUNT(*) FROM posts").fetchone()[0] == 0:
        conn.executemany(
            """
            INSERT INTO posts (
                subject, title, summary, image, author_name, author_avatar,
                published_at, view_count, is_featured, is_saved
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("TOÁN", "5 phương pháp học Toán hiệu quả giúp bạn tiến bộ mỗi ngày", "Tổng hợp 5 phương pháp học Toán khoa học, dễ áp dụng cho mọi học sinh.", "/frontend/assets/coolest.png", "Minh Anh", "/frontend/assets/don.png", "2 giờ trước", 1200, 1, 1),
                ("VĂN", "Cảm nhận bài thơ 'Đây thôn Vĩ Dạ' của Hàn Mặc Tử", "Phân tích vẻ đẹp bức tranh thiên nhiên và tâm trạng của tác giả trong bài thơ.", "/frontend/assets/coolest.png", "Khánh Linh", "/frontend/assets/don.png", "1 ngày trước", 876, 1, 1),
                ("ANH", "15 cụm từ tiếng Anh giao tiếp thông dụng hằng ngày", "Bỏ túi 15 cụm từ tiếng Anh giúp bạn tự tin hơn khi giao tiếp tiếng Anh.", "/frontend/assets/coolest.png", "Quang Huy", "/frontend/assets/don.png", "2 ngày trước", 1500, 1, 1),
            ]
        )

    if conn.execute("SELECT COUNT(*) FROM schedules").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO schedules (study_date, start_time, subject, classroom, status) VALUES (?, ?, ?, ?, ?)",
            [
                ("2026-08-22", "07:30", "Toán học", "Phòng 201", "Đã diễn ra"),
                ("2026-08-22", "09:15", "Ngữ văn", "Phòng 105", "Đang học"),
                ("2026-08-22", "11:00", "Tiếng Anh", "Phòng 301", "Sắp diễn ra"),
                ("2026-08-22", "13:30", "Vật lý", "Phòng 203", "Sắp diễn ra"),
            ]
        )

    if conn.execute("SELECT COUNT(*) FROM activities").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO activities (user_name, avatar, action, post_title, happened_at) VALUES (?, ?, ?, ?, ?)",
            [
                ("Khánh Linh", "/frontend/assets/don.png", "đã bình luận bài viết", "Cảm nhận bài thơ 'Đây thôn Vĩ Dạ'", "10 phút trước"),
                ("Quang Huy", "/frontend/assets/don.png", "đã lưu bài viết", "15 cụm từ Tiếng Anh giao tiếp thông dụng", "1 giờ trước"),
                ("Gia Huy", "/frontend/assets/don.png", "đã đăng bài viết mới", "5 phương pháp học Toán hiệu quả", "2 giờ trước"),
            ]
        )
