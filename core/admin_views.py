from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.db import models
from decimal import Decimal
from django.contrib.sessions.models import Session
from django.utils import timezone
from .models import Project, Event, Complaint, Volunteer, Feedback, ComplaintFeedback, CustomUser, Review
from .forms.project_forms import ProjectForm
from .forms.event_forms import EventForm
from django.contrib.auth.decorators import login_required
from .decorators import admin_required

@admin_required
def delete_user(request, user_id):
    """
    Delete a user from the system
    """
    user = get_object_or_404(CustomUser, id=user_id)
    
    # Prevent deletion of staff/admin users
    if user.is_staff or user.is_superuser:
        messages.error(request, 'Cannot delete admin users.')
        return redirect('admin_users')
    
    # Delete the user
    user.delete()
    messages.success(request, f'User {user.username} has been deleted successfully.')
    return redirect('admin_users')

@admin_required
def admin_users(request):
    """
    View for managing users in the admin panel
    """
    # Get all non-staff users
    users = CustomUser.objects.filter(is_staff=False).order_by('-date_joined')
    
    # Get currently active users
    active_sessions = Session.objects.filter(expire_date__gte=timezone.now())
    user_ids = []
    for session in active_sessions:
        data = session.get_decoded()
        user_ids.append(data.get('_auth_user_id', None))
    currently_active = CustomUser.objects.filter(id__in=user_ids)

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
def admin_dashboard(request):
    project_form = ProjectForm()
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        
        # Handle complaint updates
        if form_type == 'complaint':
            complaint_id = request.POST.get('complaint_id')
            new_status = request.POST.get('status')
            if complaint_id and new_status:
                complaint = get_object_or_404(Complaint, id=complaint_id)
                complaint.status = new_status
                complaint.save()
                messages.success(request, 'Complaint status updated successfully!')
                
        # Handle project updates
        elif form_type == 'project':
            project_id = request.POST.get('project_id')
            action = request.POST.get('action')
            
            if project_id and action:
                project = get_object_or_404(Project, id=project_id)
                
                if action == 'update_status':
                    project.status = request.POST.get('status')
                    project.progress_percentage = int(request.POST.get('progress', 0))
                    project.spent_amount = Decimal(request.POST.get('spent_amount', 0))
                    project.save()
                    messages.success(request, 'Project updated successfully!')
                
                elif action == 'update_dates':
                    try:
                        project.start_date = request.POST.get('start_date')
                        project.end_date = request.POST.get('end_date')
                        project.save()
                        messages.success(request, 'Project dates updated successfully!')
                    except Exception as e:
                        messages.error(request, f'Error updating dates: {str(e)}')
        
        # Handle event creation
        elif form_type == 'event':
            try:
                Event.objects.create(
                    title=request.POST.get('title'),
                    event_type=request.POST.get('event_type'),
                    description=request.POST.get('description', ''),
                    date=request.POST.get('date'),
                    time=request.POST.get('time'),
                    location=request.POST.get('location'),
                    is_urgent=request.POST.get('is_urgent') == 'on',
                    is_active=True
                )
                messages.success(request, 'Event created successfully!')
            except Exception as e:
                messages.error(request, f'Error creating event: {str(e)}')
        
        # Handle event updates
        elif form_type == 'event_update':
            event_id = request.POST.get('event_id')
            action = request.POST.get('action')
            if event_id and action:
                event = get_object_or_404(Event, id=event_id)
                if action == 'toggle_status':
                    event.is_active = not event.is_active
                    event.save()
                    messages.success(request, f'Event {"activated" if event.is_active else "deactivated"} successfully!')
                elif action == 'toggle_urgent':
                    event.is_urgent = not event.is_urgent
                    event.save()
                    messages.success(request, f'Event marked as {"urgent" if event.is_urgent else "regular"}!')
        
        # Handle event deletion
        elif form_type == 'event_delete':
            event_id = request.POST.get('event_id')
            if event_id:
                event = get_object_or_404(Event, id=event_id)
                event.delete()
                messages.success(request, 'Event deleted successfully!')
                
        # Handle new project creation
        elif form_type == 'project_create':
            project_form = ProjectForm(request.POST)
            if project_form.is_valid():
                project_form.save()
                messages.success(request, 'Project created successfully!')
            else:
                messages.error(request, 'Error creating project. Please check the form.')
        
        return redirect('admin_dashboard')

    today = timezone.now().date()
    
    # Compute stats
    stats = {
        # Complaints Stats
        'total_complaints': Complaint.objects.count(),
        'pending_complaints': Complaint.objects.filter(status="Pending").count(),
        'resolved_complaints': Complaint.objects.filter(status="Resolved").count(),
        
        # Events Stats
        'total_events': Event.objects.filter(is_active=True).count(),
        'total_upcoming': Event.objects.filter(is_active=True, date__gte=today).count(),
        'urgent_events': Event.objects.filter(is_active=True, is_urgent=True, date__gte=today).count(),
        
        # Projects Stats
        'total_projects': Project.objects.count(),
        'ongoing_projects': Project.objects.filter(status='In Progress').count(),
        'completed_projects': Project.objects.filter(status='Completed').count(),
        'delayed_projects': Project.objects.filter(end_date__lt=today).exclude(status='Completed').count(),
        'total_budget': Project.objects.aggregate(total=models.Sum('budget'))['total'] or 0,
        'total_spent': Project.objects.aggregate(spent=models.Sum('spent_amount'))['spent'] or 0,
        'budget_percentage': (Project.objects.aggregate(spent=models.Sum('spent_amount'))['spent'] or 0) / (Project.objects.aggregate(total=models.Sum('budget'))['total'] or 1) * 100,
        
        # Volunteer Stats
        'total_volunteers': Volunteer.objects.count(),
        'active_volunteers': Volunteer.objects.filter(is_active=True).count(),
        'total_volunteer_hours': Volunteer.objects.aggregate(total=models.Sum('hours_contributed'))['total'] or 0,
        
        # Feedback Stats
        'total_feedbacks': Feedback.objects.count(),
        'avg_rating': Feedback.objects.aggregate(avg_rating=models.Avg('rating'))['avg_rating'] or 0,
        'five_star': Feedback.objects.filter(rating=5).count(),
        'four_star': Feedback.objects.filter(rating=4).count(),
        'three_star': Feedback.objects.filter(rating=3).count()
    }
    
    # Latest items
    recent_complaints = Complaint.objects.all().order_by('-created_at')[:5]
    
    # Get all events, ordered by date and urgent status
    all_events = Event.objects.all().order_by('-is_urgent', 'date', 'time')
    
    # Get recent and ongoing projects
    recent_projects = Project.objects.all().order_by('-priority', 'status', '-end_date')[:5]
    recent_volunteers = Volunteer.objects.all().order_by('-registered_at')[:5]
    recent_feedbacks = Feedback.objects.order_by('-created_at')[:5]

    # Get status filter from query params
    status_filter = request.GET.get('status', None)
    if status_filter:
        recent_complaints = recent_complaints.filter(status=status_filter)

    return render(request, "core/admin/dashboard.html", {
        'stats': stats,
        'recent_complaints': recent_complaints,
        'all_events': all_events,
        'recent_volunteers': recent_volunteers,
        'recent_feedbacks': recent_feedbacks,
        'status_filter': status_filter,
        'project_form': project_form,
        'recent_projects': recent_projects,
    })

