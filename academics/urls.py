from django.urls import path
from . import views

app_name = 'academics'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    # Departments
    path('departments/', views.DepartmentListView.as_view(), name='department_list'),
    path('departments/add/', views.DepartmentCreateView.as_view(), name='department_add'),
    path('departments/<int:pk>/', views.DepartmentDetailView.as_view(), name='department_detail'),
    path('departments/<int:pk>/edit/', views.DepartmentUpdateView.as_view(), name='department_edit'),
    path('departments/<int:pk>/delete/', views.DepartmentDeleteView.as_view(), name='department_delete'),

    # Semesters
    path('semesters/', views.SemesterListView.as_view(), name='semester_list'),
    path('semesters/add/', views.SemesterCreateView.as_view(), name='semester_add'),
    path('semesters/<int:pk>/edit/', views.SemesterUpdateView.as_view(), name='semester_edit'),
    path('semesters/<int:pk>/delete/', views.SemesterDeleteView.as_view(), name='semester_delete'),

    # Subjects
    path('subjects/', views.SubjectListView.as_view(), name='subject_list'),
    path('subjects/add/', views.SubjectCreateView.as_view(), name='subject_add'),
    path('subjects/<int:pk>/', views.SubjectDetailView.as_view(), name='subject_detail'),
    path('subjects/<int:pk>/edit/', views.SubjectUpdateView.as_view(), name='subject_edit'),
    path('subjects/<int:pk>/delete/', views.SubjectDeleteView.as_view(), name='subject_delete'),

    # Professors
    path('professors/', views.ProfessorListView.as_view(), name='professor_list'),
    path('professors/add/', views.ProfessorCreateView.as_view(), name='professor_add'),
    path('professors/<int:pk>/', views.ProfessorDetailView.as_view(), name='professor_detail'),
    path('professors/<int:pk>/edit/', views.ProfessorUpdateView.as_view(), name='professor_edit'),
    path('professors/<int:pk>/delete/', views.ProfessorDeleteView.as_view(), name='professor_delete'),

    # Professor <-> Subject assignment
    path('assignments/', views.assignment_list, name='assignment_list'),
    path('assignments/unassign/<int:subject_id>/<int:professor_id>/', views.unassign, name='unassign'),

    # Settings
    path('settings/', views.settings_view, name='settings'),

    # Examination / Reports — V1 placeholders (linked as disabled in the sidebar)
    path('coming-soon/<str:title>/', views.coming_soon, name='coming_soon'),
]
