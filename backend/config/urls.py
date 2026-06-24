from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("users.urls")),
    path("api/books/", include("books.urls")),
    path("api/reader/", include("readers.urls")),
    # Add this inside urlpatterns in backend/urls.py
    path('api/annotations/', include('annotations.urls')),
    
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
