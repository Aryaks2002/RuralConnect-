from django import forms
from ..models import Project

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = [
            'title', 'description', 'category', 'status', 'priority', 
            'location', 'start_date', 'end_date', 'budget', 'spent_amount',
            'progress_percentage', 'project_manager', 'contractor', 
            'beneficiaries', 'notes'
        ]
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Project Title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-textarea',
                'rows': 3,
                'placeholder': 'Project Description'
            }),
            'category': forms.Select(attrs={
                'class': 'form-select'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-select'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Project Location'
            }),
            'start_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
            'end_date': forms.DateInput(attrs={
                'class': 'form-input',
                'type': 'date'
            }),
            'budget': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Budget Amount',
                'min': '0',
                'step': '1000'
            }),
            'project_manager': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Project Manager Name'
            }),
            'contractor': forms.TextInput(attrs={
                'class': 'form-input',
                'placeholder': 'Contractor Name (Optional)'
            }),
            'spent_amount': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Amount Spent',
                'min': '0',
                'step': '1000'
            }),
            'progress_percentage': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Progress (%)',
                'min': '0',
                'max': '100',
                'step': '1'
            }),
            'beneficiaries': forms.NumberInput(attrs={
                'class': 'form-input',
                'placeholder': 'Number of Beneficiaries',
                'min': '0'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'form-textarea',
                'placeholder': 'Additional Notes',
                'rows': '3'
            }),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add form-label class to all field labels
        for field in self.fields.values():
            field.label_attrs = {'class': 'form-label'}
            # Add required indicator to required fields
            if field.required:
                field.label = f"{field.label}*"
        
        # Add help text for specific fields
        self.fields['priority'].help_text = 'High priority projects will be displayed first'
        self.fields['budget'].help_text = 'Enter the total budget in rupees'
        self.fields['spent_amount'].help_text = 'Amount spent on the project so far'
        self.fields['progress_percentage'].help_text = 'Current completion percentage (0-100)'
        self.fields['contractor'].help_text = 'Optional: Enter if the project is contracted'
        self.fields['beneficiaries'].help_text = 'Estimated number of people benefiting from this project'
        
        # Set initial values
        if not self.instance.pk:  # If this is a new project
            self.fields['status'].initial = 'Not Started'
            self.fields['priority'].initial = 2  # Medium
            self.fields['spent_amount'].initial = 0
            self.fields['progress_percentage'].initial = 0