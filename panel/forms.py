from django import forms

from products.models import Category, Order, Product


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'slug', 'intro', 'sort_order']


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['category', 'name', 'slug', 'price', 'old_price', 'stock', 'image', 'photo', 'tags_text',
                  'description', 'details', 'material', 'sole', 'colour', 'sizes', 'care',
                  'warranty_months']
        widgets = {'details': forms.Textarea(attrs={'rows': 3})}

    def clean(self):
        data = super().clean()
        price, old_price = data.get('price'), data.get('old_price')
        if price and old_price and old_price <= price:
            self.add_error('old_price', 'The old price must be higher than the current price.')
        return data


class OrderStatusForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['status']
