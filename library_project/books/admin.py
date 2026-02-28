from django.contrib import admin
from .models import Book, Author, Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'icon']
    search_fields = ['name']
    list_per_page = 25


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']
    list_per_page = 25


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'publication_year', 'total_copies', 'available_copies', 'created_at']
    list_filter = ['category', 'language', 'publication_year']
    search_fields = ['title', 'author__name']
    list_per_page = 25
    readonly_fields = ['created_at']
