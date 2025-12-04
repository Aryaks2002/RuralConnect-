"""
URL configuration for ruralconnect project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.urls import path, include
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from django.shortcuts import redirect
from core.decorators import admin_required
from core import admin_views, views_public, views_admin

urlpatterns = [
    # Redirect /admin to custom admin panel
    path('admin/', RedirectView.as_view(url='/admin-login/', permanent=True)),
    
    # Custom admin dashboard with separate auth
    path('admin-login/', views_admin.admin_login, name='admin_login'),
    path('admin-logout/', views_admin.AdminLogoutView.as_view(), name='admin_logout'),
    path('admin-panel/', include([
        path('', admin_required(admin_views.admin_dashboard), name='admin_dashboard'),
        path('users/', admin_required(admin_views.admin_users), name='admin_users'),
        path('complaints/', admin_required(admin_views.admin_complaints), name='admin_complaints'),
        path('projects/', admin_required(admin_views.admin_projects), name='admin_projects'),
        path('projects/<int:project_id>/edit/', admin_required(admin_views.edit_project), name='edit_project'),
        path('projects/<int:project_id>/delete/', admin_required(admin_views.delete_project), name='delete_project'),
        path('events/', admin_required(admin_views.admin_events), name='admin_events'),
        path('volunteers/', admin_required(admin_views.admin_volunteers), name='admin_volunteers'),
        path('volunteers/delete/<int:volunteer_id>/', admin_required(admin_views.delete_volunteer), name='delete_volunteer'),
        path('reviews/', admin_required(admin_views.admin_reviews), name='admin_reviews'),
    ])),
    
    # User Authentication URLs
    path('login/', views_public.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        next_page='core:login',
        template_name='core/logged_out.html'
    ), name='logout'),
    
    # Public and citizen URLs
    path('', include('core.urls', namespace='core')),  # Include core URLs last with namespace
]

# Media files during development
from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
