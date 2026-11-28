from django import forms

from complaints.forms import email_validator, phone_validator

from .models import Order


class OrderForm(forms.ModelForm):
    quantity = forms.IntegerField(min_value=1, max_value=99, initial=1)
    phone = forms.CharField(max_length=20, validators=[phone_validator], label='Contact phone')
    email = forms.CharField(max_length=254, validators=[email_validator], widget=forms.EmailInput)

    class Meta:
        model = Order
        fields = ['customer_name', 'phone', 'email', 'quantity']
        labels = {'customer_name': 'Your name'}

    def __init__(self, *args, **kwargs):
        kwargs.setdefault('label_suffix', '')
        super().__init__(*args, **kwargs)

    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not 10 <= sum(char.isdigit() for char in phone) <= 15:
            raise forms.ValidationError('The phone number must contain 10 to 15 digits.')
        return phone


class CheckoutForm(OrderForm):
    """Contact details only: the quantities come from the cart."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        del self.fields['quantity']
