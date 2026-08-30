import unicodedata


CATEGORY_PRESENTATION = {
    "toan": {"icon": "◦", "style": "math"},
    "van": {"icon": "◧", "style": "literature"},
    "anh": {"icon": "Aa", "style": "english"},
    "python": {"icon": "🐍", "style": "python"},
    "khoa hoc": {"icon": "⚗", "style": "science"},
}


def normalize_name(value):
    text = value or ""
    for encoding in ("cp1252", "latin1"):
        try:
            text = text.encode(encoding).decode("utf-8")
            break
        except (UnicodeEncodeError, UnicodeDecodeError):
            continue

    text = unicodedata.normalize("NFD", text)
    text = "".join(char for char in text if not unicodedata.combining(char))
    return text.replace("đ", "d").replace("Đ", "D").lower()


def category_presentation(name):
    return CATEGORY_PRESENTATION.get(
        normalize_name(name),
        {"icon": "•", "style": "science"},
    )


def serialize_topic(row):
    topic = dict(row)
    presentation = category_presentation(topic["name"])
    return {**topic, **presentation}


def serialize_article(row):
    article = dict(row)
    presentation = category_presentation(article["subject"])
    return {
        **article,
        "category_icon": presentation["icon"],
        "category_style": presentation["style"],
    }
