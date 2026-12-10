"""
API controllers. Each one returns JSON (or the browsable API in a web browser).
The HTML pages of the site stay as they were.
"""
from django.db.models import Count, F, Q
from rest_framework import filters, mixins, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAdminUser

from products.models import Category, Order, Product
from sections.data import SECTIONS

from .permissions import IsStaffOrReadOnly
from .serializers import (AboutEntrySerializer, CategorySerializer, ManagerSerializer,
                          NewsSerializer, OfficeSerializer, OrderSerializer, ProductSerializer)


def _flag(value):
    """?in_stock=true / ?in_stock=false; anything else means "do not filter"."""
    return {'true': True, '1': True, 'false': False, '0': False}.get((value or '').lower())


def filter_products(queryset, params):
    category = params.get('category')
    if category:
        queryset = queryset.filter(category__slug=category)

    in_stock = _flag(params.get('in_stock'))
    if in_stock is not None:
        condition = Q(stock__gt=0)
        queryset = queryset.filter(condition if in_stock else ~condition)

    on_sale = _flag(params.get('on_sale'))
    if on_sale is not None:
        condition = Q(old_price__isnull=False, old_price__gt=F('price'))
        queryset = queryset.filter(condition if on_sale else ~condition)
    return queryset


class ProductViewSet(viewsets.ModelViewSet):
    """
    Products of the catalog.

    Filters: `?category=women`, `?in_stock=true`, `?on_sale=true`,
    `?search=warm`, `?ordering=price` (or `-price`), `?page=2`, `?page_size=5`.
    """
    serializer_class = ProductSerializer
    permission_classes = [IsStaffOrReadOnly]
    lookup_field = 'slug'
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description', 'tags_text']
    ordering_fields = ['id', 'name', 'price', 'stock']
    ordering = ['id']

    def get_queryset(self):
        queryset = Product.objects.select_related('category')
        if self.action == 'list':
            queryset = filter_products(queryset, self.request.query_params)
        return queryset


class CategoryViewSet(viewsets.ModelViewSet):
    """Categories of the catalog. `/categories/<slug>/products/` lists one category."""
    serializer_class = CategorySerializer
    permission_classes = [IsStaffOrReadOnly]
    lookup_field = 'slug'

    def get_queryset(self):
        return Category.objects.annotate(product_count=Count('products')).order_by(
            'sort_order', 'name')

    @action(detail=True, serializer_class=ProductSerializer)
    def products(self, request, slug=None):
        queryset = self.get_object().products.select_related('category').order_by('id')
        page = self.paginate_queryset(queryset)
        return self.get_paginated_response(self.get_serializer(page, many=True).data)


class OrderViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin,
                   mixins.UpdateModelMixin, mixins.DestroyModelMixin,
                   viewsets.GenericViewSet):
    """Orders (staff only: they contain personal data). Filter: `?status=new`."""
    serializer_class = OrderSerializer
    permission_classes = [IsAdminUser]

    def get_queryset(self):
        queryset = Order.objects.all()
        status = self.request.query_params.get('status')
        if self.action == 'list' and status:
            queryset = queryset.filter(status=status)
        return queryset


# ---------------------------------------------------- content from sections/data.py

def section_items(section, key):
    """Items of all subsections of a section; `key` receives the subsection slug."""
    return [{**item, key: slug}
            for slug, sub in SECTIONS[section]['subsections'].items()
            for item in sub['items']]


class ContentViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """Read-only collection built from a list of dicts."""
    section = None  # key in SECTIONS
    group_by = None  # name of the field (and of the ?filter) for the subsection

    def get_queryset(self):
        items = section_items(self.section, self.group_by)
        wanted = self.request.query_params.get(self.group_by)
        if wanted:
            items = [item for item in items if item[self.group_by] == wanted]
        return items


class NewsViewSet(ContentViewSet):
    """News, newest first. Filter: `?category=company|products|events`."""
    serializer_class = NewsSerializer
    section = 'news'
    group_by = 'category'

    def get_queryset(self):
        return sorted(super().get_queryset(), key=lambda item: item['date'], reverse=True)


class ManagerViewSet(ContentViewSet):
    """Management. Filter: `?group=board|executives|departments`."""
    serializer_class = ManagerSerializer
    section = 'management'
    group_by = 'group'


class OfficeViewSet(ContentViewSet):
    """Offices. Filter: `?country=france|ukraine|austria`."""
    serializer_class = OfficeSerializer
    section = 'contacts'
    group_by = 'country'

    def get_queryset(self):
        offices = []
        for item in super().get_queryset():
            address, phone, email = item['lines']
            offices.append({**item, 'address': address, 'phone': phone, 'email': email})
        return offices


class AboutViewSet(ContentViewSet):
    """About the company. Filter: `?topic=history|mission|values`."""
    serializer_class = AboutEntrySerializer
    section = 'about'
    group_by = 'topic'
