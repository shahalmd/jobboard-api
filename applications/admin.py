from django.contrib import admin
from .models import Application, Interview


class InterviewInline(admin.TabularInline):
    model  = Interview
    extra  = 0


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display   = ['applicant', 'job', 'status', 'applied_at']
    list_filter    = ['status']
    search_fields  = ['applicant__email', 'job__title']
    list_editable  = ['status']
    readonly_fields= ['applied_at', 'updated_at']
    inlines        = [InterviewInline]


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['application', 'scheduled_at', 'mode']
