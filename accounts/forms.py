from django import forms
from django.core.validators import RegexValidator

from complaints.forms import email_validator

from . import store

username_validator = RegexValidator(
    regex=r'^[\w.-]+\Z',
    message='Use only letters, digits, dots, hyphens and underscores.',
)


class BaseForm(forms.Form):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('label_suffix', '')
        super().__init__(*args, **kwargs)


class RegisterForm(BaseForm):
    username = forms.CharField(
        label='Login', min_length=3, max_length=30, validators=[username_validator],
        widget=forms.TextInput(attrs={'autocomplete': 'username'}),
    )
    email = forms.CharField(
        label='Email', max_length=254, validators=[email_validator],
        widget=forms.EmailInput(attrs={'autocomplete': 'email'}),
    )
    password = forms.CharField(
        label='Password', min_length=8, max_length=128, strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )
    password_confirm = forms.CharField(
        label='Confirm password', max_length=128, strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'new-password'}),
    )

    def clean(self):
        data = super().clean()
        password, confirm = data.get('password'), data.get('password_confirm')
        if password and confirm and password != confirm:
            self.add_error('password_confirm', 'The passwords do not match.')
        return data


class LoginForm(BaseForm):
    username = forms.CharField(
        label='Login', max_length=30,
        widget=forms.TextInput(attrs={'autocomplete': 'username'}),
    )
    password = forms.CharField(
        label='Password', max_length=128, strip=False,
        widget=forms.PasswordInput(attrs={'autocomplete': 'current-password'}),
    )

    def clean(self):
        data = super().clean()
        if 'username' in data and 'password' in data:
            self.user = store.authenticate(data['username'], data['password'])
            if not self.user:
                raise forms.ValidationError('Wrong login or password.')
        return data
