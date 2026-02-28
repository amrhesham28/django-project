from django.contrib import admin
from .models import VisitLog


@admin.register(VisitLog)
class VisitLogAdmin(admin.ModelAdmin):
    list_display = ['ip_address', 'path', 'timestamp']
    list_filter = ['timestamp']
    search_fields = ['ip_address', 'path']
    list_per_page = 50
    readonly_fields = ['ip_address', 'path', 'timestamp', 'user_agent']
