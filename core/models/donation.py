from django.db import models
from django.utils import timezone

class Donation(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    donated_at = models.DateTimeField(default=timezone.now)
    is_volunteer = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-donated_at']

    def __str__(self):
        return f"{self.name} - ₹{self.amount} on {self.donated_at.strftime('%Y-%m-%d')}"