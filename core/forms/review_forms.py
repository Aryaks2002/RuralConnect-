from django import forms
from ..models import Review

class ReviewForm(forms.ModelForm):
    rating = forms.IntegerField(
        min_value=1,
        max_value=5,
        widget=forms.NumberInput(attrs={
            'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400',
            'min': '1',
            'max': '5',
            'placeholder': 'Rating (1-5)'
        })
    )

    class Meta:
        model = Review
        fields = ['name', 'rating', 'review_text']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400',
                'placeholder': 'Your Name'
            }),
            'review_text': forms.Textarea(attrs={
                'class': 'w-full p-2 rounded-lg border border-gray-300 shadow-sm text-gray-900 placeholder-gray-400 min-h-[120px] focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-blue-400 resize-y',
                'rows': 4,
                'placeholder': 'Write your review here...'
            })
        }