"""The shopping cart, kept in the visitor's session as {product id: quantity}."""
from .models import Product

SESSION_KEY = 'cart'
MAX_QUANTITY = 99


class Cart:
    def __init__(self, request):
        self.session = request.session
        self.items = self.session.get(SESSION_KEY, {})

    def quantity(self, product_id):
        return self.items.get(str(product_id), 0)

    def set(self, product, quantity):
        """Stores the quantity, limited by the stock. Returns what was stored."""
        quantity = max(0, min(quantity, product.stock, MAX_QUANTITY))
        if quantity:
            self.items[str(product.pk)] = quantity
        else:
            self.items.pop(str(product.pk), None)
        self.session[SESSION_KEY] = self.items
        return quantity

    def lines(self):
        """Products in the cart; deleted products are skipped."""
        products = Product.objects.in_bulk([int(pk) for pk in self.items])
        return [
            {'product': product, 'quantity': self.items[str(pk)],
             'total': product.price * self.items[str(pk)]}
            for pk, product in sorted(products.items())
        ]

    def clear(self):
        self.items = {}
        self.session.pop(SESSION_KEY, None)


def cart_count(request):
    """Context processor: the number shown next to "Cart" in the menu."""
    session = getattr(request, 'session', {})
    return {'cart_count': sum(session.get(SESSION_KEY, {}).values())}
