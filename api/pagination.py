from rest_framework.pagination import PageNumberPagination

from products.pagination import PER_PAGE


class CollectionPagination(PageNumberPagination):
    """Every collection looks the same: {count, next, previous, results}."""
    page_size = PER_PAGE
    page_size_query_param = 'page_size'  # ?page_size=5
    max_page_size = 100
