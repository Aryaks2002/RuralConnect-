from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, authenticate
from django.utils import timezone
from django.db import models
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend
from django.http import JsonResponse
from django.urls import reverse
from .forms import UserSignupForm
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Project, Event, Complaint, Volunteer, Feedback, Donation, Review
from .forms import (
    ComplaintForm, 
    VolunteerForm, 
    FeedbackForm, 
    ComplaintFeedbackForm,
    VolunteerDonationForm,
    ReviewForm
)

def login_view(request):
    """
    Custom login view for regular users/citizens only
    """
    if request.user.is_authenticated:
        # If admin user accidentally reaches here, redirect to admin panel
        if request.user.is_staff or request.user.is_superuser:
            return redirect('core:admin_dashboard')
        return redirect('core:home')

    next_url = request.GET.get('next')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        user = authenticate(request, email=email, password=password)
        
        if user is not None:
            # Don't allow staff/admin login through user login page
            if user.is_staff or user.is_superuser:
                messages.error(request, 'Please use the admin login page.')
                return redirect('admin_login')
                
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.email}!')
            
            # Handle next parameter if it exists and is safe
            if next_url and next_url.startswith('/'):
                # Never allow access to admin urls
                if next_url.startswith('/admin') or next_url.startswith('/admin-panel/'):
                    messages.warning(request, 'You do not have access to that page.')
                    return redirect('core:home')
                return redirect(next_url)
            
            return redirect('core:home')
        else:
            messages.error(request, 'Invalid email or password.')
            
    return render(request, 'core/login.html', {'next': next_url})

@login_required(login_url='core:signup')
def home(request):
    """
    Protected home page view.
    Shows the homepage with links to various features.
    Requires authentication.
    """
    return render(request, "core/home.html")

def signup(request):
    """
    Handle user registration using UserSignupForm.
    """
    if request.user.is_authenticated:
        return redirect('core:home')
        
    if request.method == 'POST':
        form = UserSignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Get the default backend
            backend = ModelBackend()
            # Log user in with explicit backend
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, f'Welcome to Rural Connect, {user.get_full_name()}!')
            return redirect('core:home')
    else:
        form = UserSignupForm()
        
    return render(request, 'core/signup.html', {'form': form})

def complaint_status(request):
    """Public view to display complaints and their status."""
    # Get filter parameter
    status_filter = request.GET.get('status')
    
    # Base queryset with latest complaints first
    if request.user.is_authenticated:
        # Show user's own complaints if logged in
        complaints = Complaint.objects.filter(
            name=request.user.get_full_name()
        ).order_by('-created_at')
    else:
        # Show all public complaints for anonymous users
        complaints = Complaint.objects.filter(
            status__in=['In Review', 'Resolved']  # Only show appropriate statuses
        ).order_by('-created_at')
    
    # Apply status filter if selected
    if status_filter:
        complaints = complaints.filter(status=status_filter)
    
    # Calculate statistics for each status
    stats = {
        'pending': Complaint.objects.filter(status='Pending').count(),
        'in_review': Complaint.objects.filter(status='In Review').count(),
        'resolved': Complaint.objects.filter(status='Resolved').count(),
        'total': Complaint.objects.count()
    }
    
    context = {
        'complaints': complaints,
        'selected_status': status_filter,
        'stats': stats,
    }
    return render(request, "core/complaint_status.html", context)

def complaints(request):
    """Public view for submitting complaints."""
    tracking_id = None
    if request.method == 'POST':
        form = ComplaintForm(request.POST, request.FILES)
        if form.is_valid():
            complaint = form.save()
            tracking_id = complaint.id
            messages.success(request, 'Your complaint has been submitted successfully!')
            form = ComplaintForm()
    else:
        form = ComplaintForm()
        if request.user.is_authenticated:
            form.initial = {'name': request.user.get_full_name()}
    
    return render(request, "core/complaints.html", {
        'form': form, 
        'tracking_id': tracking_id,
        'recent_complaints': Complaint.objects.order_by('-created_at')[:5]
    })

def project_status(request):
    """Public view for project status."""
    # Get filter parameters
    category = request.GET.get('category')
    status_filter = request.GET.get('status')
    priority = request.GET.get('priority')
    
    # Base queryset - only show active projects (exclude not started and on hold)
    projects = Project.objects.exclude(
        status__in=['Not Started', 'On Hold']
    ).order_by('-priority', 'status', 'end_date')
    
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
        'total_projects': projects.count(),
        'in_progress': projects.filter(status='In Progress').count(),
        'completed': projects.filter(status='Completed').count(),
        'ongoing': projects.exclude(status='Completed').count(),
        'delayed': projects.filter(end_date__lt=today).exclude(status='Completed').count()
    }
    
    # Calculate percentage complete for all projects
    if stats['total_projects'] > 0:
        stats['overall_progress'] = round(
            projects.aggregate(avg=models.Avg('progress_percentage'))['avg'] or 0
        )
    
    context = {
        'projects': projects,
        'stats': stats,
        'categories': Project.CATEGORY_CHOICES,
        'statuses': [s for s in Project.STATUS_CHOICES if s[0] not in ['Not Started', 'On Hold']],
        'priorities': [(1, 'Low'), (2, 'Medium'), (3, 'High')],
        'selected_category': category,
        'selected_status': status_filter,
        'selected_priority': int(priority) if priority else None,
    }
    
    return render(request, "core/project_status.html", context)

