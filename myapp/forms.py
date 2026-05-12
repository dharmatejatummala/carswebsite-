from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Car, CarImage, Review, Inquiry, Contact


class RegisterForm(UserCreationForm):
    email      = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=50, required=True)
    last_name  = forms.CharField(max_length=50, required=True)

    class Meta:
        model  = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']


class CarForm(forms.ModelForm):
    class Meta:
        model  = Car
        exclude = ['seller', 'created_date', 'updated_date']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5}),
        }


class CarImageForm(forms.ModelForm):
    class Meta:
        model  = CarImage
        fields = ['image', 'caption']


class ReviewForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(i, f'{i} Star{"s" if i > 1 else ""}') for i in range(1, 6)],
        widget=forms.RadioSelect
    )

    class Meta:
        model  = Review
        fields = ['rating', 'comment']
        widgets = {
            'comment': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Share your experience...'}),
        }


class InquiryForm(forms.ModelForm):
    preferred_date = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'type': 'date'}),
        help_text='Required for Test Drive booking'
    )

    class Meta:
        model  = Inquiry
        fields = ['name', 'email', 'phone', 'inquiry_type', 'preferred_date', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Write your message...'}),
            'phone':   forms.TextInput(attrs={'placeholder': '+91 9999 999999'}),
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model  = Contact
        fields = ['name', 'email', 'subject', 'phone', 'message']
        widgets = {
            'message': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Write your message...'}),
        }


class CarSearchForm(forms.Form):
    keyword      = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'Search by name or model...'}))
    brand        = forms.ChoiceField(required=False, choices=[('', 'All Brands')])
    car_type     = forms.ChoiceField(required=False, choices=[('', 'All Types')])
    condition    = forms.ChoiceField(required=False, choices=[('', 'Any Condition')])
    fuel_type    = forms.ChoiceField(required=False, choices=[('', 'Any Fuel')])
    transmission = forms.ChoiceField(required=False, choices=[('', 'Any Transmission')])
    min_price    = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={'placeholder': 'Min Price'}))
    max_price    = forms.DecimalField(required=False, min_value=0, widget=forms.NumberInput(attrs={'placeholder': 'Max Price'}))
    min_year     = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'From Year'}))
    max_year     = forms.IntegerField(required=False, widget=forms.NumberInput(attrs={'placeholder': 'To Year'}))
    location     = forms.CharField(required=False, widget=forms.TextInput(attrs={'placeholder': 'City / Location'}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .models import BRAND_CHOICES, CAR_TYPE_CHOICES, FUEL_CHOICES, TRANSMISSION_CHOICES, CONDITION_CHOICES
        self.fields['brand'].choices        = [('', 'All Brands')]        + list(BRAND_CHOICES)
        self.fields['car_type'].choices     = [('', 'All Types')]         + list(CAR_TYPE_CHOICES)
        self.fields['condition'].choices    = [('', 'Any Condition')]     + list(CONDITION_CHOICES)
        self.fields['fuel_type'].choices    = [('', 'Any Fuel')]          + list(FUEL_CHOICES)
        self.fields['transmission'].choices = [('', 'Any Transmission')]  + list(TRANSMISSION_CHOICES)
