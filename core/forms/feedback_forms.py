from django import forms
from ..models import Feedback

class FeedbackForm(forms.ModelForm):
    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        required=True,
        widget=forms.HiddenInput(attrs={'id': 'id_rating_hidden'})
    )

    class Meta:
        model = Feedback
        fields = ['name', 'rating', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400',
                'placeholder': 'Your Name (optional)'
            }),
            'message': forms.Textarea(attrs={
                'class': 'w-full p-3 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 min-h-[120px] focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 transition duration-150 ease-in-out resize-y',
                'rows': 4,
                'placeholder': 'Share your feedback here...'
            })
        }