def alerts(request):
    """Public view for alerts and events."""
    events = Event.objects.filter(
        is_active=True,
        is_public=True,
        date__gte=timezone.now().date()
    ).order_by('-is_urgent', 'date', 'time')
    
    return render(request, "core/alerts.html", {
        'events': events,
        'today': timezone.now().date()
    })

def submit_review(request):
    """Handle submission of website reviews."""
    if not request.method == 'POST':
        return redirect('core:reviews')
        
    form = ReviewForm(request.POST)
    if form.is_valid():
        review = form.save()
        messages.success(request, 'Thank you! Your review has been posted.')
    else:
        messages.error(request, 'There was an error submitting your review. Please try again.')
    
    return redirect('core:reviews')

def reviews(request):
    """Public view for viewing website reviews."""
    # Get all reviews ordered by newest first
    reviews = Review.objects.all().order_by('-created_at')
    
    # Calculate statistics
    stats = {
        'total_reviews': reviews.count(),
        'avg_rating': reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0,
        'five_star': reviews.filter(rating=5).count(),
        'four_star': reviews.filter(rating=4).count(),
        'three_star': reviews.filter(rating=3).count(),
        'two_star': reviews.filter(rating=2).count(),
        'one_star': reviews.filter(rating=1).count(),
    }
    
    # Initialize form
    form = ReviewForm()
    if request.user.is_authenticated:
        form.initial = {'name': request.user.get_full_name()}
    
    return render(request, "core/reviews.html", {
        'reviews': reviews,
        'stats': stats,
        'form': form
    })

def feedback(request):
    """Public view for submitting and viewing general feedback."""
    # Initialize form with user's name if authenticated
    initial = {}
    if request.user.is_authenticated:
        initial['name'] = request.user.get_full_name()
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            
            # If user is authenticated, save the user reference
            if request.user.is_authenticated:
                feedback.user = request.user
                # Use user's name if not provided in form
                if not form.cleaned_data.get('name'):
                    feedback.name = request.user.get_full_name()
            
            feedback.save()
            messages.success(request, 'Thank you! Your feedback has been submitted.')
            return redirect('core:feedback')
    else:
        form = FeedbackForm(initial=initial)
    
    return render(request, "core/feedback.html", {
        'form': form
    })

def volunteers(request):
    """Public view for volunteer registration and statistics."""
    if request.method == "POST":
        form = VolunteerForm(request.POST)
        if form.is_valid():
            volunteer = form.save()
            
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                response_data = {
                    'success': True,
                    'message': 'Thank you for registering as a volunteer!',
                }
                if request.user.is_authenticated:
                    response_data['redirect_url'] = reverse('volunteer_donate')
                return JsonResponse(response_data)
            
            messages.success(request, 'Thank you for registering as a volunteer!')
            if request.user.is_authenticated:
                return redirect('core:volunteer_donate')
            return redirect('core:volunteers')
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({
                    'success': False,
                    'message': 'Please correct the errors below.',
                    'errors': {field: [str(e) for e in errors] for field, errors in form.errors.items()}
                }, status=400)
    else:
        form = VolunteerForm()
        if request.user.is_authenticated:
            form.initial = {'name': request.user.get_full_name()}

    # Get volunteer statistics
    active_volunteers = Volunteer.objects.filter(is_active=True).count()
    total_hours = Volunteer.objects.aggregate(total=models.Sum('hours_contributed'))['total'] or 0
    total_volunteers = Volunteer.objects.count()
    
    # Get skills distribution
    skills_distribution = {}
    for skill, label in Volunteer.SKILL_CHOICES:
        count = Volunteer.objects.filter(skills=skill).count()
        if count > 0:  # Only include skills that have volunteers
            skills_distribution[label] = count
            
    # Get recent volunteers
    recent_volunteers = Volunteer.objects.order_by('-registered_at')[:5]
    
    context = {
        'form': form,
        'active_volunteers': active_volunteers,
        'total_hours': total_hours,
        'total_volunteers': total_volunteers,
        'skills_distribution': skills_distribution,
        'recent_volunteers': recent_volunteers,
    }
    return render(request, "core/volunteers.html", context)

def submit_complaint_feedback(request, complaint_id):
    """Handle complaint feedback submission."""
    complaint = get_object_or_404(Complaint, id=complaint_id)
    
    if request.method == 'POST':
        # Create a form dict with the POST data
        form_data = {
            'name': request.POST.get('name', ''),
            'description': request.POST.get('description', '')
        }
        form = ComplaintFeedbackForm(form_data)
        
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.complaint = complaint
            # Set name from user if authenticated and no name provided
            if request.user.is_authenticated and not form_data['name']:
                feedback.name = request.user.get_full_name()
            feedback.save()
            messages.success(request, 'Thank you for your feedback!')
        else:
            messages.error(request, 'There was an error submitting your feedback. Please try again.')
    
    return redirect('core:complaint_status')

@login_required(login_url='core:login')
def volunteer_donate(request):
    """Authenticated view for volunteer donations."""
    if request.method == "POST":
        form = VolunteerDonationForm(request.POST)
        if form.is_valid():
            volunteer = form.cleaned_data['volunteer']
            donation_amount = form.cleaned_data['donation_amount']
            volunteer.donation_amount += donation_amount
            volunteer.save()
            
            # Create a record in the Donation model
            Donation.objects.create(
                name=volunteer.name,
                email=volunteer.contact,
                amount=donation_amount
            )
            
            messages.success(request, 'Thank you for your donation!')
            return redirect('core:public_donations')
    else:
        form = VolunteerDonationForm()

    context = {
        "form": form,
    }
    return render(request, "core/volunteer_donate.html", context)
