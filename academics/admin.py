from django.contrib import admin
from .models import Department, Semester, Professor, Subject


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'established_year', 'status', 'semester_count', 'subject_count', 'professor_count')
    search_fields = ('code', 'name')
    list_filter = ('status',)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('department', 'number', 'academic_year', 'status', 'subject_count')
    list_filter = ('department', 'academic_year', 'status')


@admin.register(Professor)
class ProfessorAdmin(admin.ModelAdmin):
    list_display = ('name', 'employee_id', 'email', 'department', 'designation', 'status')
    search_fields = ('name', 'employee_id', 'email')
    list_filter = ('department', 'designation', 'status')


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'semester', 'credits', 'status')
    search_fields = ('code', 'name')
    list_filter = ('department', 'semester__number', 'status')
    filter_horizontal = ('professors',)
