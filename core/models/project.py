from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone

class Project(models.Model):
    STATUS_CHOICES = [
        ('Not Started', 'Not Started'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('Delayed', 'Delayed'),
        ('On Hold', 'On Hold')
    ]
    CATEGORY_CHOICES = [
        ('Infrastructure', 'Infrastructure'),
        ('Water Supply', 'Water Supply'),
        ('Sanitation', 'Sanitation'),
        ('Education', 'Education'),
        ('Healthcare', 'Healthcare'),
        ('Agriculture', 'Agriculture'),
        ('Energy', 'Energy'),
        ('Other', 'Other')
    ]
    
    # Basic Information
    title = models.CharField(max_length=200)
    description = models.TextField(help_text="Detailed project description", blank=True, null=True)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, null=True, blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Not Started')
    priority = models.IntegerField(choices=[(1, 'Low'), (2, 'Medium'), (3, 'High')], default=2)
    
    # Dates
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    actual_end_date = models.DateField(null=True, blank=True)
    
    # Financial Information
    budget = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    spent_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    
    # Progress Tracking
    progress_percentage = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Project completion percentage"
    )
    
    # Additional Details
    location = models.CharField(max_length=200, null=True, blank=True)
    beneficiaries = models.IntegerField(default=0, help_text="Number of people benefiting")
    contractor = models.CharField(max_length=200, blank=True)
    project_manager = models.CharField(max_length=100, null=True, blank=True)
    
    # Updates
    last_updated = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-priority', 'status', 'end_date']
        verbose_name = "Project"
        verbose_name_plural = "Projects"

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    @property
    def is_delayed(self):
        if self.status != 'Completed' and self.end_date < timezone.now().date():
            return True
        return False
    
    @property
    def budget_utilized_percentage(self):
        if self.budget:
            return (self.spent_amount / self.budget) * 100
        return 0
    
    @property
    def days_remaining(self):
        if self.status == 'Completed':
            return 0
        today = timezone.now().date()
        if self.end_date > today:
            return (self.end_date - today).days
        return 0
    
    def get_category_icon(self):
        icons = {
            'Infrastructure': '🏗️',
            'Water Supply': '💧',
            'Sanitation': '🚽',
            'Education': '📚',
            'Healthcare': '🏥',
            'Agriculture': '🌾',
            'Energy': '⚡',
            'Other': '📋'
        }
        return icons.get(self.category, '📋')

    def get_status_display(self):
        return dict(self.STATUS_CHOICES).get(self.status, self.status)

    def get_priority_display(self):
        return dict([(1, 'Low'), (2, 'Medium'), (3, 'High')]).get(self.priority, str(self.priority))
        
    def get_status_color(self):
        colors = {
            'Not Started': 'gray',
            'In Progress': 'blue',
            'Completed': 'green',
            'Delayed': 'red',
            'On Hold': 'yellow'
        }
        return colors.get(self.status, 'gray')