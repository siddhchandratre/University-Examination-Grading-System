from django import forms
from .models import Department, Semester, Professor, Subject


def _text(attrs=None, placeholder=''):
    base = {'class': 'field-input', 'placeholder': placeholder}
    if attrs:
        base.update(attrs)
    return forms.TextInput(attrs=base)


def _select(attrs=None):
    base = {'class': 'field-select'}
    if attrs:
        base.update(attrs)
    return forms.Select(attrs=base)


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['code', 'name', 'established_year', 'status']
        widgets = {
            'code': _text(placeholder='e.g. CSE'),
            'name': _text(placeholder='e.g. Computer Science & Engineering'),
            'established_year': forms.NumberInput(attrs={'class': 'field-input', 'placeholder': 'e.g. 2004'}),
            'status': _select(),
        }

    def clean_code(self):
        return self.cleaned_data['code'].upper().strip()


class SemesterForm(forms.ModelForm):
    class Meta:
        model = Semester
        fields = ['department', 'number', 'academic_year', 'status']
        widgets = {
            'department': _select(),
            'number': _select(),
            'academic_year': _text(placeholder='e.g. 2025–26'),
            'status': _select(),
        }


class ProfessorForm(forms.ModelForm):
    class Meta:
        model = Professor
        fields = ['name', 'employee_id', 'email', 'department', 'designation', 'status']
        widgets = {
            'name': _text(placeholder='e.g. Dr. Aditi Sharma'),
            'employee_id': _text(placeholder='e.g. CSE-EMP-014'),
            'email': forms.EmailInput(attrs={'class': 'field-input', 'placeholder': 'name@university.edu.in'}),
            'department': _select(),
            'designation': _select(),
            'status': _select(),
        }

    def clean_employee_id(self):
        return self.cleaned_data['employee_id'].upper().strip()


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['code', 'name', 'department', 'semester', 'credits', 'status']
        widgets = {
            'code': _text(placeholder='e.g. CSE301'),
            'name': _text(placeholder='e.g. Database Management Systems'),
            'department': _select(),
            'semester': _select(),
            'credits': _select(),
            'status': _select(),
        }

    def clean_code(self):
        return self.cleaned_data['code'].upper().strip()


class AssignmentForm(forms.Form):
    department = forms.ModelChoiceField(
        queryset=Department.objects.all(), required=False, widget=_select(),
        empty_label='All departments')
    semester = forms.ModelChoiceField(
        queryset=Semester.objects.all(), widget=_select(), empty_label='Select semester…')
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(), widget=_select(), empty_label='Select subject…')
    professor = forms.ModelChoiceField(
        queryset=Professor.objects.all(), widget=_select(), empty_label='Select professor…')