@admin_required
def admin_complaints(request):
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        if form_type == 'delete':
            complaint_id = request.POST.get('complaint_id')
            complaint = get_object_or_404(Complaint, id=complaint_id)
            complaint.delete()
            messages.success(request, 'Complaint deleted successfully.')
            return redirect('core:admin_complaints')
        elif form_type == 'delete_feedback':
            feedback_id = request.POST.get('feedback_id')
            feedback = get_object_or_404(ComplaintFeedback, id=feedback_id)
            feedback.delete()
            messages.success(request, 'Feedback deleted successfully.')
            return redirect('admin_complaints')
        elif request.POST.get('status'):  # Existing status update logic
            complaint_id = request.POST.get('complaint_id')
            complaint = get_object_or_404(Complaint, id=complaint_id)
            complaint.status = request.POST.get('status')
            complaint.save()
            messages.success(request, 'Complaint status updated successfully!')

    complaints = Complaint.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    stats = {
        'pending': Complaint.objects.filter(status="Pending").count(),
        'in_review': Complaint.objects.filter(status="In Review").count(),
        'resolved': Complaint.objects.filter(status="Resolved").count(),
        'rejected': Complaint.objects.filter(status="Rejected").count(),
    }
    
    return render(request, "core/admin/complaints/index.html", {
        "complaints": complaints,
        "stats": stats,
        "selected_status": status_filter
    })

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

