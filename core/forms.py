from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models.custom_user import CustomUser
from .models import Feedback
from .models import (
    Complaint, Volunteer, Feedback,
    Project, Event, ComplaintFeedback)


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['name', 'rating', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Your name (optional)'
            }),
            'rating': forms.HiddenInput(),  # ⭐ Hidden input for JS star system ⭐
            'message': forms.Textarea(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 min-h-[120px] focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out resize-y',
                'rows': 3,
                'placeholder': 'Write your feedback here...'
            }),
        }

class UserSignupForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'Email address'
        })
    )
    first_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'First Name'
        })
    )
    last_name = forms.CharField(
        required=True,
        widget=forms.TextInput(attrs={
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'Last Name'
        })
    )

    class Meta:
        model = CustomUser
        fields = ('username', 'email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Add styling to default fields
        self.fields['username'].widget.attrs.update({
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-t-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'Username'
        })
        self.fields['password1'].widget.attrs.update({
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'Password'
        })
        self.fields['password2'].widget.attrs.update({
            'class': 'appearance-none rounded-none relative block w-full px-3 py-2 border border-gray-300 placeholder-gray-500 text-gray-900 rounded-b-md focus:outline-none focus:ring-blue-500 focus:border-blue-500 focus:z-10 sm:text-sm',
            'placeholder': 'Confirm Password'
        })

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError("This email address is already in use.")
        return email

class ComplaintForm(forms.ModelForm):
    class Meta:
        model = Complaint
        fields = ['name', 'category', 'description', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'Your Name'
            }),
            'category': forms.Select(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500',
                'rows': 4,
                'placeholder': 'Describe the issue in detail'
            }),
            'image': forms.FileInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-blue-500 focus:border-blue-500',
                'accept': 'image/*'
            }),
        }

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

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['title', 'event_type', 'description', 'date', 'time', 'location', 'is_urgent', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500',
                'placeholder': 'Event Title'
            }),
            'event_type': forms.Select(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500',
                'rows': 3,
                'placeholder': 'Event Description'
            }),
            'date': forms.DateInput(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500',
                'type': 'date'
            }),
            'time': forms.TimeInput(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500',
                'type': 'time'
            }),
            'location': forms.TextInput(attrs={
                'class': 'w-full rounded-md border-gray-300 focus:border-blue-500 focus:ring-blue-500',
                'placeholder': 'Event Location'
            }),
            'is_urgent': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500'
            }),
            'is_active': forms.CheckboxInput(attrs={
                'class': 'h-4 w-4 rounded border-gray-300 text-blue-600 focus:ring-blue-500'
            }),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['is_active'].initial = True  # Set default value to True
        self.fields['event_type'].empty_label = None  # Remove empty choice from event_type

class VolunteerForm(forms.ModelForm):
    class Meta:
        model = Volunteer
        fields = ['name', 'contact', 'qualification', 'skills', 'hours_available', 
                 'availability', 'motivation']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Your full name'
            }),
            'contact': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Phone number or email'
            }),
            'qualification': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Your educational qualification or relevant experience'
            }),
            'skills': forms.Select(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out'
            }),
            'hours_available': forms.NumberInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Hours per week',
                'min': '1'
            }),
            'availability': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'When are you available? (e.g., weekends, evenings)'
            }),
            'motivation': forms.Textarea(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 min-h-[120px] focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out resize-y',
                'rows': 3,
                'placeholder': 'Why do you want to volunteer?'
            }),
        }

class ComplaintFeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        required=True,
        widget=forms.HiddenInput(attrs={'id': 'id_rating_hidden'})
    )

    class Meta:
        model = ComplaintFeedback
        fields = ['name', 'rating', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
                'placeholder': 'Your name (optional)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 min-h-[120px] focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out resize-y',
                'rows': 3,
                'placeholder': 'Your feedback on this complaint'
            })
        }

class VolunteerDonationForm(forms.Form):
    volunteer = forms.ModelChoiceField(
        queryset=Volunteer.objects.filter(is_active=True),
        widget=forms.Select(attrs={
            'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out'
        }),
        empty_label=None
    )
    donation_amount = forms.DecimalField(
        min_value=1,
        decimal_places=2,
        widget=forms.NumberInput(attrs={
            'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out',
            'placeholder': 'Enter amount in rupees',
            'min': '1',
            'step': '0.01'
        })
    )