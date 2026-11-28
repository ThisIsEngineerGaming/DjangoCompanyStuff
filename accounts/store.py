"""
Site users kept in memory (no models, no database).
All accounts disappear when the server process restarts.
"""
import secrets
import threading

from django.contrib.auth.hashers import check_password, make_password

_users = {}  # {login in lower case: user dict}
_lock = threading.Lock()


class UserExists(Exception):
    def __init__(self, field):
        super().__init__(field)
        self.field = field  # 'username' or 'email'


def create_user(username, email, password):
    user = {
        'username': username,
        'email': email.lower(),
        'password': make_password(password),  # only the hash is stored
        # Tells this account apart from one registered later with the same login.
        'token': secrets.token_hex(16),
    }
    with _lock:
        if username.lower() in _users:
            raise UserExists('username')
        if any(other['email'] == user['email'] for other in _users.values()):
            raise UserExists('email')
        _users[username.lower()] = user
    return user


def get_user(username):
    return _users.get(username.lower())


def authenticate(username, password):
    """The user if the login and password match, otherwise None."""
    user = get_user(username)
    if user and check_password(password, user['password']):
        return user
    return None


def clear():
    """Removes all users (used by the tests)."""
    with _lock:
        _users.clear()