@admin_required
def admin_volunteers(request):

    volunteers = Volunteer.objects.all().order_by('-registered_at')
    
    # Calculate statistics
    stats = {
        'total_volunteers': volunteers.count(),
        'active_volunteers': volunteers.filter(is_active=True).count(),
        'total_hours': volunteers.aggregate(total=models.Sum('hours_contributed'))['total'] or 0
    }

    # Skills distribution
    activity_stats = {}
    total_volunteers = volunteers.count()
    for skill, display_name in Volunteer.SKILL_CHOICES:
        count = volunteers.filter(skills=skill).count()
        if count > 0:
            activity_stats[display_name] = (count / total_volunteers * 100) if total_volunteers > 0 else 0

    # Monthly registration stats
    monthly_registrations = volunteers.annotate(
        month=models.functions.ExtractMonth('registered_at'),
        year=models.functions.ExtractYear('registered_at')
    ).values('month', 'year').annotate(
        count=models.Count('id')
    ).order_by('-year', '-month')[:6]  # Last 6 months
    
    return render(request, "core/admin_volunteers.html", {
        "volunteers": volunteers,
        "stats": stats,
        "activity_stats": activity_stats,
        "monthly_registrations": monthly_registrations
    })

@admin_required
def admin_projects(request):
    form = ProjectForm()
        
    if request.method == "POST":
        form_type = request.POST.get('form_type')
        
        if form_type == 'create':
            form = ProjectForm(request.POST)
            if form.is_valid():
                project = form.save()
                messages.success(request, 'Project created successfully!')
                return redirect('core:admin_projects')
            else:
                messages.error(request, 'Error creating project. Please check the form.')
        
        elif form_type == 'update':
            project_id = request.POST.get('project_id')
            project = get_object_or_404(Project, id=project_id)
            form = ProjectForm(request.POST, instance=project)
            if form.is_valid():
                project = form.save()
                messages.success(request, 'Project updated successfully!')
                return redirect('core:admin_projects')
            else:
                messages.error(request, 'Error updating project. Please check the form.')
                
    # Get filter parameters
    category = request.GET.get('category')
    status_filter = request.GET.get('status')
    priority = request.GET.get('priority')
    
    # Base queryset with select_related for efficiency
    projects = Project.objects.all().order_by('-priority', 'status', 'end_date')
    
    # Apply filters
    if category:
        projects = projects.filter(category=category)
    if status_filter:
        projects = projects.filter(status=status_filter)
    if priority:
        projects = projects.filter(priority=priority)
    
    # Calculate statistics
    today = timezone.now().date()
    stats = {
        'total_projects': Project.objects.count(),
        'not_started': Project.objects.filter(status='Not Started').count(),
        'in_progress': Project.objects.filter(status='In Progress').count(),
        'completed': Project.objects.filter(status='Completed').count(),
        'delayed': Project.objects.filter(status='Delayed').count(),
        'on_hold': Project.objects.filter(status='On Hold').count(),
        'total_budget': Project.objects.aggregate(total=models.Sum('budget'))['total'] or 0,
        'total_spent': Project.objects.aggregate(spent=models.Sum('spent_amount'))['spent'] or 0,
        'delayed_projects': Project.objects.filter(end_date__lt=today).exclude(status='Completed').count(),
    }
    
    # Calculate budget utilization percentage
    if stats['total_budget'] > 0:
        stats['budget_utilization'] = (stats['total_spent'] / stats['total_budget']) * 100
    else:
        stats['budget_utilization'] = 0
        
    context = {
        'projects': projects,
        'stats': stats,
        'categories': Project.CATEGORY_CHOICES,
        'statuses': Project.STATUS_CHOICES,
        'priorities': [(1, 'Low'), (2, 'Medium'), (3, 'High')],
        'selected_category': category,
        'selected_status': status_filter,
        'selected_priority': int(priority) if priority else None,
        'form': form
    }
    
    return render(request, "core/admin/projects/index.html", context)

@admin_required
def delete_volunteer(request, volunteer_id):
    volunteer = get_object_or_404(Volunteer, id=volunteer_id)
    volunteer.delete()
    messages.success(request, f'Volunteer {volunteer.name} has been deleted successfully.')
    return redirect('core:admin_volunteers')

@admin_required
def delete_feedback(request, feedback_id):
    """Delete a feedback entry"""
    feedback = get_object_or_404(Feedback, id=feedback_id)
    feedback.delete()
    messages.success(request, 'Feedback deleted successfully!')
    return redirect('core:admin_feedback')

