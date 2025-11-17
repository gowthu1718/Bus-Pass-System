from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Crime Reports
    path('report/', views.report_crime, name='report_crime'),
    path('reports/', views.report_list, name='report_list'),
    path('reports/<str:report_id>/', views.report_detail, name='report_detail'),
    
    # Cases
    path('cases/', views.case_list, name='case_list'),
    path('cases/<str:case_number>/', views.case_detail, name='case_detail'),
    path('cases/<str:case_number>/update/', views.update_case, name='update_case'),
    path('cases/<str:case_number>/evidence/add/', views.add_evidence, name='add_evidence'),
    path('cases/<str:case_number>/suspect/add/', views.add_suspect, name='add_suspect_to_case'),
    path('cases/<str:case_number>/lookup/', views.online_lookup, name='online_lookup_case'),
    path('cases/<str:case_number>/export/', views.export_case_report, name='export_case_report'),
    path('reports/<str:report_id>/create-case/', views.create_case, name='create_case'),
    
    # Suspects
    path('suspects/', views.suspect_list, name='suspect_list'),
    path('suspects/<int:suspect_id>/', views.suspect_detail, name='suspect_detail'),
    path('suspects/add/', views.add_suspect, name='add_suspect'),
    
    # Online Lookup
    path('lookup/', views.online_lookup, name='online_lookup'),
    
    # Analytics
    path('analytics/', views.analytics, name='analytics'),
]
