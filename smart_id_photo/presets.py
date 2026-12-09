"""Shared ID photo options for the web interface and processing layer."""


SIZE_PRESETS = {
    "one_inch": {
        "label": "一寸",
        "detail": "25 × 35 mm · 295 × 413 px",
        "width": 295,
        "height": 413,
        "crop": 10,
    },
    "large_one_inch": {
        "label": "大一寸",
        "detail": "33 × 48 mm · 390 × 566 px",
        "width": 390,
        "height": 566,
        "crop": 100,
    },
    "small_two_inch": {
        "label": "小二寸",
        "detail": "35 × 45 mm · 413 × 531 px",
        "width": 413,
        "height": 531,
        "crop": 80,
    },
    "two_inch": {
        "label": "二寸",
        "detail": "35 × 49 mm · 413 × 579 px",
        "width": 413,
        "height": 579,
        "crop": 110,
    },
    "large_two_inch": {
        "label": "大二寸",
        "detail": "35 × 53 mm · 413 × 626 px",
        "width": 413,
        "height": 626,
        "crop": 140,
    },
}

COLORS = {
    "white": {"label": "白色", "hex": "#ffffff"},
    "red": {"label": "红色", "hex": "#ff0000"},
    "blue": {"label": "蓝色", "hex": "#438edb"},
}

CLOTHES = {
    "1": {"label": "正装 A", "file": "1.png"},
    "2": {"label": "正装 B", "file": "2.png"},
    "3": {"label": "正装 C", "file": "3.png"},
}

BEAUTIFY_OPTIONS = {
    "smooth": "磨皮",
    "whiten": "美白",
    "eyes": "放大双眼",
}
