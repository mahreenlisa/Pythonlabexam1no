from django.contrib import admin
from django.db.models import Count
from django.forms.models import BaseInlineFormSet
from django.core.exceptions import ValidationError

from .models import Student, Instructor, Course, Enrollment


class EnrollmentInlineFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        seen = set()
        for form in self.forms:
            if not hasattr(form, 'cleaned_data'):
                continue
            data = form.cleaned_data
            if not data or data.get('DELETE', False):
                continue
            student = data.get('student')
            if student is None:
                continue
            if student.pk in seen:
                raise ValidationError("A student appears more than once in the inline entries.")
            seen.add(student.pk)


class EnrollmentInline(admin.TabularInline):
    model = Enrollment
    extra = 1
    fields = ('student', 'enrollment_date', 'grade')
    formset = EnrollmentInlineFormSet


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('course_code', 'title', 'credits', 'instructor', 'enrolled_count')
    search_fields = ('course_code', 'title', 'instructor__name')
    list_select_related = ('instructor',)
    inlines = [EnrollmentInline]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(enrolled_count=Count('enrollments'))

    def enrolled_count(self, obj):
        return getattr(obj, 'enrolled_count', obj.enrollments.count())
    enrolled_count.short_description = 'Enrolled Students'
    enrolled_count.admin_order_field = 'enrolled_count'


@admin.register(Instructor)
class InstructorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'num_courses')
    search_fields = ('name', 'email', 'department')

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.annotate(num_courses=Count('courses'))

    def num_courses(self, obj):
        return getattr(obj, 'num_courses', 0)
    num_courses.short_description = 'Courses Taught'
    num_courses.admin_order_field = 'num_courses'


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'department', 'enrollment_date')
    search_fields = ('name',)
    list_filter = ('department',)


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ('student', 'course', 'enrollment_date', 'grade')
    search_fields = ('student__name', 'course__title', 'course__course_code')
    list_filter = ('enrollment_date', 'grade')
