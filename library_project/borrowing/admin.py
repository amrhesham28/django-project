from django.contrib import admin
from .models import Borrow


@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['student', 'book', 'borrow_date', 'due_date', 'return_date', 'status']
    list_filter = ['status', 'borrow_date']
    search_fields = ['student__username', 'book__title']
    list_per_page = 25
    readonly_fields = ['borrow_date']
