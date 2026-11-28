from django.urls import path

from . import views

urlpatterns = [
    path('complaint/', views.ComplaintView.as_view(), name='complaint'),
]