@admin_required
def admin_feedback(request):
    """View for managing feedback in admin panel."""
    if request.method == 'POST':
        feedback_id = request.POST.get('feedback_id')
        if feedback_id:
            feedback = get_object_or_404(Feedback, id=feedback_id)
            feedback.delete()
            messages.success(request, 'Feedback deleted successfully!')
            return redirect('core:admin_feedback')

    # Get all feedback, ordered by newest first
    feedbacks = Feedback.objects.all().order_by('-created_at')
    
    # Calculate statistics
    stats = {
        'total_feedbacks': feedbacks.count(),
        'feedback_today': feedbacks.filter(created_at__date=timezone.now().date()).count(),
        'feedback_this_month': feedbacks.filter(created_at__month=timezone.now().month).count(),
        'avg_rating': feedbacks.aggregate(avg=models.Avg('rating'))['avg'] or 0
    }

    return render(request, 'core/admin/feedback.html', {
        'feedbacks': feedbacks,
        'stats': stats,
    })

@admin_required
def admin_reviews(request):
    """View for managing website reviews in admin panel."""
    if request.method == 'POST':
        review_id = request.POST.get('review_id')
        if review_id:
            review = get_object_or_404(Review, id=review_id)
            review.delete()
            messages.success(request, 'Review deleted successfully!')
            return redirect('core:admin_reviews')

    # Get all reviews, ordered by newest first
    reviews = Review.objects.all().order_by('-created_at')
    
    # Calculate statistics
    total_reviews = reviews.count()
    stats = {
        'total_reviews': total_reviews,
        'avg_rating': reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0,
        'five_star': reviews.filter(rating=5).count(),
        'four_star': reviews.filter(rating=4).count(),
        'three_star': reviews.filter(rating=3).count(),
        'two_star': reviews.filter(rating=2).count(),
        'one_star': reviews.filter(rating=1).count(),
    }
    
    # Calculate percentages
    if total_reviews > 0:
        stats.update({
            'five_star_pct': (stats['five_star'] / total_reviews) * 100,
            'four_star_pct': (stats['four_star'] / total_reviews) * 100,
            'three_star_pct': (stats['three_star'] / total_reviews) * 100,
            'two_star_pct': (stats['two_star'] / total_reviews) * 100,
            'one_star_pct': (stats['one_star'] / total_reviews) * 100,
        })
    else:
        stats.update({
            'five_star_pct': 0,
            'four_star_pct': 0,
            'three_star_pct': 0,
            'two_star_pct': 0,
            'one_star_pct': 0,
        })

    return render(request, 'core/admin/reviews.html', {
        'reviews': reviews,
        'stats': stats,
    })


@admin_required
def edit_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    
    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('core:admin_projects')
        else:
            messages.error(request, 'Error updating project. Please check the form.')
    else:
        form = ProjectForm(instance=project)
    
    return render(request, "core/admin/projects/edit.html", {
        'form': form,
        'project': project
    })

@admin_required
def delete_project(request, project_id):
    project = get_object_or_404(Project, id=project_id)
    project.delete()
    messages.success(request, f'Project "{project.title}" has been deleted successfully.')
    return redirect('core:admin_projects')

@admin_required
def admin_events(request):
        
    if request.method == 'POST':
        form_type = request.POST.get('form_type')
        
        if form_type == 'create':
            form = EventForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Event created successfully!')
            else:
                messages.error(request, 'Error creating event. Please check the form.')
                
        elif form_type == 'update':
            event_id = request.POST.get('event_id')
            event = get_object_or_404(Event, id=event_id)
            action = request.POST.get('action')
            
            if action == 'toggle_status':
                event.is_active = not event.is_active
                event.save()
                messages.success(request, f'Event {"activated" if event.is_active else "deactivated"} successfully!')
                
            elif action == 'toggle_urgent':
                event.is_urgent = not event.is_urgent
                event.save()
                messages.success(request, f'Event marked as {"urgent" if event.is_urgent else "regular"}!')
                
            elif action == 'delete':
                event.delete()
                messages.success(request, 'Event deleted successfully!')
                
            else:
                form = EventForm(request.POST, instance=event)
                if form.is_valid():
                    form.save()
                    messages.success(request, 'Event updated successfully!')
                else:
                    messages.error(request, 'Error updating event. Please check the form.')
    
    # Get all events
    today = timezone.now().date()
    past_events = Event.objects.filter(date__lt=today).order_by('-date', '-time')
    upcoming_events = Event.objects.filter(date__gte=today).order_by('date', 'time')
    
    # Calculate statistics
    stats = {
        'total_events': Event.objects.count(),
        'upcoming_events': upcoming_events.count(),
        'past_events': past_events.count(),
        'urgent_events': Event.objects.filter(is_urgent=True).count(),
        'active_events': Event.objects.filter(is_active=True).count(),
    }
    
    context = {
        'upcoming_events': upcoming_events,
        'past_events': past_events,
        'stats': stats,
        'form': EventForm()
    }
    
    return render(request, "core/admin/events/index.html", context)