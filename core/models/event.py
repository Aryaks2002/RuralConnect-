from django.db import models
from django.utils import timezone

class Event(models.Model):
    EVENT_TYPES = [
        ('meeting', 'Public Meeting'),
        ('health', 'Health Camp'),
        ('education', 'Educational Event'),
        ('emergency', 'Emergency'),
    ]
    event_type = models.CharField(
        max_length=20, 
        choices=EVENT_TYPES, 
        default='meeting',
        help_text="Select the type of event"
    )
    title = models.CharField(
        max_length=100,
        help_text="Enter the title of the event"
    )
    description = models.TextField(
        blank=True, 
        default='',
        help_text="Provide a detailed description of the event"
    )
    date = models.DateField(
        help_text="Select the date when the event will take place"
    )
    time = models.TimeField(
        help_text="Select the time when the event will start"
    )
    location = models.CharField(
        max_length=200,
        help_text="Enter the location where the event will be held"
    )
    is_urgent = models.BooleanField(
        default=False,
        help_text="Check this if the event requires immediate attention"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Uncheck this to hide the event from the public view"
    )
    is_public = models.BooleanField(
        default=True,
        help_text="Whether this event should be shown on the public alerts page"
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Automatically set when the event is created"
    )

    class Meta:
        ordering = ['-is_urgent', 'date', 'time']
        verbose_name = "Event"
        verbose_name_plural = "Events & Alerts"

    def __str__(self):
        return f"{self.title} ({self.get_event_type_display()} on {self.date})"

    def is_upcoming(self):
        return self.date >= timezone.now().date()
    is_upcoming.boolean = True
    is_upcoming.short_description = "Upcoming?"