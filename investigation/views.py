from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.core.paginator import Paginator
from django.utils import timezone

from .models import (
    CrimeReport, Case, Suspect, Evidence, 
    CaseActivity, OnlineIdentityLookup, UserProfile
)
from .forms import (
    UserRegistrationForm, CrimeReportForm, CaseUpdateForm,
    SuspectForm, EvidenceForm, OnlineIdentityLookupForm,
    CrimeReportSearchForm
)
from .utils import (
    lookup_ip_address, validate_email, lookup_domain,
    validate_phone, extract_social_media_info,
    generate_case_report, get_crime_statistics
)


def home(request):
    """Home page"""
    return render(request, 'home.html')


def register(request):
    """User registration"""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Cybercrime Investigation System.')
            return redirect('dashboard')
    else:
        form = UserRegistrationForm()
    return render(request, 'registration/register.html', {'form': form})


def user_login(request):
    """User login"""
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'registration/login.html')


@login_required
def user_logout(request):
    """User logout"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def dashboard(request):
    """Main dashboard"""
    user_profile = request.user.profile
    
    # Get statistics
    stats = get_crime_statistics()
    
    # Get user-specific data
    if user_profile.role == 'reporter':
        my_reports = CrimeReport.objects.filter(reporter=request.user)[:5]
        context = {
            'stats': stats,
            'my_reports': my_reports,
            'user_profile': user_profile,
        }
    elif user_profile.role == 'investigator':
        my_cases = Case.objects.filter(assigned_to=request.user)[:5]
        pending_cases = Case.objects.filter(status='open', assigned_to__isnull=True)[:5]
        context = {
            'stats': stats,
            'my_cases': my_cases,
            'pending_cases': pending_cases,
            'user_profile': user_profile,
        }
    else:  # admin
        recent_reports = CrimeReport.objects.all()[:5]
        recent_cases = Case.objects.all()[:5]
        context = {
            'stats': stats,
            'recent_reports': recent_reports,
            'recent_cases': recent_cases,
            'user_profile': user_profile,
        }
    
    return render(request, 'dashboard.html', context)


@login_required
def report_crime(request):
    """Report a new crime"""
    if request.method == 'POST':
        form = CrimeReportForm(request.POST)
        if form.is_valid():
            crime_report = form.save(commit=False)
            crime_report.reporter = request.user
            crime_report.save()
            
            messages.success(request, f'Crime report {crime_report.report_id} submitted successfully!')
            return redirect('report_detail', report_id=crime_report.report_id)
    else:
        form = CrimeReportForm()
    
    return render(request, 'report_crime.html', {'form': form})


@login_required
def report_list(request):
    """List all crime reports with search and filter"""
    form = CrimeReportSearchForm(request.GET)
    reports = CrimeReport.objects.all()
    
    # Apply filters
    if form.is_valid():
        search_query = form.cleaned_data.get('search_query')
        crime_type = form.cleaned_data.get('crime_type')
        status = form.cleaned_data.get('status')
        priority = form.cleaned_data.get('priority')
        
        if search_query:
            reports = reports.filter(
                Q(report_id__icontains=search_query) |
                Q(title__icontains=search_query) |
                Q(description__icontains=search_query)
            )
        
        if crime_type:
            reports = reports.filter(crime_type=crime_type)
        
        if status:
            reports = reports.filter(status=status)
        
        if priority:
            reports = reports.filter(priority=priority)
    
    # Pagination
    paginator = Paginator(reports, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'report_list.html', {
        'form': form,
        'page_obj': page_obj,
    })


@login_required
def report_detail(request, report_id):
    """View crime report details"""
    report = get_object_or_404(CrimeReport, report_id=report_id)
    
    # Check if case exists
    try:
        case = report.case
    except Case.DoesNotExist:
        case = None
    
    return render(request, 'report_detail.html', {
        'report': report,
        'case': case,
    })


@login_required
def case_list(request):
    """List all investigation cases"""
    user_profile = request.user.profile
    
    if user_profile.role == 'investigator':
        cases = Case.objects.filter(assigned_to=request.user)
    else:
        cases = Case.objects.all()
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter:
        cases = cases.filter(status=status_filter)
    
    # Pagination
    paginator = Paginator(cases, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'case_list.html', {
        'page_obj': page_obj,
        'status_filter': status_filter,
    })


@login_required
def case_detail(request, case_number):
    """View case details"""
    case = get_object_or_404(Case, case_number=case_number)
    evidence_list = case.evidence.all()
    activities = case.activities.all()[:10]
    suspects = case.suspects.all()
    lookups = case.lookups.all()[:5]
    
    return render(request, 'case_detail.html', {
        'case': case,
        'evidence_list': evidence_list,
        'activities': activities,
        'suspects': suspects,
        'lookups': lookups,
    })


@login_required
def create_case(request, report_id):
    """Create a case from a crime report"""
    report = get_object_or_404(CrimeReport, report_id=report_id)
    
    # Check if case already exists
    if hasattr(report, 'case'):
        messages.warning(request, 'A case already exists for this report.')
        return redirect('case_detail', case_number=report.case.case_number)
    
    # Create case
    case = Case.objects.create(
        crime_report=report,
        status='open'
    )
    
    # Update report status
    report.status = 'under_review'
    report.save()
    
    # Log activity
    CaseActivity.objects.create(
        case=case,
        user=request.user,
        activity_type='case_created',
        description=f'Case created from report {report.report_id}'
    )
    
    messages.success(request, f'Case {case.case_number} created successfully!')
    return redirect('case_detail', case_number=case.case_number)


@login_required
def update_case(request, case_number):
    """Update case information"""
    case = get_object_or_404(Case, case_number=case_number)
    
    if request.method == 'POST':
        form = CaseUpdateForm(request.POST, instance=case)
        if form.is_valid():
            updated_case = form.save()
            
            # Log activity
            CaseActivity.objects.create(
                case=case,
                user=request.user,
                activity_type='case_updated',
                description='Case information updated'
            )
            
            messages.success(request, 'Case updated successfully!')
            return redirect('case_detail', case_number=case.case_number)
    else:
        form = CaseUpdateForm(instance=case)
    
    return render(request, 'case_update.html', {
        'form': form,
        'case': case,
    })


@login_required
def add_evidence(request, case_number):
    """Add evidence to a case"""
    case = get_object_or_404(Case, case_number=case_number)
    
    if request.method == 'POST':
        form = EvidenceForm(request.POST, request.FILES)
        if form.is_valid():
            evidence = form.save(commit=False)
            evidence.case = case
            evidence.uploaded_by = request.user
            evidence.save()
            
            # Log activity
            CaseActivity.objects.create(
                case=case,
                user=request.user,
                activity_type='evidence_added',
                description=f'Evidence added: {evidence.title}'
            )
            
            messages.success(request, 'Evidence added successfully!')
            return redirect('case_detail', case_number=case.case_number)
    else:
        form = EvidenceForm()
    
    return render(request, 'add_evidence.html', {
        'form': form,
        'case': case,
    })


@login_required
def suspect_list(request):
    """List all suspects"""
    suspects = Suspect.objects.filter(is_active=True)
    
    # Search
    search_query = request.GET.get('search')
    if search_query:
        suspects = suspects.filter(
            Q(name__icontains=search_query) |
            Q(alias__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(suspects, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'suspect_list.html', {
        'page_obj': page_obj,
        'search_query': search_query,
    })


@login_required
def suspect_detail(request, suspect_id):
    """View suspect details"""
    suspect = get_object_or_404(Suspect, id=suspect_id)
    related_cases = suspect.cases.all()
    
    return render(request, 'suspect_detail.html', {
        'suspect': suspect,
        'related_cases': related_cases,
    })


@login_required
def add_suspect(request, case_number=None):
    """Add a new suspect"""
    case = None
    if case_number:
        case = get_object_or_404(Case, case_number=case_number)
    
    if request.method == 'POST':
        form = SuspectForm(request.POST, request.FILES)
        if form.is_valid():
            suspect = form.save()
            
            if case:
                suspect.cases.add(case)
                CaseActivity.objects.create(
                    case=case,
                    user=request.user,
                    activity_type='suspect_added',
                    description=f'Suspect added: {suspect.alias}'
                )
                messages.success(request, 'Suspect added to case successfully!')
                return redirect('case_detail', case_number=case.case_number)
            else:
                messages.success(request, 'Suspect added successfully!')
                return redirect('suspect_detail', suspect_id=suspect.id)
    else:
        form = SuspectForm()
    
    return render(request, 'add_suspect.html', {
        'form': form,
        'case': case,
    })


@login_required
def online_lookup(request, case_number=None):
    """Perform online identity lookup"""
    case = None
    if case_number:
        case = get_object_or_404(Case, case_number=case_number)
    
    result = None
    
    if request.method == 'POST':
        form = OnlineIdentityLookupForm(request.POST)
        if form.is_valid():
            lookup_type = form.cleaned_data['lookup_type']
            query = form.cleaned_data['query']
            
            # Perform lookup based on type
            if lookup_type == 'ip':
                result = lookup_ip_address(query)
            elif lookup_type == 'email':
                result = validate_email(query)
            elif lookup_type == 'domain':
                result = lookup_domain(query)
            elif lookup_type == 'phone':
                result = validate_phone(query)
            
            # Save lookup history
            lookup_record = OnlineIdentityLookup.objects.create(
                case=case,
                lookup_type=lookup_type,
                query=query,
                results=str(result),
                performed_by=request.user
            )
            
            if case:
                CaseActivity.objects.create(
                    case=case,
                    user=request.user,
                    activity_type='online_lookup',
                    description=f'{lookup_type.upper()} lookup performed: {query}'
                )
    else:
        form = OnlineIdentityLookupForm()
    
    return render(request, 'online_lookup.html', {
        'form': form,
        'case': case,
        'result': result,
    })


@login_required
def analytics(request):
    """Analytics dashboard"""
    stats = get_crime_statistics()
    
    return render(request, 'analytics.html', {
        'stats': stats,
    })


@login_required
def export_case_report(request, case_number):
    """Export case report as text file"""
    case = get_object_or_404(Case, case_number=case_number)
    
    report_text = generate_case_report(case)
    
    response = HttpResponse(report_text, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="case_{case.case_number}_report.txt"'
    
    return response
