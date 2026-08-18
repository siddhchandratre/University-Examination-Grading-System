from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import AssignmentForm, DepartmentForm, ProfessorForm, SemesterForm, SubjectForm
from .models import Department, Professor, Semester, Subject

PAGE_SIZE = 8

RECENT_UPDATES = [
    {'text': 'New subject "Cloud Computing" added to CSE – Semester 6', 'time': '2 hours ago', 'kind': 'add'},
    {'text': 'Dr. Vikram Deshmukh assigned to ECE Semester 5 – VLSI Design', 'time': '5 hours ago', 'kind': 'assign'},
    {'text': 'Information Technology department marked Active for 2025–26', 'time': 'Yesterday', 'kind': 'status'},
    {'text': 'Semester 7 (Mechanical Engineering) subject list finalised', 'time': '2 days ago', 'kind': 'add'},
    {'text': 'Employee record updated for Dr. Kavita Iyer (EEE-EMP-011)', 'time': '3 days ago', 'kind': 'edit'},
]


# --------------------------------------------------------------------------
# Dashboard
# --------------------------------------------------------------------------

def dashboard(request):
    context = {
        'department_count': Department.objects.count(),
        'semester_count': Semester.objects.count(),
        'subject_count': Subject.objects.count(),
        'professor_count': Professor.objects.count(),
        'academic_year': '2025–26',
        'recent_updates': RECENT_UPDATES,
    }
    return render(request, 'academics/dashboard.html', context)


# --------------------------------------------------------------------------
# Departments
# --------------------------------------------------------------------------

