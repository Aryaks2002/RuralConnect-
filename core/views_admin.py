from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import models
from django.contrib.auth import login, authenticate
from django.contrib.auth.views import LogoutView
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.utils import timezone
from .decorators import admin_required
from .models import Feedback, Volunteer

@admin_required
def delete_volunteer(request, volunteer_id):
    """
    Delete a volunteer from the system
    """
    volunteer = get_object_or_404(Volunteer, id=volunteer_id)
    name = volunteer.name
    volunteer.delete()
    messages.success(request, f'Volunteer {name} has been deleted successfully.')
    return redirect('core:admin_volunteers')

def admin_login(request):
    """
    Custom login view for admin users (staff and superusers)
    """
    # Redirect already authenticated admin users to the dashboard
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('core:admin_dashboard')
        # If they're a regular user, send them back with a message
        messages.error(request, 'You do not have administrative privileges.')
        return redirect('core:home')

    # Get the next URL from either POST or GET
    next_url = request.POST.get('next') or request.GET.get('next')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        if username and password:
            user = authenticate(request, username=username, password=password)
            
            # If user exists and has admin privileges
            if user is not None and (user.is_staff or user.is_superuser):
                login(request, user)
                
                # Set session expiry to 24 hours
                request.session.set_expiry(86400)
                
                messages.success(request, f'Welcome back, {user.get_full_name() or username}!')
                
                # Redirect to next_url if it's safe, otherwise to dashboard
                if next_url and next_url.startswith('/admin-panel/'):
                    return redirect(next_url)
                return redirect('core:admin_dashboard')
            else:
                if user is not None:
                    messages.error(request, 'Access denied. You do not have administrative privileges.')
                else:
                    messages.error(request, 'Invalid username or password.')
            
    return render(request, 'core/admin/login.html', {'next': next_url})

class AdminLogoutView(LogoutView):
    """Custom logout view for admin users"""
    next_page = 'core:admin_login'

@admin_required
def admin_users(request):
    """
    View for managing users in the admin panel
    """
    # Get all non-staff users
    users = User.objects.filter(is_staff=False).order_by('-date_joined')
    
    # Get currently active users
    active_sessions = Session.objects.filter(expire_date__gte=timezone.now())
    user_ids = []
    for session in active_sessions:
        data = session.get_decoded()
        user_ids.append(data.get('_auth_user_id', None))
    currently_active = User.objects.filter(id__in=user_ids)

    # Calculate statistics
    stats = {
        'total_users': users.count(),
        'active_now': currently_active.count(),
        'today_joined': users.filter(date_joined__date=timezone.now().date()).count(),
        'this_month_joined': users.filter(date_joined__month=timezone.now().month).count(),
    }

    return render(request, 'core/admin/users.html', {
        'users': users,
        'stats': stats,
        'active_users': currently_active,
    })

@admin_required
def delete_user(request, user_id):
    """
    Delete a user from the system
    """
    user = get_object_or_404(User, id=user_id)
    
    # Prevent deletion of staff/admin users
    if user.is_staff or user.is_superuser:
        messages.error(request, 'Cannot delete admin users.')
        return redirect('core:admin_users')
    
    # Delete the user
    user.delete()
    messages.success(request, f'User {user.username} has been deleted successfully.')
    return redirect('core:admin_users')

@admin_required
def admin_feedback(request):
    """
    Admin view for feedback management
    """
    # Get all feedback (both general and complaint feedback)
    feedbacks = Feedback.objects.filter(is_feedback=True).order_by('-created_at')
    
    # Calculate feedback statistics
    today = timezone.now().date()
    this_month = today.replace(day=1)
    
    stats = {
        'total_feedbacks': feedbacks.count(),
        'feedback_today': feedbacks.filter(created_at__date=today).count(),
        'feedback_this_month': feedbacks.filter(created_at__date__gte=this_month).count()
    }
    
    context = {
        'feedbacks': feedbacks,
        'stats': stats
    }
    
    return render(request, 'core/admin/feedback.html', context)

@admin_required
def admin_volunteers(request):
    """
    Admin view for volunteer management
    """
    # Get all volunteers ordered by registration date
    volunteers = Volunteer.objects.all().order_by('-created_at')
    
    # Calculate statistics
    active_volunteers = volunteers.filter(is_active=True)
    
    stats = {
        'total_volunteers': volunteers.count(),
        'active_volunteers': active_volunteers.count(),
    }

    # Calculate activity/skills distribution
    all_skills = dict(Volunteer.SKILLS_CHOICES)
    activity_stats = {}
    if volunteers.exists():
        for skill_code, skill_name in all_skills.items():
            count = volunteers.filter(skills=skill_code).count()
            percentage = (count / volunteers.count()) * 100
            activity_stats[skill_name] = round(percentage)

    # Calculate monthly registrations
    monthly_registrations = volunteers.annotate(
        month=models.functions.ExtractMonth('created_at'),
        year=models.functions.ExtractYear('created_at')
    ).values('month', 'year').annotate(
        count=models.Count('id')
    ).order_by('-year', '-month')[:6]

    context = {
        'volunteers': volunteers,
        'stats': stats,
        'activity_stats': activity_stats,
        'monthly_registrations': monthly_registrations
    }
    
    return render(request, 'core/admin_volunteers.html', context)

@admin_required
def update_volunteer_hours(request, volunteer_id):
    """
    Update the hours contributed by a volunteer
    """
    if request.method == 'POST':
        volunteer = get_object_or_404(Volunteer, id=volunteer_id)
        try:
            hours = int(request.POST.get('hours', 0))
            if hours > 0:
                volunteer.update_hours(hours)
                messages.success(request, f'Successfully added {hours} hours to {volunteer.name}\'s contributions.')
            else:
                messages.error(request, 'Please enter a positive number of hours.')
        except ValueError:
            messages.error(request, 'Please enter a valid number of hours.')
    return redirect('core:admin_volunteers')
