"""Flask web application for the Smart ID Photo system."""

from datetime import timedelta
from functools import wraps
import os
from pathlib import Path
import re
import secrets
import shutil
import time
import uuid

from flask import (
    Flask,
    abort,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)
from werkzeug.utils import secure_filename

from . import user_store
from .config import (
    AVATARS_DIR,
    SAMPLES_DIR,
    SECRET_KEY_FILE,
    STATIC_DIR,
    TEMPLATES_DIR,
    UI_DIR,
    WEB_RUNTIME_DIR,
    ensure_directories,
    resolve_avatar,
)
from .errors import MissingModelError
from .presets import (
    BEAUTIFY_OPTIONS,
    CLOTHES,
    COLORS,
    SIZE_PRESETS,
)


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "webp"}
DOWNLOAD_COST = 10.0
MAX_CONTENT_LENGTH = 20 * 1024 * 1024
WORK_ID_PATTERN = re.compile(r"^[a-f0-9]{32}$")


def _load_secret_key():
    ensure_directories()
    if SECRET_KEY_FILE.exists():
        value = SECRET_KEY_FILE.read_text(encoding="utf-8").strip()
        if value:
            return value
    value = secrets.token_hex(32)
    SECRET_KEY_FILE.write_text(value, encoding="utf-8")
    return value


app = Flask(
    __name__,
    template_folder=str(TEMPLATES_DIR),
    static_folder=str(STATIC_DIR),
    static_url_path="/static",
)
app.secret_key = _load_secret_key()
app.config.update(
    MAX_CONTENT_LENGTH=MAX_CONTENT_LENGTH,
    SEND_FILE_MAX_AGE_DEFAULT=timedelta(seconds=1),
)


def _logged_in():
    username = session.get("username")
    return bool(username and user_store.get_user(username))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not _logged_in():
            if (
                request.path.startswith("/api/")
                or request.headers.get("X-Requested-With") == "fetch"
            ):
                return jsonify({"error": "登录已过期，请重新登录"}), 401
            return redirect(url_for("login", next=request.full_path))
        return view(*args, **kwargs)

    return wrapped


def _api_login_required():
    if _logged_in():
        return None
    return jsonify({"error": "请先登录"}), 401


def _allowed_file(filename):
    suffix = Path(filename).suffix.lower().lstrip(".")
    return suffix in ALLOWED_EXTENSIONS


def _work_id():
    work_id = session.get("work_id")
    if work_id and WORK_ID_PATTERN.fullmatch(work_id):
        return work_id
    return None


def _work_dir(create=False):
    work_id = _work_id()
    if not work_id:
        return None
    work_dir = WEB_RUNTIME_DIR / work_id
    if create:
        work_dir.mkdir(parents=True, exist_ok=True)
    return work_dir


def _source_path(work_dir):
    if not work_dir or not work_dir.exists():
        return None
    for path in sorted(work_dir.glob("source.*")):
        if path.is_file():
            return path
    return None


def _result_path(work_dir):
    if not work_dir:
        return None
    path = work_dir / "result.jpg"
    return path if path.exists() else None


def _reset_work_dir():
    previous = _work_id()
    if previous:
        shutil.rmtree(WEB_RUNTIME_DIR / previous, ignore_errors=True)
    work_id = uuid.uuid4().hex
    session["work_id"] = work_id
    work_dir = WEB_RUNTIME_DIR / work_id
    work_dir.mkdir(parents=True, exist_ok=True)
    return work_id, work_dir


def _store_source(file_storage):
    filename = secure_filename(file_storage.filename or "")
    if not filename or not _allowed_file(filename):
        raise ValueError("图片类型仅支持 png、jpg、jpeg、bmp、webp")
    work_id, work_dir = _reset_work_dir()
    suffix = Path(filename).suffix.lower()
    destination = work_dir / f"source{suffix}"
    file_storage.save(destination)
    return work_id, destination


def _media_url(work_id, filename, cache_bust=False):
    url = url_for("media", work_id=work_id, filename=filename)
    if cache_bust:
        return f"{url}?v={int(time.time() * 1000)}"
    return url


def _save_avatar(file_storage):
    filename = secure_filename(file_storage.filename or "")
    if not filename or not _allowed_file(filename):
        raise ValueError("头像仅支持 png、jpg、jpeg、bmp、webp")
    destination = AVATARS_DIR / f"{uuid.uuid4().hex}_{filename}"
    file_storage.save(destination)
    return destination


