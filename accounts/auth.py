"""Logging in and out, and protecting pages. Only the session knows who is logged in."""
from functools import wraps

from django.middleware.csrf import rotate_token
from django.shortcuts import redirect

from . import store

SESSION_KEY = 'site_user'


def current_user(request):
    """The logged-in user, or None."""
    session = getattr(request, 'session', None)
    data = session.get(SESSION_KEY) if session is not None else None
    if not data:
        return None
    user = store.get_user(data['username'])
    # After a server restart the session may outlive the account.
    if user and user['token'] == data['token']:
        return user
    return None


def log_in(request, user):
    data = {'username': user['username'], 'token': user['token']}
    previous = request.session.get(SESSION_KEY)
    if previous and previous != data:
        request.session.flush()  # do not pass another user's data (cart) on
    else:
        request.session.cycle_key()  # new session id, the cart is kept
    request.session[SESSION_KEY] = data
    rotate_token(request)


def log_out(request):
    request.session.flush()


def site_login_required(view):
    """Guests are sent to the login page."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not current_user(request):
            return redirect('login')
        return view(request, *args, **kwargs)
    return wrapper


def site_user(request):
    """Context processor: {{ site_user }} in every template."""
    return {'site_user': current_user(request)}
