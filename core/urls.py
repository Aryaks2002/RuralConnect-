from django.urls import path
from django.contrib.auth.decorators import login_required
from django.contrib.auth import views as auth_views
from . import views_public, views_user, admin_views, views_admin
from .decorators import admin_required, citizen_required

app_name = 'core'  # Define the app namespace

# Public URLs (no login required)
urlpatterns = [
    path('', views_public.home, name='home'),
    path('signup/', views_public.signup, name='signup'),
    path('login/', views_public.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='core:home'), name='logout'),
    
    # Password Reset URLs
    path('password_reset/', 
         auth_views.PasswordResetView.as_view(
             template_name='core/password/password_reset.html',
             email_template_name='core/password/password_reset_email.html',
             success_url='/password_reset/done/'
         ),
         name='password_reset'),
    path('password_reset/done/', 
         auth_views.PasswordResetDoneView.as_view(
             template_name='core/password/password_reset_done.html'
         ),
         name='password_reset_done'),
    path('reset/<uidb64>/<token>/',
         auth_views.PasswordResetConfirmView.as_view(
             template_name='core/password/password_reset_confirm.html',
             success_url='/reset/done/'
         ),
         name='password_reset_confirm'),
    path('reset/done/',
         auth_views.PasswordResetCompleteView.as_view(
             template_name='core/password/password_reset_complete.html'
         ),
         name='password_reset_complete'),
]

# Admin URLs
urlpatterns += [
    # Admin authentication
    path('admin-login/', views_admin.admin_login, name='admin_login'),
    path('admin-logout/', views_admin.AdminLogoutView.as_view(), name='admin_logout'),
    
    # Admin panel URLs
    path('admin-panel/', admin_required(admin_views.admin_dashboard), name='admin_dashboard'),
    path('admin-panel/users/', admin_required(admin_views.admin_users), name='admin_users'),
    path('admin-panel/users/<int:user_id>/delete/', admin_required(admin_views.delete_user), name='delete_user'),
    path('admin-panel/complaints/', admin_required(admin_views.admin_complaints), name='admin_complaints'),
    path('admin-panel/projects/', admin_required(admin_views.admin_projects), name='admin_projects'),
    path('admin-panel/events/', admin_required(admin_views.admin_events), name='admin_events'),
    path('admin-panel/volunteers/', admin_required(admin_views.admin_volunteers), name='admin_volunteers'),
    path('admin-panel/reviews/', admin_required(admin_views.admin_reviews), name='admin_reviews'),
    path('admin-panel/volunteers/<int:volunteer_id>/delete/', admin_required(admin_views.delete_volunteer), name='delete_volunteer'),
    path('admin-panel/volunteers/<int:volunteer_id>/update-hours/', admin_required(admin_views.update_volunteer_hours), name='update_volunteer_hours'),
]

# Protected URLs (citizen login required)
urlpatterns += [
    path('alerts/', citizen_required(views_public.alerts), name='alerts'),
    path('reviews/submit/', citizen_required(views_public.submit_review), name='submit_review'),
    path('complaints/<int:complaint_id>/feedback/', citizen_required(views_public.submit_complaint_feedback), name='submit_complaint_feedback'),
    path('volunteers/', citizen_required(views_public.volunteers), name='volunteers'),
    path('volunteers/donate/', citizen_required(views_public.volunteer_donate), name='volunteer_donate'),
    path('complaints/', citizen_required(views_public.complaints), name='complaints'),
    path('complaints/status/', citizen_required(views_public.complaint_status), name='complaint_status'),
    path('projects/status/', citizen_required(views_public.project_status), name='project_status'),
    path('dashboard/', citizen_required(views_user.user_dashboard), name='user_dashboard'),
]

# Public URLs
urlpatterns += [
    path('reviews/', views_public.reviews, name='reviews'),  # Public reviews page
    path('feedback/', citizen_required(views_public.feedback), name='feedback')  # Public feedback page
]

# Admin feedback URLs
urlpatterns += [
    path('admin-panel/feedback/', admin_required(admin_views.admin_feedback), name='admin_feedback'),
    path('admin-panel/feedbacks/<int:feedback_id>/delete/', admin_required(admin_views.delete_feedback), name='delete_feedback'),
]


