from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import CrimeReport, Case, Suspect, Evidence, OnlineIdentityLookup, UserProfile


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=100, required=True)
    last_name = forms.CharField(max_length=100, required=True)
    phone = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)
    
    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.create(
                user=user,
                role='reporter',
                phone=self.cleaned_data.get('phone', ''),
                address=self.cleaned_data.get('address', '')
            )
        return user


class CrimeReportForm(forms.ModelForm):
    class Meta:
        model = CrimeReport
        fields = [
            'crime_type', 'title', 'description', 'incident_date', 'location',
            'suspect_email', 'suspect_phone', 'suspect_ip', 
            'suspect_social_media', 'suspect_website'
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 5, 'placeholder': 'Provide detailed description of the incident...'}),
            'incident_date': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'location': forms.TextInput(attrs={'placeholder': 'City, State, Country'}),
            'suspect_email': forms.EmailInput(attrs={'placeholder': 'suspect@example.com'}),
            'suspect_phone': forms.TextInput(attrs={'placeholder': '+1234567890'}),
            'suspect_ip': forms.TextInput(attrs={'placeholder': '192.168.1.1'}),
            'suspect_social_media': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Social media profiles (one per line)'}),
            'suspect_website': forms.URLInput(attrs={'placeholder': 'https://example.com'}),
        }
        help_texts = {
            'suspect_email': 'Email address of the suspect if known',
            'suspect_ip': 'IP address if available from logs',
            'suspect_social_media': 'Any social media profiles related to the crime',
        }


class CaseUpdateForm(forms.ModelForm):
    class Meta:
        model = Case
        fields = ['assigned_to', 'status', 'investigation_notes', 'findings', 'resolution_details']
        widgets = {
            'investigation_notes': forms.Textarea(attrs={'rows': 5}),
            'findings': forms.Textarea(attrs={'rows': 5}),
            'resolution_details': forms.Textarea(attrs={'rows': 5}),
        }


class SuspectForm(forms.ModelForm):
    class Meta:
        model = Suspect
        fields = [
            'name', 'alias', 'email', 'phone', 'ip_addresses', 
            'social_media_profiles', 'websites', 'physical_description', 
            'known_location', 'photo', 'notes', 'is_active'
        ]
        widgets = {
            'ip_addresses': forms.Textarea(attrs={'rows': 3, 'placeholder': 'One IP per line'}),
            'social_media_profiles': forms.Textarea(attrs={'rows': 3, 'placeholder': 'One URL per line'}),
            'websites': forms.Textarea(attrs={'rows': 3, 'placeholder': 'One domain per line'}),
            'physical_description': forms.Textarea(attrs={'rows': 4}),
            'notes': forms.Textarea(attrs={'rows': 4}),
        }


class EvidenceForm(forms.ModelForm):
    class Meta:
        model = Evidence
        fields = ['evidence_type', 'title', 'description', 'file']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }


class OnlineIdentityLookupForm(forms.ModelForm):
    class Meta:
        model = OnlineIdentityLookup
        fields = ['lookup_type', 'query']
        widgets = {
            'query': forms.TextInput(attrs={'placeholder': 'Enter IP, email, domain, or phone number'}),
        }


class CrimeReportSearchForm(forms.Form):
    search_query = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'placeholder': 'Search by report ID, title, or description...', 'class': 'form-control'})
    )
    crime_type = forms.ChoiceField(
        required=False,
        choices=[('', 'All Types')] + CrimeReport.CRIME_TYPE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    status = forms.ChoiceField(
        required=False,
        choices=[('', 'All Status')] + CrimeReport.STATUS_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    priority = forms.ChoiceField(
        required=False,
        choices=[('', 'All Priorities')] + CrimeReport.PRIORITY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
