from django.urls import include, path

urlpatterns = [
    # REST API (Django REST Framework) and the "Log in" link of the browsable API.
    path('api/v1/', include('api.urls')),
    path('api-auth/', include('rest_framework.urls')),
    # The custom admin panel (staff only).
    path('panel/', include('panel.urls')),
    # Registration, login and logout.
    path('', include('accounts.urls')),
    # All routes live in the "sections" app.
    path('', include('sections.urls')),
    # The second app: the product catalog.
    path('', include('products.urls')),
    # The third app: the complaint form.
    path('', include('complaints.urls')),
]

# Any unknown address (outside the known sections) shows a custom 404 page.
handler404 = 'sections.views.page_not_found'
