from django.urls import path

from sections.urls import catch_all, section_routes

from . import views

urlpatterns = section_routes('products', views.ProductsView, 'products')
urlpatterns += [
    path('product/<slug:slug>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('product/<slug:slug>/buy/', views.buy, name='product-buy'),
    path('cart/', views.cart_page, name='cart'),
    path('cart/add/<slug:slug>/', views.cart_add, name='cart-add'),
    path('cart/update/<int:pk>/', views.cart_update, name='cart-update'),
]
urlpatterns += catch_all('products', views.ProductsView, 'products')
