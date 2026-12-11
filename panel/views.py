"""
Custom admin panel for the product catalog.

One page, like in the course example: every form sends a hidden `action`
field ("create_product", "delete_category", ...). After a successful action
the view redirects back (Post/Redirect/Get) and shows a message.
"""
from django.contrib import messages
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Count
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render

from products.models import Category, Order, Product

from .forms import CategoryForm, OrderStatusForm, ProductForm

staff_required = user_passes_test(lambda user: user.is_staff, login_url='panel-login')

MODELS = {'category': Category, 'product': Product, 'order': Order}
FORMS = {'category': CategoryForm, 'product': ProductForm}


@staff_required
def index(request):
    create_forms = {kind: form(prefix=f'new-{kind}') for kind, form in FORMS.items()}
    edit = None  # what the edit window shows: {'kind', 'object', 'form'}

    if request.method == 'POST':
        verb, _, kind = request.POST.get('action', '').partition('_')
        if kind not in MODELS or verb not in ('create', 'update', 'delete'):
            return HttpResponseBadRequest('Unknown action.')

        if verb == 'create' and kind in FORMS:
            form = create_forms[kind] = FORMS[kind](request.POST, request.FILES, prefix=f'new-{kind}')
        else:
            obj = _find(MODELS[kind], request.POST.get('id'))
            if verb == 'delete':
                name = str(obj)
                obj.delete()
                messages.success(request, f'Deleted {kind}: {name}')
                return redirect('panel')
            if verb != 'update':
                return HttpResponseBadRequest('Unknown action.')
            if kind == 'order':
                form = OrderStatusForm(request.POST, instance=obj)
            else:
                form = FORMS[kind](request.POST, request.FILES, instance=obj, prefix='edit')
                edit = {'kind': kind, 'object': obj, 'form': form}

        if form.is_valid():
            saved = form.save()
            messages.success(request, f'{verb.title()}d {kind}: {saved}')
            return redirect('panel')
        messages.error(request, 'Not saved. Please check the highlighted fields.')

    elif request.GET.get('edit') in FORMS:
        kind = request.GET['edit']
        obj = _find(MODELS[kind], request.GET.get('id'))
        edit = {'kind': kind, 'object': obj, 'form': FORMS[kind](instance=obj, prefix='edit')}

    return render(request, 'panel/index.html', {
        'categories': Category.objects.annotate(product_count=Count('products')),
        'products': Product.objects.select_related('category').order_by('-id'),
        'orders': Order.objects.all(),
        'statuses': Order.STATUSES,
        'category_form': create_forms['category'],
        'product_form': create_forms['product'],
        'edit': edit,
    })


def _find(model, pk):
    """The object with this id, or a 404 page (also for a malformed id)."""
    if not str(pk).isdecimal():
        pk = 0
    return get_object_or_404(model, pk=pk)
