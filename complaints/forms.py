"""Form "Complaint about a product or service" with validation."""
from django import forms
from django.core.validators import RegexValidator
from django.utils import timezone

# Letters of any alphabet; a hyphen or apostrophe is allowed only
# between letters (Анна-Марія, Мар'яна, O'Brien).
name_validator = RegexValidator(
    regex=r"^[^\W\d_]+(?:[-'’ʼ][^\W\d_]+)*\Z",
    message='Only letters are allowed (a hyphen or apostrophe may appear between them).',
)

# Optional "+", then digits, spaces, hyphens and brackets.
phone_validator = RegexValidator(
    regex=r'^\+?[0-9 ()\-]+\Z',
    message="Use only digits, spaces, brackets, hyphens and a leading '+'.",
)

# Latin letters, digits and special characters allowed in email addresses.
# Dots cannot be first, last or doubled; domain parts cannot start/end with "-".
email_validator = RegexValidator(
    regex=(
        r"^[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
        r'@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}\Z'
    ),
    message='Enter a valid email address, for example name@example.com.',
)


class ComplaintForm(forms.Form):
    first_name = forms.CharField(
        label='First name', min_length=2, max_length=50, validators=[name_validator],
    )
    last_name = forms.CharField(
        label='Last name', min_length=2, max_length=50, validators=[name_validator],
    )
    phone = forms.CharField(
        label='Contact phone', max_length=20, validators=[phone_validator],
        widget=forms.TextInput(attrs={'type': 'tel', 'placeholder': '+38 (067) 123-45-67'}),
    )
    email = forms.CharField(
        label='Email', max_length=254, validators=[email_validator],
        widget=forms.EmailInput(attrs={'placeholder': 'name@example.com'}),
    )
    product = forms.CharField(
        label='Product or service name', min_length=2, max_length=100,
    )
    purchase_date = forms.DateField(
        label='Purchase date',
        widget=forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
    )
    description = forms.CharField(
        label='Problem description', min_length=10, max_length=2000,
        widget=forms.Textarea(attrs={'rows': 6}),
    )

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('label_suffix', '')
        super().__init__(*args, **kwargs)
        # The calendar does not offer future dates.
        self.fields['purchase_date'].widget.attrs['max'] = timezone.localdate().isoformat()

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        digits = sum(char.isdigit() for char in phone)
        if not 10 <= digits <= 15:
            raise forms.ValidationError('The phone number must contain 10 to 15 digits.')
        return phone

    def clean_email(self):
        email = self.cleaned_data['email']
        if len(email.split('@')[0]) > 64:
            raise forms.ValidationError('The part before "@" cannot be longer than 64 characters.')
        return email

    def clean_purchase_date(self):
        purchase_date = self.cleaned_data['purchase_date']
        if purchase_date > timezone.localdate():
            raise forms.ValidationError('The purchase date cannot be in the future.')
        return purchase_date
