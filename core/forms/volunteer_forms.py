from django import forms
from ..models import Volunteer

class VolunteerForm(forms.ModelForm):
    def clean_hours_available(self):
        hours = self.cleaned_data.get('hours_available')
        if hours is None:
            raise forms.ValidationError('Please enter the number of hours you can contribute per week.')
        if hours < 1:
            raise forms.ValidationError('Hours must be at least 1.')
        return hours

    def save(self, commit=True):
        instance = super().save(commit=False)
        instance.hours_contributed = 0  # Initialize hours contributed
        if commit:
            instance.save()
        return instance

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
            'placeholder': 'Enter amount to donate',
            'min': '1'
        })
    )

    def clean_donation_amount(self):
        amount = self.cleaned_data['donation_amount']
        if amount <= 0:
            raise forms.ValidationError("Please enter a positive donation amount.")
        return amount