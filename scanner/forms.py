from django import forms
from django.core.validators import RegexValidator

TEN_DIGIT = RegexValidator(r'^\d{10}$', 'Enter a valid 10-digit mobile number')

EC_CHOICES = [('L','L'),('M','M'),('Q','Q'),('H','H')]
FMT_CHOICES = [('PNG','PNG'),('SVG','SVG')]

class GenerateForm(forms.Form):
    mobnumb = forms.CharField(label='Mobile (optional)', required=False, validators=[TEN_DIGIT])
    qrdata = forms.CharField(label='Text/URL to encode', widget=forms.Textarea(attrs={'rows':3}))
    fg_color = forms.CharField(initial='#000000')
    bg_color = forms.CharField(initial='#ffffff')
    scale = forms.IntegerField(min_value=2, max_value=24, initial=8)
    border = forms.IntegerField(min_value=1, max_value=10, initial=4)
    ec_level = forms.ChoiceField(choices=EC_CHOICES, initial='M')
    fmt = forms.ChoiceField(choices=FMT_CHOICES, initial='PNG')
    logo = forms.BooleanField(required=False)
    logo_file = forms.ImageField(required=False)

class ScanForm(forms.Form):
    image = forms.ImageField(required=True)
