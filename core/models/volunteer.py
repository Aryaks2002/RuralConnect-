from django.db import models
from django.core.validators import MinValueValidator

class Volunteer(models.Model):
    SKILL_CHOICES = [
        ("teaching", "Teaching"),
        ("healthcare", "Healthcare"),
        ("farming", "Farming"),
        ("technical", "Technical/IT"),
        ("community", "Community Work"),
        ("other", "Other Skills"),
    ]

    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=100, help_text="Phone number or email address", default="")
    skills = models.CharField(max_length=50, choices=SKILL_CHOICES, default="community")
    qualification = models.CharField(max_length=200, blank=True, null=True)
    hours_available = models.PositiveIntegerField(
        help_text="Number of hours you can contribute per week",
        default=1,
        validators=[MinValueValidator(1)]
    )
    availability = models.CharField(
        max_length=200,
        help_text="When are you available to volunteer?",
        blank=True,
        null=True
    )
    motivation = models.TextField(
        help_text="Why do you want to volunteer?",
        blank=True
    )
    hours_contributed = models.PositiveIntegerField(
        help_text="Total hours contributed so far",
        default=0
    )
    donation_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Amount donated (if any)")
    is_active = models.BooleanField(default=True)
    registered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-registered_at']

    def __str__(self):
        return self.name
        
    def update_hours(self, hours):
        """Update the total hours contributed by adding new hours"""
        self.hours_contributed += hours
        self.save()

    @property
    def total_contribution(self):
        """Returns total contribution including hours and donations"""
        return f"{self.hours_contributed} hrs | ₹{self.donation_amount}"