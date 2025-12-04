from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Complaint, Event, Project, Feedback, Volunteer
from django.utils import timezone
from django.db import models
from .decorators import citizen_required

@citizen_required
def user_dashboard(request):
    """
    Dashboard view for regular users (citizens).
    Shows their complaints, upcoming events, and latest updates.
    """
    # Get user-specific complaints (base queryset)
    user_complaints = Complaint.objects.filter(name=request.user.get_full_name())
    
    # Get upcoming public events (base queryset)
    today = timezone.now().date()
    user_events = Event.objects.filter(
        is_active=True,
        is_public=True,
        date__gte=today
    )
    
    # Get active projects (base queryset)
    active_projects = Project.objects.exclude(status='Completed')
    
    # Calculate statistics from full querysets
    stats = {
        'total_complaints': user_complaints.count(),
        'pending_complaints': user_complaints.filter(status='Pending').count(),
        'resolved_complaints': user_complaints.filter(status='Resolved').count(),
        'upcoming_events': user_events.count(),
    }
    
    # Get limited sets for display
    complaints = user_complaints.order_by('-created_at')[:5]
    events = user_events.order_by('-is_urgent', 'date', 'time')[:5]
    projects = active_projects.order_by('-priority')[:5]
    
    return render(request, 'core/user_dashboard.html', {
        'complaints': complaints,
        'events': events,
        'projects': projects,
        'stats': stats,
    })