def _safe_next_url(value):
    return bool(value and value.startswith("/") and not value.startswith("//"))


@app.context_processor
def inject_layout_context():
    username = session.get("username")
    user = user_store.get_user(username) if username else None
    balance = user_store.get_balance(username) if user else 0.0
    return {
        "current_user": user,
        "current_balance": balance,
        "download_cost": DOWNLOAD_COST,
        "size_presets": SIZE_PRESETS,
        "colors": COLORS,
        "clothes": CLOTHES,
        "beautify_options": BEAUTIFY_OPTIONS,
    }


@app.route("/")
@login_required
def index():
    work_id = _work_id()
    work_dir = _work_dir()
    source = _source_path(work_dir)
    result = _result_path(work_dir)
    samples = sorted(
        [
            path.name
            for path in SAMPLES_DIR.iterdir()
            if path.is_file() and _allowed_file(path.name)
        ]
    )
    return render_template(
        "editor.html",
        work_id=work_id,
        source_name=session.get("source_name"),
        source_url=_media_url(work_id, source.name) if source and work_id else None,
        result_url=_media_url(work_id, result.name, cache_bust=True)
        if result and work_id
        else None,
        samples=samples,
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if _logged_in():
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = user_store.authenticate(username, password)
        if user:
            session.clear()
            session["username"] = user.username
            user_store.append_login(user.username)
            next_url = request.form.get("next") or request.args.get("next")
            if _safe_next_url(next_url):
                return redirect(next_url)
            return redirect(url_for("index"))
        flash("用户名或密码错误", "error")

    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if _logged_in():
        return redirect(url_for("index"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if password != confirm:
            flash("两次输入的密码不一致", "error")
            return render_template("register.html")

        avatar_path = "admin.png"
        avatar = request.files.get("avatar")
        if avatar and avatar.filename:
            try:
                avatar_path = str(_save_avatar(avatar))
            except ValueError as exc:
                flash(str(exc), "error")
                return render_template("register.html")

        try:
            user_store.create_user(username, password, avatar_path)
        except ValueError as exc:
            flash(str(exc), "error")
            return render_template("register.html")

        flash("注册成功，请登录", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/account")
@login_required
def account():
    return render_template("account.html")


@app.route("/account/password", methods=["POST"])
@login_required
def account_password():
    username = session["username"]
    current = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")
    confirm = request.form.get("confirm_password", "")

    if not user_store.authenticate(username, current):
        flash("原始密码不正确", "error")
    elif new_password != confirm:
        flash("新密码与确认密码不一致", "error")
    else:
        try:
            user_store.update_password(username, new_password)
            flash("密码已更新", "success")
        except ValueError as exc:
            flash(str(exc), "error")
    return redirect(url_for("account"))


@app.route("/account/avatar", methods=["POST"])
@login_required
def account_avatar():
    avatar = request.files.get("avatar")
    if not avatar or not avatar.filename:
        flash("请选择头像图片", "error")
        return redirect(url_for("account"))
    try:
        avatar_path = _save_avatar(avatar)
        user_store.update_avatar(session["username"], avatar_path)
        flash("头像已更新", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    return redirect(url_for("account"))


@app.route("/account/recharge", methods=["POST"])
@login_required
def account_recharge():
    try:
        amount = float(request.form.get("amount", ""))
        user_store.add_balance(session["username"], amount)
        flash(f"成功充值 {amount:g} 元", "success")
    except ValueError:
        flash("请输入大于零的充值金额", "error")
    return redirect(url_for("account"))


@app.route("/avatar/<username>")
@login_required
def avatar(username):
    if username != session.get("username"):
        abort(403)
    user = user_store.get_user(username)
    path = resolve_avatar(user.avatar if user else "admin.png")
    if not path.exists():
        path = resolve_avatar("admin.png")
    return send_file(path)


@app.route("/media/<work_id>/<path:filename>")
@login_required
def media(work_id, filename):
    if work_id != session.get("work_id") or not WORK_ID_PATTERN.fullmatch(work_id):
        abort(404)
    return send_from_directory(WEB_RUNTIME_DIR / work_id, filename, max_age=0)


@app.route("/sample/<path:filename>")
def sample_media(filename):
    return send_from_directory(SAMPLES_DIR, filename)


@app.route("/assets/<path:filename>")
def asset_media(filename):
    return send_from_directory(UI_DIR, filename)


@app.route("/api/upload", methods=["POST"])
def api_upload():
    unauthorized = _api_login_required()
    if unauthorized:
        return unauthorized

    file_storage = request.files.get("file")
    if not file_storage or not file_storage.filename:
        return jsonify({"error": "请选择图片"}), 400
    try:
        work_id, destination = _store_source(file_storage)
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400

    session["source_name"] = file_storage.filename
    return jsonify(
        {
            "ok": True,
            "preview_url": _media_url(work_id, destination.name),
            "filename": file_storage.filename,
        }
    )


@app.route("/api/sample", methods=["POST"])
def api_sample():
    unauthorized = _api_login_required()
    if unauthorized:
        return unauthorized

    payload = request.get_json(silent=True) or {}
    filename = Path(str(payload.get("name", ""))).name
    source = SAMPLES_DIR / filename
    if not filename or not source.is_file() or not _allowed_file(filename):
        return jsonify({"error": "示例图片不存在"}), 404

    work_id, work_dir = _reset_work_dir()
    destination = work_dir / f"source{source.suffix.lower()}"
    shutil.copyfile(source, destination)
    session["source_name"] = filename
    return jsonify(
        {
            "ok": True,
            "preview_url": _media_url(work_id, destination.name),
            "filename": filename,
        }
    )


@app.route("/api/process", methods=["POST"])
def api_process():
    unauthorized = _api_login_required()
    if unauthorized:
        return unauthorized

    work_id = _work_id()
    work_dir = _work_dir(create=True)
    source = _source_path(work_dir)
    if not work_id or not source:
        return jsonify({"error": "请先上传图片或选择示例"}), 400

    payload = request.get_json(silent=True) or {}
    color = payload.get("color", "white")
    size_key = payload.get("size", "one_inch")
    beautify = payload.get("beautify", [])
    cloth = payload.get("cloth") or None

    if color not in COLORS:
        return jsonify({"error": "背景颜色无效"}), 400
    if size_key not in SIZE_PRESETS:
        return jsonify({"error": "尺寸选项无效"}), 400
    if not isinstance(beautify, list):
        beautify = []
    beautify = [item for item in beautify if item in BEAUTIFY_OPTIONS]
    if cloth not in CLOTHES:
        cloth = None

    result_path = work_dir / "result.jpg"
    result_path.unlink(missing_ok=True)

    try:
        from .image_ops import process_portrait

        process_portrait(
            source_path=source,
            output_path=result_path,
            color=color,
            size_key=size_key,
            beautify=beautify,
            cloth=cloth,
            work_dir=work_dir,
        )
    except MissingModelError as exc:
        return jsonify({"error": str(exc)}), 503
    except ModuleNotFoundError as exc:
        return (
            jsonify(
                {
                    "error": "图片处理依赖尚未安装，请执行 "
                    "pip install -r requirements.txt 后重试："
                    f"{exc.name}"
                }
            ),
            503,
        )
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 503
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 422
    except Exception as exc:
        app.logger.exception("ID photo processing failed")
        return jsonify({"error": f"生成失败：{exc}"}), 500

    return jsonify(
        {
            "ok": True,
            "preview_url": _media_url(work_id, result_path.name, cache_bust=True),
            "balance": user_store.get_balance(session["username"]),
        }
    )


@app.route("/download")
@login_required
def download():
    username = session["username"]
    work_dir = _work_dir()
    result_path = _result_path(work_dir)
    if not result_path:
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"error": "请先生成证件照"}), 400
        flash("请先生成证件照", "error")
        return redirect(url_for("index"))

    success, balance = user_store.deduct_balance(username, DOWNLOAD_COST)
    if not success:
        message = f"余额不足，当前余额 {balance:g}，下载需要 {DOWNLOAD_COST:g}"
        if request.headers.get("X-Requested-With") == "fetch":
            return jsonify({"error": message, "balance": balance}), 402
        flash(message, "error")
        return redirect(url_for("account"))

    response = send_file(
        result_path,
        as_attachment=True,
        download_name="smart_id_photo.jpg",
        mimetype="image/jpeg",
    )
    response.headers["X-Balance-Left"] = f"{balance:g}"
    return response


@app.errorhandler(413)
def file_too_large(_):
    message = "图片过大，请上传 20MB 以内的图片"
    if request.path.startswith("/api/"):
        return jsonify({"error": message}), 413
    flash(message, "error")
    return redirect(url_for("index"))


def main():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host=host, port=port, debug=debug, use_reloader=debug)


if __name__ == "__main__":
    main()
