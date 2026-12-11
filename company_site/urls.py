from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path
from django.views.static import serve

urlpatterns = [
    # The standard Django admin (staff only).
    path('admin/', admin.site.urls),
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

# Uploaded photos. Served by Django also on Render: fine for a small site.
urlpatterns += [re_path(r'^media/(?P<path>.*)$', serve, {'document_root': settings.MEDIA_ROOT})]

# Any unknown address (outside the known sections) shows a custom 404 page.
handler404 = 'sections.views.page_not_found'
