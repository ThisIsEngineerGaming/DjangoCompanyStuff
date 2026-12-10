from decimal import Decimal

from django.templatetags.static import static
from rest_framework import serializers

from products.models import Category, Order, Product


class CategorySerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='api:category-detail', lookup_field='slug')
    products_url = serializers.HyperlinkedIdentityField(
        view_name='api:category-products', lookup_field='slug')
    product_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Category
        fields = ['url', 'name', 'slug', 'intro', 'sort_order', 'product_count', 'products_url']


class ProductSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='api:product-detail', lookup_field='slug')
    category = serializers.SlugRelatedField(slug_field='slug', queryset=Category.objects.all())
    tags = serializers.ListField(child=serializers.CharField(), read_only=True)
    tags_text = serializers.CharField(
        required=False, allow_blank=True, max_length=200, label='Tags',
        help_text='Comma separated.')
    in_stock = serializers.BooleanField(read_only=True)
    on_sale = serializers.BooleanField(read_only=True)
    discount_percent = serializers.IntegerField(read_only=True)
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            'url', 'name', 'slug', 'category', 'price', 'old_price', 'on_sale', 'discount_percent',
            'stock', 'in_stock', 'tags', 'tags_text', 'description', 'details', 'material', 'sole',
            'colour', 'sizes', 'care', 'warranty_months', 'image', 'image_url',
        ]
        # The model's limit is a float; DRF wants a Decimal.
        extra_kwargs = {'price': {'min_value': Decimal('0.01')},
                        'old_price': {'min_value': Decimal('0.01')}}

    def get_image_url(self, product):
        if not product.image:
            return None
        return self.context['request'].build_absolute_uri(static(f'img/{product.image}'))

    def validate(self, data):
        # The same rule as in the admin panel; PATCH may send only one of the two prices.
        price = data.get('price', getattr(self.instance, 'price', None))
        old_price = data.get('old_price', getattr(self.instance, 'old_price', None))
        if price is not None and old_price is not None and old_price <= price:
            raise serializers.ValidationError(
                {'old_price': 'The old price must be higher than the current price.'})
        return data


class OrderSerializer(serializers.ModelSerializer):
    url = serializers.HyperlinkedIdentityField(view_name='api:order-detail')
    total = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)

    class Meta:
        model = Order
        fields = ['url', 'id', 'product_name', 'unit_price', 'quantity', 'total',
                  'customer_name', 'phone', 'email', 'status', 'created_at']
        # Staff may change only the status.
        read_only_fields = ['product_name', 'unit_price', 'quantity',
                            'customer_name', 'phone', 'email', 'created_at']


# The content of the other sections lives in sections/data.py (plain dicts).

class NewsSerializer(serializers.Serializer):
    title = serializers.CharField(source='heading')
    date = serializers.DateField()
    text = serializers.CharField()
    category = serializers.CharField()


class ManagerSerializer(serializers.Serializer):
    name = serializers.CharField(source='heading')
    position = serializers.CharField(source='role')
    bio = serializers.CharField(source='text')
    group = serializers.CharField()


class OfficeSerializer(serializers.Serializer):
    country = serializers.CharField()
    city = serializers.CharField(source='heading')
    address = serializers.CharField()
    phone = serializers.CharField()
    email = serializers.EmailField()


class AboutEntrySerializer(serializers.Serializer):
    topic = serializers.CharField()
    title = serializers.CharField(source='heading')
    text = serializers.CharField(allow_null=True, default=None)
