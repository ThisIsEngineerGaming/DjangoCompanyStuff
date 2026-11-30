"""Page-by-page output of the catalog: /products/?page=2."""
from django.core.paginator import Paginator

PER_PAGE = 25


def paginate(request, queryset):
    """
    The page asked for in ?page=N. A value that is not a number gives the
    first page; a number outside the range gives the last one.
    """
    paginator = Paginator(queryset, PER_PAGE)
    page = paginator.get_page(request.GET.get('page'))
    # Long lists are shortened: 1 … 4 5 [6] 7 8 … 20
    page.links = list(paginator.get_elided_page_range(page.number, on_each_side=2, on_ends=1))
    return page
