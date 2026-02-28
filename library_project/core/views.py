from django.shortcuts import render
from django.db.models import Avg, Count
from books.models import Book, Author, Category
from django.contrib.auth import get_user_model

User = get_user_model()


def home(request):
    newest_books = Book.objects.select_related('author', 'category').annotate(
        avg_rating=Avg('reviews__rating')
    ).order_by('-created_at')[:6]

    top_rated_books = Book.objects.select_related('author', 'category').annotate(
        avg_rating=Avg('reviews__rating')
    ).filter(avg_rating__isnull=False).order_by('-avg_rating')[:3]

    total_books = Book.objects.count()
    total_authors = Author.objects.count()
    total_categories = Category.objects.count()
    total_students = User.objects.filter(role='student').count()

    return render(request, 'core/home.html', {
        'newest_books': newest_books,
        'top_rated_books': top_rated_books,
        'total_books': total_books,
        'total_authors': total_authors,
        'total_categories': total_categories,
        'total_students': total_students,
    })
