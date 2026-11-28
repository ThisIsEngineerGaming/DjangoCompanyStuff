from django.contrib import messages
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.functional import cached_property
from django.views.decorators.http import require_POST
from django.views.generic import DetailView

from sections.views import SectionView

from .cart import Cart
from .classes import summarize
from .forms import CheckoutForm, OrderForm
from .models import Category, Order, Product


class ProductsView(SectionView):
    """Reuses the generic section controller; the data comes from the database."""
    section_key = 'products'
    index_template = 'products.html'

    @cached_property
    def sections_data(self):
        subsections = {
            category.slug: {
                'title': category.name,
                'intro': category.intro,
                'items': list(category.products.all()),
            }
            for category in Category.objects.prefetch_related('products')
        }
        return {'products': {'title': 'Products', 'subsections': subsections}}

    def get_template_names(self):
        if self.subsection:
            return ['product_list.html']
        return [self.index_template]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.subsection:
            context['stats'] = summarize(self.subsection['items'])
        return context

    def get_index_context(self):
        """A nested dict: summary + categories, each with a list of products."""
        categories = []
        all_products = []
        for slug, sub in self.sections_data[self.section_key]['subsections'].items():
            categories.append({
                'title': sub['title'],
                'intro': sub['intro'],
                'url': reverse('products-sub', kwargs={'slug': slug}),
                'products': sub['items'],
            })
            all_products.extend(sub['items'])
        return {'catalog': {
            'summary': summarize(all_products),
            'categories': categories,
        }}


class ProductDetailView(DetailView):
    """/product/<slug>/ -> the page of one product."""
    queryset = Product.objects.select_related('category')
    template_name = 'product_detail.html'
    extra_context = {'section': 'products'}

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related'] = self.object.category.products.exclude(pk=self.object.pk)[:3]
        return context


def buy(request, slug):
    """/product/<slug>/buy/ -> the order form; a valid POST saves an Order."""
    product = get_object_or_404(Product, slug=slug)
    form = OrderForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        quantity = form.cleaned_data['quantity']
        with transaction.atomic():
            # Takes the pieces only if there are enough of them right now.
            reserved = Product.objects.filter(pk=product.pk, stock__gte=quantity).update(
                stock=F('stock') - quantity)
            if reserved:
                order = form.save(commit=False)
                order.product = product
                order.product_name = product.name
                order.unit_price = product.price
                order.save()
        if reserved:
            messages.success(request, f'Thank you! Order #{order.pk} for {quantity} x '
                                      f'{product.name} has been placed.')
            return redirect('product-detail', slug=product.slug)
        product.refresh_from_db()
        form.add_error('quantity', f'Only {product.stock} left in stock.')

    return render(request, 'buy.html', {'section': 'products', 'product': product, 'form': form})


@require_POST
def cart_add(request, slug):
    product = get_object_or_404(Product, slug=slug)
    cart = Cart(request)
    wanted = cart.quantity(product.pk) + max(_number(request.POST.get('quantity')), 1)
    saved = cart.set(product, wanted)
    if saved < wanted:
        messages.warning(request, f'Only {product.stock} x {product.name} in stock. '
                                  f'Your cart has {saved}.')
    else:
        messages.success(request, f'{product.name} added to your cart.')
    return redirect('product-detail', slug=product.slug)


@require_POST
def cart_update(request, pk):
    """Changes the quantity of one line; 0 removes it."""
    product = get_object_or_404(Product, pk=pk)
    Cart(request).set(product, _number(request.POST.get('quantity')))
    return redirect('cart')


def cart_page(request):
    """/cart/ -> the cart; a valid POST of the contact form places the order."""
    cart = Cart(request)
    form = CheckoutForm(request.POST or None)

    if request.method == 'POST' and form.is_valid() and cart.lines():
        try:
            orders = _place_orders(cart.lines(), form.cleaned_data)
        except NotEnoughStock as error:
            messages.error(request, f'Not enough stock for {error}. Please change the quantity.')
        else:
            cart.clear()
            numbers = ', '.join(f'#{order.pk}' for order in orders)
            messages.success(request, f'Thank you! Your order has been placed ({numbers}).')
            return redirect('cart')

    lines = cart.lines()
    return render(request, 'cart.html', {
        'section': 'cart',
        'lines': lines,
        'total': sum(line['total'] for line in lines),
        'form': form,
    })


class NotEnoughStock(Exception):
    pass


@transaction.atomic
def _place_orders(lines, customer):
    """One Order per cart line. If any line fails, nothing is saved."""
    orders = []
    for line in lines:
        product, quantity = line['product'], line['quantity']
        reserved = Product.objects.filter(pk=product.pk, stock__gte=quantity).update(
            stock=F('stock') - quantity)
        if not reserved:
            raise NotEnoughStock(product.name)
        orders.append(Order.objects.create(
            product=product, product_name=product.name, unit_price=product.price,
            quantity=quantity, **customer))
    return orders


def _number(text):
    """A whole number from a form field; 0 for anything else."""
    try:
        return max(int(text), 0)
    except (TypeError, ValueError):
        return 0
