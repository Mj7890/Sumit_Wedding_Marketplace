from django import forms
from .models import PrinterCardOrder


def _fi(placeholder='', cls='form-input', **kw):
    """Helper: TextInput with class and placeholder."""
    return forms.TextInput(attrs={'class': cls, 'placeholder': placeholder, **kw})


class PrinterCardOrderForm(forms.ModelForm):
    class Meta:
        model = PrinterCardOrder
        fields = [
            'card_type',
            'primary_name', 'primary_father_name', 'primary_dada_name', 'primary_address',
            'secondary_name', 'secondary_father_name', 'secondary_address',
            'sagaai_date', 'sagaai_time', 'sagaai_preetibhoj',
            'shaadi_date',
            'barat_swagat', 'shaadi_preetibhoj', 'vivah_sthal',
            'ghudchadi_time', 'barat_prasthan', 'barat_destination',
            'reception_date', 'reception_preetibhoj', 'reception_sthal',
            'extra_info', 'bal_aakanksha',
            'darshanaabhilashi', 'vineet', 'phone',
        ]
        widgets = {
            'card_type':             forms.HiddenInput(),
            'primary_name':          _fi('पूरा नाम लिखें'),
            'primary_father_name':   _fi(),
            'primary_dada_name':     _fi(),
            'primary_address':       forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'पूरा पता'}),
            'secondary_name':        _fi('पूरा नाम लिखें'),
            'secondary_father_name': _fi(),
            'secondary_address':     forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'पूरा पता'}),
            'sagaai_date':           _fi('दिनांक'),
            'sagaai_time':           _fi('बजे'),
            'sagaai_preetibhoj':     _fi(),
            'shaadi_date':           _fi('दिनांक'),
            'barat_swagat':          _fi('समय'),
            'shaadi_preetibhoj':     _fi(),
            'vivah_sthal':           forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'ghudchadi_time':        _fi(),
            'barat_prasthan':        _fi(),
            'barat_destination':     forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
            'reception_date':        _fi('दिनांक'),
            'reception_preetibhoj':  _fi('समय'),
            'reception_sthal':       _fi(),
            'extra_info':            forms.Textarea(attrs={'class': 'form-input', 'rows': 2, 'placeholder': 'अतिरिक्त जानकारी...'}),
            'bal_aakanksha':         _fi(),
            'darshanaabhilashi':     _fi(),
            'vineet':                _fi(),
            'phone':                 forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'फोन नंबर', 'type': 'tel'}),
        }
