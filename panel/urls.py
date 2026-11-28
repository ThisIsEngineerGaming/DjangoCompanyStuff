from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='panel'),
    path('login/', LoginView.as_view(template_name='panel/login.html', next_page='panel'),
         name='panel-login'),
    path('logout/', LogoutView.as_view(next_page='panel-login'), name='panel-logout'),
]
