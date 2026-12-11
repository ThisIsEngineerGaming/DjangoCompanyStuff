from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.templatetags.static import static


class Category(models.Model):
    """A subsection of the catalog: /products/<slug>/."""
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(unique=True, help_text='Used in the address, e.g. "women".')
    intro = models.CharField(max_length=200, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    IMAGES = [
        ('', 'No picture'),
        ('slipper-purple.svg', 'Purple slipper'),
        ('slipper-orange.svg', 'Orange slipper'),
        ('slipper-dark.svg', 'Dark slipper'),
    ]

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True, help_text='Used in the address, e.g. "cloud-walker".')
    price = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0.01)])
    old_price = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True,
                                    validators=[MinValueValidator(0.01)],
                                    help_text='Fill in when the product is on sale.')
    stock = models.PositiveIntegerField('Pieces in stock', default=0)
    image = models.CharField(max_length=100, blank=True, choices=IMAGES)
    photo = models.ImageField(upload_to='products/', blank=True,
                              help_text='Photo of the product or service. Shown instead of the drawing.')
    tags_text = models.CharField('Tags', max_length=200, blank=True, help_text='Comma separated.')
    description = models.CharField('Short description', max_length=250)
    # Extra information shown on the product page.
    details = models.TextField('Full description', blank=True)
    material = models.CharField(max_length=100, blank=True)
    sole = models.CharField(max_length=100, blank=True)
    colour = models.CharField(max_length=60, blank=True)
    sizes = models.CharField(max_length=60, blank=True,
                             validators=[RegexValidator(r'^[\w ,./–-]*\Z', 'Use letters, digits, commas and dashes.')])
    care = models.CharField('Care instructions', max_length=200, blank=True)
    warranty_months = models.PositiveSmallIntegerField('Warranty (months)', default=0)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name

    @property
    def picture_url(self):
        """The uploaded photo, otherwise the chosen drawing, otherwise ''."""
        if self.photo:
            return self.photo.url
        return static(f'img/{self.image}') if self.image else ''

    @property
    def tags(self):
        return [tag.strip() for tag in self.tags_text.split(',') if tag.strip()]

    @property
    def in_stock(self):
        return self.stock > 0

    @property
    def on_sale(self):
        return self.old_price is not None and self.old_price > self.price

    @property
    def discount_percent(self):
        if not self.on_sale:
            return 0
        return round((1 - self.price / self.old_price) * 100)


class Order(models.Model):
    """Created by the "Buy now" button on a product page."""
    STATUSES = [('new', 'New'), ('shipped', 'Shipped'), ('done', 'Completed'), ('cancelled', 'Cancelled')]

    product = models.ForeignKey(Product, null=True, on_delete=models.SET_NULL, related_name='orders')
    # Copies, so the order stays readable if the product changes or is deleted.
    product_name = models.CharField(max_length=100)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    quantity = models.PositiveSmallIntegerField(default=1)
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    status = models.CharField(max_length=10, choices=STATUSES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']

    def __str__(self):
        return f'Order #{self.pk}: {self.product_name} x {self.quantity}'

    @property
    def total(self):
        return self.unit_price * self.quantity
