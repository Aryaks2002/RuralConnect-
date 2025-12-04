from django.shortcuts import render, redirect, get_object_or_404
from django.db import models
from django.utils import timezone
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from .decorators import admin_required
from decimal import Decimal
from .forms import (
    ComplaintForm, 
    VolunteerForm, 
    FeedbackForm, 
    ProjectForm,
    VolunteerDonationForm,
    ComplaintFeedbackForm
)
from .models import Project, Event, Complaint, Volunteer, Feedback, Donation, ComplaintFeedback

# ---------------- Home & Dashboards ----------------
def home(request):
    """
    Home page view for all users.
    Shows the public homepage regardless of authentication status.
    """
    return render(request, "core/home.html")

@staff_member_required
def admin_dashboard(request):
    """
    Dashboard view for administrators.
    Shows comprehensive statistics and management options.
    """
    today = timezone.now().date()
    context = {
        'total_complaints': Complaint.objects.count(),
        'pending_complaints': Complaint.objects.filter(status='Pending').count(),
        'active_projects': Project.objects.exclude(status='Completed').count(),
        'recent_feedback': Feedback.objects.order_by('-created_at')[:5],
        'urgent_events': Event.objects.filter(is_urgent=True, date__gte=today).order_by('date'),
        'all_events': Event.objects.filter(date__gte=today).order_by('date'),
    }
    return render(request, 'core/admin/dashboard.html', context)

# ---------------- Complaints ----------------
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
        'recent_complaints': Complaint.objects.order_by('-created_at')[:5]  # Show recent public complaints
    })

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

# ---------------- Volunteers ----------------

# ---------------- Reviews & Feedback ----------------
def reviews(request):
    """Public view for viewing website reviews."""
    # Get all general website reviews (not feedback or complaint feedback)
    reviews = Feedback.objects.filter(
        complaint__isnull=True,
        is_feedback=False
    ).order_by('-created_at')
    
    # Calculate review statistics
    stats = {
        'total_reviews': reviews.count(),
        'avg_rating': reviews.aggregate(avg=models.Avg('rating'))['avg'] or 0,
        'five_star': reviews.filter(rating=5).count(),
        'four_star': reviews.filter(rating=4).count(),
        'three_star': reviews.filter(rating=3).count(),
        'two_star': reviews.filter(rating=2).count(),
        'one_star': reviews.filter(rating=1).count(),
    }
    
    context = {
        'reviews': reviews,
        'stats': stats,
        'form': FeedbackForm()
    }
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.is_feedback = False
            if request.user.is_authenticated:
                review.name = request.user.get_full_name()
            review.save()
            messages.success(request, 'Thank you! Your review has been posted.')
            return redirect('reviews')
        context['form'] = form
        
    return render(request, "core/reviews.html", context)



def submit_feedback(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            if request.user.is_authenticated:
                feedback.user = request.user
            feedback.save()
            return redirect('feedback_success')  # or wherever you want to go
    else:
        form = FeedbackForm()
    return render(request, 'templates/core/feedback_form.html', {'form': form})


# ---------------- Project Status ----------------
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
    
    # Prepare context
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

# ---------------- Alerts / Events ----------------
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



# ---------------- Volunteers ----------------
def volunteers(request):
    """Public view for volunteer registration and statistics."""
    if request.method == "POST":
        form = VolunteerForm(request.POST)
        if form.is_valid():
            volunteer = form.save()
            messages.success(request, 'Thank you for registering as a volunteer!')
            if request.user.is_authenticated:
                return redirect('volunteer_donate')
            return redirect('volunteers')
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

@login_required
def volunteer_donate(request):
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
            return redirect('donations')
    else:
        form = VolunteerDonationForm()

    context = {
        "form": form,
    }
    return render(request, "core/volunteer_donate.html", context)

@staff_member_required
def donation_records(request):
    # Get all donations ordered by most recent
    donations = Donation.objects.all().order_by('-donated_at')
    
    # Calculate total donations amount
    total_amount = donations.aggregate(
        total=models.Sum('amount')
    )['total'] or 0
    
    # Get recent donors (last 5)
    recent_donors = donations.values('name', 'amount').order_by('-donated_at')[:5]
    
    # Monthly donation totals
    monthly_totals = donations.annotate(
        month=models.functions.ExtractMonth('donated_at'),
        year=models.functions.ExtractYear('donated_at')
    ).values('month', 'year').annotate(
        total=models.Sum('amount')
    ).order_by('-year', '-month')[:6]  # Last 6 months
    
    context = {
        'donations': donations,
        'total_amount': total_amount,
        'recent_donors': recent_donors,
        'monthly_totals': monthly_totals,
    }
    return render(request, 'core/donation_records.html', context)

def public_donations(request):
    """Public view for donations page."""
    if request.method == "POST":
        form = DonationForm(request.POST)
        if form.is_valid():
            donation = form.save()
            messages.success(request, 'Thank you for your generous donation!')
            return redirect('public_donations')
    else:
        form = DonationForm()
        if request.user.is_authenticated:
            form.initial = {'name': request.user.get_full_name()}

    # Get all donations ordered by most recent
    donation_records = Donation.objects.all().order_by('-donated_at')
    
    # Calculate total donations
    total_donations = Donation.objects.aggregate(
        total=models.Sum('amount')
    )['total'] or 0
    
    # Get monthly stats for the chart
    monthly_totals = Donation.objects.annotate(
        month=models.functions.ExtractMonth('donated_at'),
        year=models.functions.ExtractYear('donated_at')
    ).values('month', 'year').annotate(
        total=models.Sum('amount')
    ).order_by('-year', '-month')[:6]
    
    # Calculate percentages for the monthly totals
    if total_donations > 0:
        for stat in monthly_totals:
            stat['percentage'] = (stat['total'] / total_donations) * 100
    else:
        for stat in monthly_totals:
            stat['percentage'] = 0
    
    # Get recent donors (last 5)
    recent_donors = donation_records.values('name', 'amount', 'donated_at').order_by('-donated_at')[:5]
    
    context = {
        'form': form,
        'donation_records': donation_records.order_by('-donated_at')[:20],  # Show only recent 20 donations
        'total_donations': total_donations,
        'monthly_totals': monthly_totals,
        'recent_donors': recent_donors,
    }
    return render(request, 'core/donations.html', context)



