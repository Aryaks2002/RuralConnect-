from django import forms
from ..models import Event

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