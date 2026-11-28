from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from . import store
from .auth import current_user, log_in, log_out
from .forms import LoginForm, RegisterForm


@never_cache
def register(request):
    """/register/ -> creates an account and logs the new user in at once."""
    if current_user(request):
        return redirect('home')
    form = RegisterForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        try:
            user = store.create_user(data['username'], data['email'], data['password'])
        except store.UserExists as error:
            text = {'username': 'This login is already taken.',
                    'email': 'This email is already registered.'}
            form.add_error(error.field, text[error.field])
        else:
            log_in(request, user)
            return redirect('home')

    return render(request, 'accounts/register.html', {'section': 'register', 'form': form})


@never_cache
def login_page(request):
    """/login/ -> the login form."""
    if current_user(request):
        return redirect('home')
    form = LoginForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        log_in(request, form.user)
        return redirect('home')

    return render(request, 'accounts/login.html', {'section': 'login', 'form': form})


@require_POST
def logout_page(request):
    log_out(request)
    return redirect('login')
