from django.contrib import admin
from django.urls import path, include

# DANH SÁCH ĐƯỜNG DẪN
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('apps.users.urls')),
]