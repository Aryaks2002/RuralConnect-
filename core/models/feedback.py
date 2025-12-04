from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from .complaint import Complaint

class Feedback(models.Model):
    RATING_CHOICES = [
        (1, '⭐'),
        (2, '⭐⭐'),
        (3, '⭐⭐⭐'),
        (4, '⭐⭐⭐⭐'),
        (5, '⭐⭐⭐⭐⭐'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='feedback',
        help_text="User who submitted the feedback"
    )
    name = models.CharField(max_length=100, blank=True, help_text="Name (for anonymous feedback)")
    rating = models.IntegerField(
        choices=RATING_CHOICES, 
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="How would you rate your experience?"
    )
    message = models.TextField(help_text="Please share your feedback")
    is_feedback = models.BooleanField(
        default=True,
        help_text="True if this is general feedback, False if this is a website review"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Website Feedback'
        verbose_name_plural = 'Website Feedback'

    def __str__(self):
        return f"Feedback by {self.name or 'Anonymous'} - {self.get_rating_display()}"
    
    @property
    def rating_stars(self):
        return '⭐' * self.rating

class ComplaintFeedback(models.Model):
    complaint = models.ForeignKey(
        Complaint,
        on_delete=models.CASCADE,
        related_name='feedback'
    )
    name = models.CharField(max_length=100, blank=True, help_text="Your name (optional)")
    description = models.TextField(help_text="Your feedback on this complaint")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Complaint Feedback'
        verbose_name_plural = 'Complaint Feedback'

    def __str__(self):
        return f"Feedback on Complaint #{self.complaint.id} by {self.name or 'Anonymous'}"