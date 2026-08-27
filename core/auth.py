import json
import os
import hashlib


USERS_FILE = os.path.join(
    "data",
    "users.json"
)


def _ensure_users_file():

    os.makedirs("data", exist_ok=True)

    if not os.path.exists(USERS_FILE):

        with open(
            USERS_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                {},
                file,
                indent=4
            )


def _hash_password(password):

    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def load_users():

    _ensure_users_file()

    try:

        with open(
            USERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    except:

        return {}


def save_users(users):

    _ensure_users_file()

    with open(
        USERS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            users,
            file,
            indent=4
        )


def create_user(username, password):

    username = username.strip()

    if not username:
        return False, "Username cannot be empty."

    if not password:
        return False, "Password cannot be empty."

    users = load_users()

    if username in users:

        return False, "Username already exists."

    users[username] = {
        "password": _hash_password(password),
        "mind_score": 0,
        "activities": 0
    }

    save_users(users)

    return True, "Account created successfully."


def login_user(username, password):

    username = username.strip()

    users = load_users()

    if username not in users:

        return False

    stored_password = users[username]["password"]

    entered_password = _hash_password(password)

    if stored_password == entered_password:

        return True

    return False


def get_user(username):

    users = load_users()

    return users.get(username, {})


def update_user(username, mind_score=None, activities=None):

    users = load_users()

    if username not in users:
        return

    if mind_score is not None:

        users[username]["mind_score"] = mind_score

    if activities is not None:

        users[username]["activities"] = activities

    save_users(users)