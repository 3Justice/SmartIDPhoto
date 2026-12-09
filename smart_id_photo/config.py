"""Centralized project paths and resource helpers.

Keeping every writable path and resource path in one module makes the
application independent of the current working directory.
"""

from pathlib import Path


PACKAGE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PACKAGE_DIR.parent

ASSETS_DIR = PROJECT_ROOT / "assets"
UI_DIR = ASSETS_DIR / "ui"
MODELS_DIR = ASSETS_DIR / "models"
SAMPLES_DIR = ASSETS_DIR / "samples"
TEMPLATES_DIR = PACKAGE_DIR / "templates"
STATIC_DIR = PACKAGE_DIR / "static"
DOCS_DIR = PROJECT_ROOT / "docs"

DATA_DIR = PROJECT_ROOT / "data"
USERS_DIR = DATA_DIR / "users"
RUNTIME_DIR = DATA_DIR / "runtime"
UPLOADS_DIR = DATA_DIR / "uploads"
WEB_RUNTIME_DIR = DATA_DIR / "web"
AVATARS_DIR = UPLOADS_DIR / "avatars"
SECRET_KEY_FILE = DATA_DIR / ".secret_key"

REGISTERED_USERS_FILE = USERS_DIR / "registered_users.txt"
BALANCE_FILE = USERS_DIR / "balance.txt"
PERMANENT_LOG_FILE = USERS_DIR / "permanent_log.txt"

LAST_IMAGE = RUNTIME_DIR / "last.jpg"
TEMP_IMAGE = RUNTIME_DIR / "temp_image.jpg"
TEMP_AVATAR = RUNTIME_DIR / "temp_avatar.png"
TEMP_AVATAR_LOGIN = RUNTIME_DIR / "temp_avatar_login.png"
TEMP_AVATAR_WELCOME = RUNTIME_DIR / "temp_avatar_welcome.png"
BACKGROUND_TEMP_IMAGE = RUNTIME_DIR / "bj.png"

ALPHA_IMAGE = RUNTIME_DIR / "meinv_alpha.png"
ALPHA_RESIZE_IMAGE = RUNTIME_DIR / "meinv_alpha_resize.png"
TRIMAP_IMAGE = RUNTIME_DIR / "meinv_trimap_resize.png"
ID_IMAGE = RUNTIME_DIR / "meinv_id.png"

FACE_CASCADE = MODELS_DIR / "haarcascade_frontalface_default.xml"
SHAPE_PREDICTOR = MODELS_DIR / "shape_predictor_68_face_landmarks.dat"
U2NET_MODEL = MODELS_DIR / "u2net" / "u2net.pth"

WRITABLE_DIRS = (USERS_DIR, RUNTIME_DIR, UPLOADS_DIR, AVATARS_DIR, WEB_RUNTIME_DIR)
USER_DATA_FILES = (
    REGISTERED_USERS_FILE,
    BALANCE_FILE,
    PERMANENT_LOG_FILE,
)


def ensure_directories():
    """Create writable directories and empty user-data files when missing."""
    for directory in WRITABLE_DIRS:
        directory.mkdir(parents=True, exist_ok=True)
    for file_path in USER_DATA_FILES:
        file_path.touch(exist_ok=True)


def ui_path(name):
    """Return an absolute UI resource path as a string."""
    return str(UI_DIR / name)


def resolve_avatar(path_value):
    """Resolve stored avatar values, including legacy relative filenames."""
    if not path_value:
        return UI_DIR / "admin.png"

    path = Path(path_value)
    if path.is_absolute():
        return path

    for base in (UI_DIR, PROJECT_ROOT, PACKAGE_DIR, Path.cwd()):
        candidate = base / path
        if candidate.exists():
            return candidate
    return UI_DIR / path


ensure_directories()
