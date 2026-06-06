from django.contrib import admin
from .models import Job, Category, SavedJob


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display  = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display   = ['title', 'employer', 'job_type', 'experience', 'location', 'status', 'posted_at', 'views']
    list_filter    = ['job_type', 'experience', 'status', 'is_remote', 'category']
    search_fields  = ['title', 'employer__email', 'location', 'skills_required']
    readonly_fields= ['views', 'posted_at', 'updated_at']
    list_editable  = ['status']
    date_hierarchy = 'posted_at'

    fieldsets = (
        ('Basic',        {'fields': ('title', 'employer', 'category', 'status')}),
        ('Description',  {'fields': ('description', 'requirements', 'responsibilities')}),
        ('Details',      {'fields': ('job_type', 'experience', 'location', 'is_remote', 'skills_required', 'vacancies', 'deadline')}),
        ('Salary',       {'fields': ('salary_min', 'salary_max', 'salary_currency')}),
        ('Meta',         {'fields': ('views', 'posted_at', 'updated_at')}),
    )


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ['user', 'job', 'saved_at']
