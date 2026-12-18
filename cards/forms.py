from django import forms
from .models import Customization, Review


class CustomizationForm(forms.ModelForm):
    class Meta:
        model = Customization
        fields = ['bride_name', 'groom_name', 'wedding_date', 'venue',
                  'font_choice', 'card_style', 'palette', 'ornament']
        widgets = {
            'bride_name':   forms.TextInput(attrs={'placeholder': "Bride's name", 'class': 'form-input'}),
            'groom_name':   forms.TextInput(attrs={'placeholder': "Groom's name", 'class': 'form-input'}),
            'wedding_date': forms.TextInput(attrs={'placeholder': 'e.g. Saturday, 14th December 2024', 'class': 'form-input'}),
            'venue':        forms.TextInput(attrs={'placeholder': 'Venue name & city', 'class': 'form-input'}),
            'font_choice':  forms.Select(attrs={'class': 'form-select'}),
            'card_style':   forms.Select(attrs={'class': 'form-select'}),
            'palette':      forms.HiddenInput(),
            'ornament':     forms.HiddenInput(),
        }


class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating':  forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'rows': 3, 'class': 'form-textarea', 'placeholder': 'Share your experience...'}),
        }
