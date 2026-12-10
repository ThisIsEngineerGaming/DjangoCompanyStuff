"""
Naming rules of the API:
  * a version prefix: /api/v1/
  * plural nouns, lower case, words joined with "-"; no verbs
    (the action is the HTTP method: GET, POST, PUT, PATCH, DELETE)
  * /<collection>/ and /<collection>/<id or slug>/
  * at most one level of nesting: /categories/<slug>/products/
  * filtering, sorting and pages go to the query string
  * always a trailing slash
"""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import views

app_name = 'api'

router = DefaultRouter()
router.register('products', views.ProductViewSet, basename='product')
router.register('categories', views.CategoryViewSet, basename='category')
router.register('orders', views.OrderViewSet, basename='order')
router.register('news', views.NewsViewSet, basename='news')
router.register('managers', views.ManagerViewSet, basename='manager')
router.register('offices', views.OfficeViewSet, basename='office')
router.register('about-entries', views.AboutViewSet, basename='about-entry')

urlpatterns = [path('', include(router.urls))]
