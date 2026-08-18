from django.db import models
from django.urls import reverse

ACTIVE_INACTIVE = [
    ('Active', 'Active'),
    ('Inactive', 'Inactive'),
]

SEMESTER_STATUS = [
    ('Active', 'Active'),
    ('Upcoming', 'Upcoming'),
    ('Inactive', 'Inactive'),
]

DESIGNATIONS = [
    ('Assistant Professor', 'Assistant Professor'),
    ('Associate Professor', 'Associate Professor'),
    ('Professor', 'Professor'),
]


class Department(models.Model):
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=150)
    established_year = models.PositiveIntegerField()
    status = models.CharField(max_length=10, choices=ACTIVE_INACTIVE, default='Active')

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} — {self.name}"

    def get_absolute_url(self):
        return reverse('academics:department_detail', args=[self.pk])

    @property
    def semester_count(self):
        return self.semesters.count()

    @property
    def subject_count(self):
        return Subject.objects.filter(department=self).count()

    @property
    def professor_count(self):
        return self.professors.count()


class Semester(models.Model):
    department = models.ForeignKey(Department, related_name='semesters', on_delete=models.CASCADE)
    number = models.PositiveSmallIntegerField(choices=[(i, f'Semester {i}') for i in range(1, 9)])
    academic_year = models.CharField(max_length=20, default='2025–26')
    status = models.CharField(max_length=10, choices=SEMESTER_STATUS, default='Active')

    class Meta:
        ordering = ['department__code', 'number']
        unique_together = ('department', 'number', 'academic_year')

    def __str__(self):
        return f"{self.department.code} · Semester {self.number} ({self.academic_year})"

    def get_absolute_url(self):
        return reverse('academics:semester_list')

    @property
    def subject_count(self):
        return self.subjects.count()


class Professor(models.Model):
    name = models.CharField(max_length=150)
    employee_id = models.CharField('Employee ID', max_length=30, unique=True)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, related_name='professors', on_delete=models.CASCADE)
    designation = models.CharField(max_length=30, choices=DESIGNATIONS, default='Assistant Professor')
    status = models.CharField(max_length=10, choices=ACTIVE_INACTIVE, default='Active')

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('academics:professor_detail', args=[self.pk])

    @property
    def subject_count(self):
        return self.subjects.count()

    @property
    def initials(self):
        parts = self.name.replace('Dr. ', '').split()
        return ''.join(p[0] for p in parts[:2]).upper()


class Subject(models.Model):
    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=150)
    department = models.ForeignKey(Department, related_name='subjects', on_delete=models.CASCADE)
    semester = models.ForeignKey(Semester, related_name='subjects', on_delete=models.CASCADE)
    credits = models.PositiveSmallIntegerField(default=3)
    status = models.CharField(max_length=10, choices=ACTIVE_INACTIVE, default='Active')
    professors = models.ManyToManyField(Professor, related_name='subjects', blank=True)

    class Meta:
        ordering = ['code']

    def __str__(self):
        return f"{self.code} — {self.name}"

    def get_absolute_url(self):
        return reverse('academics:subject_detail', args=[self.pk])
