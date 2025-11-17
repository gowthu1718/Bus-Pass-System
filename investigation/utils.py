import requests
import socket
import re
from datetime import datetime


def lookup_ip_address(ip):
    """Lookup IP address information using ipapi.co"""
    try:
        response = requests.get(f'https://ipapi.co/{ip}/json/', timeout=5)
        if response.status_code == 200:
            data = response.json()
            return {
                'success': True,
                'ip': data.get('ip'),
                'city': data.get('city'),
                'region': data.get('region'),
                'country': data.get('country_name'),
                'country_code': data.get('country_code'),
                'postal': data.get('postal'),
                'latitude': data.get('latitude'),
                'longitude': data.get('longitude'),
                'timezone': data.get('timezone'),
                'isp': data.get('org'),
                'asn': data.get('asn'),
            }
        else:
            return {'success': False, 'error': 'Unable to fetch IP information'}
    except Exception as e:
        return {'success': False, 'error': str(e)}


def validate_email(email):
    """Validate email format and check domain"""
    email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if not re.match(email_pattern, email):
        return {'success': False, 'error': 'Invalid email format'}
    
    try:
        domain = email.split('@')[1]
        # Check if domain has MX records
        socket.gethostbyname(domain)
        
        return {
            'success': True,
            'email': email,
            'domain': domain,
            'valid_format': True,
            'domain_exists': True,
        }
    except socket.gaierror:
        return {
            'success': True,
            'email': email,
            'domain': email.split('@')[1],
            'valid_format': True,
            'domain_exists': False,
            'warning': 'Domain does not exist or cannot be resolved'
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def lookup_domain(domain):
    """Lookup domain information"""
    try:
        # Remove protocol if present
        domain = domain.replace('https://', '').replace('http://', '').split('/')[0]
        
        # Get IP address
        ip_address = socket.gethostbyname(domain)
        
        # Try to get WHOIS info (basic version without python-whois due to potential issues)
        result = {
            'success': True,
            'domain': domain,
            'ip_address': ip_address,
            'resolved': True,
        }
        
        # Get IP location info
        ip_info = lookup_ip_address(ip_address)
        if ip_info.get('success'):
            result['location'] = {
                'country': ip_info.get('country'),
                'city': ip_info.get('city'),
                'isp': ip_info.get('isp'),
            }
        
        return result
        
    except socket.gaierror:
        return {
            'success': False,
            'domain': domain,
            'error': 'Domain cannot be resolved',
            'resolved': False,
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}


def validate_phone(phone):
    """Basic phone number validation"""
    # Remove common formatting characters
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    if len(cleaned) < 10:
        return {'success': False, 'error': 'Phone number too short'}
    
    return {
        'success': True,
        'phone': phone,
        'cleaned': cleaned,
        'valid_format': True,
        'note': 'Phone validation is basic. Use specialized services for detailed lookup.'
    }


def extract_social_media_info(url):
    """Extract information from social media URLs"""
    platforms = {
        'facebook.com': 'Facebook',
        'twitter.com': 'Twitter',
        'x.com': 'X (Twitter)',
        'instagram.com': 'Instagram',
        'linkedin.com': 'LinkedIn',
        'tiktok.com': 'TikTok',
        'youtube.com': 'YouTube',
        'reddit.com': 'Reddit',
        'snapchat.com': 'Snapchat',
        'telegram.org': 'Telegram',
        'whatsapp.com': 'WhatsApp',
    }
    
    for domain, platform in platforms.items():
        if domain in url.lower():
            # Extract username if possible
            username = None
            if '/' in url:
                parts = url.rstrip('/').split('/')
                if len(parts) > 0:
                    username = parts[-1]
            
            return {
                'success': True,
                'platform': platform,
                'url': url,
                'username': username,
            }
    
    return {
        'success': False,
        'error': 'Unknown social media platform',
        'url': url,
    }


def generate_case_report(case):
    """Generate a text report for a case"""
    report = f"""
CYBERCRIME INVESTIGATION REPORT
================================

Case Number: {case.case_number}
Report ID: {case.crime_report.report_id}
Status: {case.get_status_display()}

CRIME DETAILS
-------------
Type: {case.crime_report.get_crime_type_display()}
Title: {case.crime_report.title}
Description: {case.crime_report.description}
Incident Date: {case.crime_report.incident_date.strftime('%Y-%m-%d %H:%M')}
Location: {case.crime_report.location or 'Not specified'}

REPORTER INFORMATION
--------------------
Name: {case.crime_report.reporter.get_full_name() or case.crime_report.reporter.username}
Email: {case.crime_report.reporter.email}

SUSPECT INFORMATION
-------------------
Email: {case.crime_report.suspect_email or 'Not provided'}
Phone: {case.crime_report.suspect_phone or 'Not provided'}
IP Address: {case.crime_report.suspect_ip or 'Not provided'}
Social Media: {case.crime_report.suspect_social_media or 'Not provided'}
Website: {case.crime_report.suspect_website or 'Not provided'}

INVESTIGATION
-------------
Assigned To: {case.assigned_to.get_full_name() if case.assigned_to else 'Unassigned'}
Opened: {case.opened_at.strftime('%Y-%m-%d %H:%M')}
Closed: {case.closed_at.strftime('%Y-%m-%d %H:%M') if case.closed_at else 'Open'}

Investigation Notes:
{case.investigation_notes or 'No notes'}

Findings:
{case.findings or 'No findings recorded'}

Resolution:
{case.resolution_details or 'Not resolved'}

EVIDENCE
--------
Total Evidence Items: {case.evidence.count()}

"""
    
    for evidence in case.evidence.all():
        report += f"- {evidence.title} ({evidence.get_evidence_type_display()})\n"
    
    report += f"\n\nReport Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
    
    return report


def get_crime_statistics():
    """Get statistics for dashboard"""
    from .models import CrimeReport, Case, Suspect
    from django.db.models import Count, Q
    from datetime import timedelta
    from django.utils import timezone
    
    now = timezone.now()
    last_30_days = now - timedelta(days=30)
    
    stats = {
        'total_reports': CrimeReport.objects.count(),
        'total_cases': Case.objects.count(),
        'total_suspects': Suspect.objects.filter(is_active=True).count(),
        'open_cases': Case.objects.filter(status__in=['open', 'investigating']).count(),
        'resolved_cases': Case.objects.filter(status='resolved').count(),
        'recent_reports': CrimeReport.objects.filter(created_at__gte=last_30_days).count(),
        
        # Crime type distribution
        'crime_types': list(CrimeReport.objects.values('crime_type').annotate(
            count=Count('id')
        ).order_by('-count')),
        
        # Priority distribution
        'priorities': list(CrimeReport.objects.values('priority').annotate(
            count=Count('id')
        ).order_by('-count')),
        
        # Status distribution
        'statuses': list(CrimeReport.objects.values('status').annotate(
            count=Count('id')
        ).order_by('-count')),
        
        # Monthly trend (last 6 months)
        'monthly_trend': [],
    }
    
    # Calculate monthly trend
    for i in range(5, -1, -1):
        month_start = now - timedelta(days=30 * i)
        month_end = now - timedelta(days=30 * (i - 1)) if i > 0 else now
        count = CrimeReport.objects.filter(
            created_at__gte=month_start,
            created_at__lt=month_end
        ).count()
        stats['monthly_trend'].append({
            'month': month_start.strftime('%b %Y'),
            'count': count
        })
    
    return stats
