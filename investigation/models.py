from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class UserProfile(models.Model):
    """Extended user profile with role-based access"""
    ROLE_CHOICES = [
        ('admin', 'Administrator'),
        ('investigator', 'Investigator'),
        ('reporter', 'Public Reporter'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='reporter')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    badge_number = models.CharField(max_length=50, blank=True, help_text="For investigators")
    department = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"


class CrimeReport(models.Model):
    """Main crime report model"""
    CRIME_TYPE_CHOICES = [
        ('phishing', 'Phishing/Email Fraud'),
        ('hacking', 'Hacking/Unauthorized Access'),
        ('identity_theft', 'Identity Theft'),
        ('cyberbullying', 'Cyberbullying/Harassment'),
        ('financial_fraud', 'Financial Fraud/Scam'),
        ('ransomware', 'Ransomware Attack'),
        ('data_breach', 'Data Breach'),
        ('social_media', 'Social Media Crime'),
        ('online_stalking', 'Online Stalking'),
        ('child_exploitation', 'Child Exploitation'),
        ('other', 'Other'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('reported', 'Reported'),
        ('under_review', 'Under Review'),
        ('investigating', 'Under Investigation'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    report_id = models.CharField(max_length=20, unique=True, editable=False)
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='crime_reports')
    crime_type = models.CharField(max_length=50, choices=CRIME_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    incident_date = models.DateTimeField()
    location = models.CharField(max_length=200, blank=True)
    
    # Online identification fields
    suspect_email = models.EmailField(blank=True, help_text="Suspect's email if known")
    suspect_phone = models.CharField(max_length=20, blank=True)
    suspect_ip = models.GenericIPAddressField(blank=True, null=True, help_text="IP address if available")
    suspect_social_media = models.TextField(blank=True, help_text="Social media profiles/URLs")
    suspect_website = models.URLField(blank=True, help_text="Related website/domain")
    
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='reported')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.report_id:
            # Generate unique report ID
            last_report = CrimeReport.objects.all().order_by('id').last()
            if last_report:
                last_id = int(last_report.report_id.split('-')[1])
                self.report_id = f"CR-{last_id + 1:06d}"
            else:
                self.report_id = "CR-000001"
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.report_id} - {self.title}"
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Crime Report"
        verbose_name_plural = "Crime Reports"


class Case(models.Model):
    """Investigation case model"""
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('investigating', 'Under Investigation'),
        ('pending', 'Pending'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    case_number = models.CharField(max_length=20, unique=True, editable=False)
    crime_report = models.OneToOneField(CrimeReport, on_delete=models.CASCADE, related_name='case')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                    related_name='assigned_cases', limit_choices_to={'profile__role': 'investigator'})
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    investigation_notes = models.TextField(blank=True)
    findings = models.TextField(blank=True)
    resolution_details = models.TextField(blank=True)
    
    opened_at = models.DateTimeField(auto_now_add=True)
    closed_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.case_number:
            # Generate unique case number
            last_case = Case.objects.all().order_by('id').last()
            if last_case:
                last_id = int(last_case.case_number.split('-')[1])
                self.case_number = f"CASE-{last_id + 1:06d}"
            else:
                self.case_number = "CASE-000001"
        
        if self.status == 'closed' and not self.closed_at:
            self.closed_at = timezone.now()
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.case_number} - {self.crime_report.title}"
    
    class Meta:
        ordering = ['-opened_at']
        verbose_name = "Investigation Case"
        verbose_name_plural = "Investigation Cases"


class Suspect(models.Model):
    """Suspect database with online identification"""
    name = models.CharField(max_length=200, blank=True, help_text="Real name if known")
    alias = models.CharField(max_length=200, help_text="Online alias/username")
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    ip_addresses = models.TextField(blank=True, help_text="Known IP addresses (one per line)")
    social_media_profiles = models.TextField(blank=True, help_text="Social media URLs (one per line)")
    websites = models.TextField(blank=True, help_text="Associated websites/domains")
    
    physical_description = models.TextField(blank=True)
    known_location = models.CharField(max_length=200, blank=True)
    
    photo = models.ImageField(upload_to='suspects/', blank=True, null=True)
    
    cases = models.ManyToManyField(Case, related_name='suspects', blank=True)
    
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True, help_text="Is this suspect currently active?")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.alias if self.alias else self.name
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = "Suspect"
        verbose_name_plural = "Suspects"


class Evidence(models.Model):
    """Digital evidence storage"""
    EVIDENCE_TYPE_CHOICES = [
        ('screenshot', 'Screenshot'),
        ('document', 'Document'),
        ('log', 'Log File'),
        ('email', 'Email'),
        ('chat', 'Chat/Message'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('other', 'Other'),
    ]
    
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='evidence')
    evidence_type = models.CharField(max_length=20, choices=EVIDENCE_TYPE_CHOICES)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    file = models.FileField(upload_to='evidence/')
    
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # Chain of custody
    hash_value = models.CharField(max_length=64, blank=True, help_text="File hash for integrity")
    
    def __str__(self):
        return f"{self.title} - {self.case.case_number}"
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = "Evidence"
        verbose_name_plural = "Evidence"


class CaseActivity(models.Model):
    """Activity log for cases"""
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='activities')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    activity_type = models.CharField(max_length=50)
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.case.case_number} - {self.activity_type}"
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Case Activity"
        verbose_name_plural = "Case Activities"


class OnlineIdentityLookup(models.Model):
    """Track online identity lookup history"""
    LOOKUP_TYPE_CHOICES = [
        ('ip', 'IP Address'),
        ('email', 'Email'),
        ('domain', 'Domain/Website'),
        ('phone', 'Phone Number'),
    ]
    
    case = models.ForeignKey(Case, on_delete=models.CASCADE, related_name='lookups', null=True, blank=True)
    lookup_type = models.CharField(max_length=20, choices=LOOKUP_TYPE_CHOICES)
    query = models.CharField(max_length=200)
    results = models.TextField(blank=True)
    
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    performed_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.lookup_type} - {self.query}"
    
    class Meta:
        ordering = ['-performed_at']
        verbose_name = "Online Identity Lookup"
        verbose_name_plural = "Online Identity Lookups"