class DepartmentListView(ListView):
    model = Department
    template_name = 'academics/department_list.html'
    context_object_name = 'departments'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        qs = Department.objects.all()
        q = self.request.GET.get('q', '').strip()
        if q:
            qs = qs.filter(Q(code__icontains=q) | Q(name__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['q'] = self.request.GET.get('q', '')
        return ctx


class DepartmentDetailView(DetailView):
    model = Department
    template_name = 'academics/department_detail.html'
    context_object_name = 'department'


class DepartmentCreateView(CreateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'academics/department_form.html'
    success_url = reverse_lazy('academics:department_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Department "{self.object.code}" added.')
        return response


class DepartmentUpdateView(UpdateView):
    model = Department
    form_class = DepartmentForm
    template_name = 'academics/department_form.html'
    success_url = reverse_lazy('academics:department_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Department "{self.object.code}" updated.')
        return response


class DepartmentDeleteView(DeleteView):
    model = Department
    template_name = 'academics/department_confirm_delete.html'
    success_url = reverse_lazy('academics:department_list')

    def form_valid(self, form):
        messages.success(self.request, f'Department "{self.object.code}" deleted.')
        return super().form_valid(form)


# --------------------------------------------------------------------------
# Semesters
# --------------------------------------------------------------------------

class SemesterListView(ListView):
    model = Semester
    template_name = 'academics/semester_list.html'
    context_object_name = 'semesters'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        qs = Semester.objects.select_related('department').all()
        dept = self.request.GET.get('department', '')
        year = self.request.GET.get('year', '')
        if dept:
            qs = qs.filter(department_id=dept)
        if year:
            qs = qs.filter(academic_year=year)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['departments'] = Department.objects.all()
        ctx['years'] = Semester.objects.order_by().values_list('academic_year', flat=True).distinct()
        ctx['selected_department'] = self.request.GET.get('department', '')
        ctx['selected_year'] = self.request.GET.get('year', '')
        return ctx


class SemesterCreateView(CreateView):
    model = Semester
    form_class = SemesterForm
    template_name = 'academics/semester_form.html'
    success_url = reverse_lazy('academics:semester_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Semester {self.object.number} added.')
        return response


class SemesterUpdateView(UpdateView):
    model = Semester
    form_class = SemesterForm
    template_name = 'academics/semester_form.html'
    success_url = reverse_lazy('academics:semester_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Semester {self.object.number} updated.')
        return response


class SemesterDeleteView(DeleteView):
    model = Semester
    template_name = 'academics/semester_confirm_delete.html'
    success_url = reverse_lazy('academics:semester_list')

    def form_valid(self, form):
        messages.success(self.request, 'Semester deleted.')
        return super().form_valid(form)


# --------------------------------------------------------------------------
# Subjects
# --------------------------------------------------------------------------

class SubjectListView(ListView):
    model = Subject
    template_name = 'academics/subject_list.html'
    context_object_name = 'subjects'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        qs = Subject.objects.select_related('department', 'semester').prefetch_related('professors')
        q = self.request.GET.get('q', '').strip()
        dept = self.request.GET.get('department', '')
        sem = self.request.GET.get('semester', '')
        year = self.request.GET.get('year', '')
        sort = self.request.GET.get('sort', 'code')
        direction = self.request.GET.get('dir', 'asc')

        if q:
            qs = qs.filter(Q(code__icontains=q) | Q(name__icontains=q))
        if dept:
            qs = qs.filter(department_id=dept)
        if sem:
            qs = qs.filter(semester__number=sem)
        if year:
            qs = qs.filter(semester__academic_year=year)

        sort_map = {
            'code': 'code', 'name': 'name', 'credits': 'credits', 'semester': 'semester__number',
        }
        order_field = sort_map.get(sort, 'code')
        if direction == 'desc':
            order_field = f'-{order_field}'
        return qs.order_by(order_field)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['departments'] = Department.objects.all()
        ctx['years'] = Semester.objects.order_by().values_list('academic_year', flat=True).distinct()
        ctx['q'] = self.request.GET.get('q', '')
        ctx['selected_department'] = self.request.GET.get('department', '')
        ctx['selected_semester'] = self.request.GET.get('semester', '')
        ctx['selected_year'] = self.request.GET.get('year', '')
        sort = self.request.GET.get('sort', 'code')
        direction = self.request.GET.get('dir', 'asc')
        ctx['sort'] = sort
        ctx['dir'] = direction
        for col in ('code', 'name', 'semester', 'credits'):
            flip = 'desc' if (sort == col and direction == 'asc') else 'asc'
            ctx[f'dir_next_{col}'] = flip
        return ctx


class SubjectDetailView(DetailView):
    model = Subject
    template_name = 'academics/subject_detail.html'
    context_object_name = 'subject'


class SubjectCreateView(CreateView):
    model = Subject
    form_class = SubjectForm
    template_name = 'academics/subject_form.html'
    success_url = reverse_lazy('academics:subject_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Subject "{self.object.code}" added.')
        return response


class SubjectUpdateView(UpdateView):
    model = Subject
    form_class = SubjectForm
    template_name = 'academics/subject_form.html'
    success_url = reverse_lazy('academics:subject_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Subject "{self.object.code}" updated.')
        return response


class SubjectDeleteView(DeleteView):
    model = Subject
    template_name = 'academics/subject_confirm_delete.html'
    success_url = reverse_lazy('academics:subject_list')

    def form_valid(self, form):
        messages.success(self.request, f'Subject "{self.object.code}" deleted.')
        return super().form_valid(form)


# --------------------------------------------------------------------------
# Professors
# --------------------------------------------------------------------------

class ProfessorListView(ListView):
    model = Professor
    template_name = 'academics/professor_list.html'
    context_object_name = 'professors'
    paginate_by = PAGE_SIZE

    def get_queryset(self):
        qs = Professor.objects.select_related('department').all()
        q = self.request.GET.get('q', '').strip()
        dept = self.request.GET.get('department', '')
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(employee_id__icontains=q) | Q(email__icontains=q))
        if dept:
            qs = qs.filter(department_id=dept)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['departments'] = Department.objects.all()
        ctx['q'] = self.request.GET.get('q', '')
        ctx['selected_department'] = self.request.GET.get('department', '')
        return ctx


class ProfessorDetailView(DetailView):
    model = Professor
    template_name = 'academics/professor_detail.html'
    context_object_name = 'professor'


class ProfessorCreateView(CreateView):
    model = Professor
    form_class = ProfessorForm
    template_name = 'academics/professor_form.html'
    success_url = reverse_lazy('academics:professor_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Professor "{self.object.name}" added.')
        return response


class ProfessorUpdateView(UpdateView):
    model = Professor
    form_class = ProfessorForm
    template_name = 'academics/professor_form.html'
    success_url = reverse_lazy('academics:professor_list')

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'Professor "{self.object.name}" updated.')
        return response


class ProfessorDeleteView(DeleteView):
    model = Professor
    template_name = 'academics/professor_confirm_delete.html'
    success_url = reverse_lazy('academics:professor_list')

    def form_valid(self, form):
        messages.success(self.request, f'Professor "{self.object.name}" deleted.')
        return super().form_valid(form)


# --------------------------------------------------------------------------
# Professor – Subject assignment
# --------------------------------------------------------------------------

def assignment_list(request):
    if request.method == 'POST':
        form = AssignmentForm(request.POST)
        if form.is_valid():
            subject = form.cleaned_data['subject']
            professor = form.cleaned_data['professor']
            if subject.professors.filter(pk=professor.pk).exists():
                messages.error(request, 'This professor is already assigned to the selected subject.')
            else:
                subject.professors.add(professor)
                messages.success(request, f'{professor.name} assigned to {subject.code} – {subject.name}.')
            return redirect('academics:assignment_list')
    else:
        form = AssignmentForm()

    q = request.GET.get('q', '').strip()
    rows = []
    for subject in Subject.objects.select_related('department', 'semester').prefetch_related('professors'):
        for professor in subject.professors.all():
            rows.append({'subject': subject, 'professor': professor})

    if q:
        ql = q.lower()
        rows = [r for r in rows if ql in (r['subject'].code + r['subject'].name + r['professor'].name).lower()]

    context = {
        'form': form,
        'rows': rows[:40],
        'total_rows': len(rows),
        'q': q,
    }
    return render(request, 'academics/assignment_list.html', context)


def unassign(request, subject_id, professor_id):
    subject = get_object_or_404(Subject, pk=subject_id)
    professor = get_object_or_404(Professor, pk=professor_id)
    if request.method == 'POST':
        subject.professors.remove(professor)
        messages.success(request, f'{professor.name} unassigned from {subject.code}.')
    return redirect('academics:assignment_list')


# --------------------------------------------------------------------------
# Settings & coming-soon placeholders
# --------------------------------------------------------------------------

def settings_view(request):
    if request.method == 'POST':
        messages.success(request, 'Settings saved.')
        return redirect('academics:settings')
    return render(request, 'academics/settings.html')


def coming_soon(request, title):
    return render(request, 'academics/coming_soon.html', {'title': title})
