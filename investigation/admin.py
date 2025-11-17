from django.contrib import admin
from .models import (
    UserProfile, CrimeReport, Case, Suspect, 
    Evidence, CaseActivity, OnlineIdentityLookup
)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'phone', 'department', 'created_at']
    list_filter = ['role', 'created_at']
    search_fields = ['user__username', 'user__email', 'phone', 'badge_number']


@admin.register(CrimeReport)
class CrimeReportAdmin(admin.ModelAdmin):
    list_display = ['report_id', 'title', 'crime_type', 'reporter', 'priority', 'status', 'created_at']
    list_filter = ['crime_type', 'priority', 'status', 'created_at']
    search_fields = ['report_id', 'title', 'description', 'suspect_email', 'suspect_ip']
    readonly_fields = ['report_id', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Report Information', {
            'fields': ('report_id', 'reporter', 'crime_type', 'title', 'description')
        }),
        ('Incident Details', {
            'fields': ('incident_date', 'location')
        }),
        ('Suspect Information', {
            'fields': ('suspect_email', 'suspect_phone', 'suspect_ip', 'suspect_social_media', 'suspect_website')
        }),
        ('Status', {
            'fields': ('priority', 'status', 'created_at', 'updated_at')
        }),
    )


@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ['case_number', 'crime_report', 'assigned_to', 'status', 'opened_at', 'closed_at']
    list_filter = ['status', 'opened_at', 'closed_at']
    search_fields = ['case_number', 'crime_report__report_id', 'crime_report__title']
    readonly_fields = ['case_number', 'opened_at', 'updated_at']
    
    fieldsets = (
        ('Case Information', {
            'fields': ('case_number', 'crime_report', 'assigned_to', 'status')
        }),
        ('Investigation', {
            'fields': ('investigation_notes', 'findings', 'resolution_details')
        }),
        ('Timeline', {
            'fields': ('opened_at', 'closed_at', 'updated_at')
        }),
    )


@admin.register(Suspect)
class SuspectAdmin(admin.ModelAdmin):
    list_display = ['alias', 'name', 'email', 'phone', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'alias', 'email', 'phone', 'ip_addresses']
    filter_horizontal = ['cases']


@admin.register(Evidence)
class EvidenceAdmin(admin.ModelAdmin):
    list_display = ['title', 'case', 'evidence_type', 'uploaded_by', 'uploaded_at']
    list_filter = ['evidence_type', 'uploaded_at']
    search_fields = ['title', 'description', 'case__case_number']
    readonly_fields = ['uploaded_at']


@admin.register(CaseActivity)
class CaseActivityAdmin(admin.ModelAdmin):
    list_display = ['case', 'activity_type', 'user', 'timestamp']
    list_filter = ['activity_type', 'timestamp']
    search_fields = ['case__case_number', 'description']
    readonly_fields = ['timestamp']


@admin.register(OnlineIdentityLookup)
class OnlineIdentityLookupAdmin(admin.ModelAdmin):
    list_display = ['lookup_type', 'query', 'case', 'performed_by', 'performed_at']
    list_filter = ['lookup_type', 'performed_at']
    search_fields = ['query', 'case__case_number']
    readonly_fields = ['performed_at']
