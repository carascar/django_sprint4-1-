from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('auth/', include('django.contrib.auth.urls')),
    path('', include('blog.urls')),
    path('posts/', include('blog.urls')),
    path('category/', include('blog.urls')),
    path('pages/', include('pages.urls')),
    path('auth/', include('users.urls')),

]

handler404 = 'pages.views.custom_404'
handler500 = 'pages.views.custom_500'
handler403 = 'pages.views.custom_403_csrf'
