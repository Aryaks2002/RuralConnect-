from django.db import models

class Complaint(models.Model):
    STATUS_CHOICES = [
        ("Pending", "Pending"),
        ("In Review", "In Review"),
        ("Resolved", "Resolved"),
        ("Rejected", "Rejected"),
    ]
    CATEGORY_CHOICES = [
        ("electricity", "Electricity"),
        ("waste", "Waste Management"),
        ("water", "Water Supply"),
        ("road", "Road Infrastructure"),
    ]
    name = models.CharField(max_length=100)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    description = models.TextField()
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)
    image = models.ImageField(upload_to='complaint_images/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.category} (ID: {self.id})"