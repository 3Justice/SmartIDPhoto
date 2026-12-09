"""Plain-text user and balance storage used by the web application."""

from dataclasses import dataclass
import threading

from .config import (
    BALANCE_FILE,
    PERMANENT_LOG_FILE,
    REGISTERED_USERS_FILE,
    ensure_directories,
)


_lock = threading.RLock()


@dataclass(frozen=True)
class User:
    username: str
    password: str
    avatar: str


def _atomic_write(path, content):
    temporary = path.with_name(f"{path.name}.tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)


def _parse_user_line(line):
    parts = [part.strip() for part in line.rstrip("\n").split(",", 2)]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return None
    avatar = parts[2] if len(parts) > 2 and parts[2] else "admin.png"
    return User(username=parts[0], password=parts[1], avatar=avatar)


def _validate_credentials(username, password):
    if not username or len(username) > 32:
        raise ValueError("用户名长度需在 1-32 个字符之间")
    if any(character in username for character in ",\r\n\t"):
        raise ValueError("用户名不能包含逗号、换行或制表符")
    if not password or len(password) > 64:
        raise ValueError("密码长度需在 1-64 个字符之间")
    if any(character in password for character in ",\r\n"):
        raise ValueError("密码不能包含逗号或换行")


def read_users():
    ensure_directories()
    users = {}
    with _lock:
        with open(REGISTERED_USERS_FILE, "r", encoding="utf-8") as file:
            for line in file:
                user = _parse_user_line(line)
                if user:
                    users[user.username] = user
    return users


def get_user(username):
    return read_users().get(username)


def authenticate(username, password):
    user = get_user(username)
    if user and user.password == password:
        return user
    return None


def create_user(username, password, avatar="admin.png"):
    _validate_credentials(username, password)
    with _lock:
        if username in read_users():
            raise ValueError("该用户名已被注册")
        with open(REGISTERED_USERS_FILE, "a", encoding="utf-8") as file:
            file.write(f"{username}, {password}, {avatar}\n")
        if not has_balance_entry(username):
            set_balance(username, 0)


def update_password(username, new_password):
    _validate_credentials(username, new_password)
    with _lock:
        users = read_users()
        user = users.get(username)
        if not user:
            raise ValueError("用户不存在")
        users[username] = User(username, new_password, user.avatar)
        content = "".join(
            f"{item.username}, {item.password}, {item.avatar}\n"
            for item in users.values()
        )
        _atomic_write(REGISTERED_USERS_FILE, content)


def update_avatar(username, avatar_path):
    with _lock:
        users = read_users()
        user = users.get(username)
        if not user:
            raise ValueError("用户不存在")
        users[username] = User(username, user.password, str(avatar_path))
        content = "".join(
            f"{item.username}, {item.password}, {item.avatar}\n"
            for item in users.values()
        )
        _atomic_write(REGISTERED_USERS_FILE, content)


def append_login(username):
    ensure_directories()
    with _lock:
        with open(PERMANENT_LOG_FILE, "a", encoding="utf-8") as file:
            file.write(f"{username}\n")


def _read_balance_lines():
    ensure_directories()
    with open(BALANCE_FILE, "r", encoding="utf-8") as file:
        return file.readlines()


def has_balance_entry(username):
    with _lock:
        for line in _read_balance_lines():
            name, separator, _ = line.strip().partition(":")
            if separator and name.strip() == username:
                return True
    return False


def get_balance(username):
    balance = 0.0
    with _lock:
        for line in _read_balance_lines():
            name, separator, value = line.strip().partition(":")
            if not separator or name.strip() != username:
                continue
            try:
                balance = float(value.strip())
            except ValueError:
                continue
    return balance


def set_balance(username, balance):
    with _lock:
        kept_lines = []
        for line in _read_balance_lines():
            name, separator, _ = line.strip().partition(":")
            if separator and name.strip() == username:
                continue
            if line.strip():
                kept_lines.append(line.rstrip("\n"))
        kept_lines.append(f"{username}: {float(balance):g}")
        _atomic_write(BALANCE_FILE, "\n".join(kept_lines) + "\n")


def add_balance(username, amount):
    amount = float(amount)
    if amount <= 0:
        raise ValueError("充值金额必须大于零")
    with _lock:
        new_balance = get_balance(username) + amount
        set_balance(username, new_balance)
    return new_balance


def deduct_balance(username, amount):
    amount = float(amount)
    with _lock:
        current = get_balance(username)
        if current < amount:
            return False, current
        new_balance = current - amount
        set_balance(username, new_balance)
    return True, new_balance
