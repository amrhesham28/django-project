from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.db.models import Q, Avg, Count
from .models import Book, Category, Author
from reviews.models import Review


def book_list(request):
    books = Book.objects.select_related('author', 'category').all()

    # Search
    search = request.GET.get('search', '')
    if search:
        books = books.filter(
            Q(title__icontains=search) | Q(author__name__icontains=search)
        )

    # Category filter
    category_id = request.GET.get('category', '')
    if category_id:
        books = books.filter(category_id=category_id)

    # Sorting
    sort = request.GET.get('sort', 'newest')
    if sort == 'oldest':
        books = books.order_by('created_at')
    elif sort == 'rating':
        books = books.annotate(avg_rating=Avg(
            'reviews__rating')).order_by('-avg_rating')
    else:
        books = books.order_by('-created_at')

    paginator = Paginator(books, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.all()

    return render(request, 'books/book_list.html', {
        'page_obj': page_obj,
        'categories': categories,
        'search': search,
        'category_id': category_id,
        'sort': sort,
    })


def book_detail(request, book_id):
    book = get_object_or_404(
        Book.objects.select_related('author', 'category'),
        id=book_id
    )
    reviews = book.reviews.select_related('student').order_by('-created_at')
    avg_rating = reviews.aggregate(avg=Avg('rating'))['avg']
    if avg_rating is not None:
        avg_rating = round(avg_rating, 1)

    # Check if current user has already borrowed this book
    has_active_borrow = False
    has_borrowed_before = False
    has_reviewed = False

    if request.user.is_authenticated:
        from borrowing.models import Borrow
        has_active_borrow = Borrow.objects.filter(
            student=request.user, book=book, return_date__isnull=True
        ).exists()
        has_borrowed_before = Borrow.objects.filter(
            student=request.user, book=book
        ).exists()
        has_reviewed = book.reviews.filter(student=request.user).exists()

    return render(request, 'books/book_detail.html', {
        'book': book,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'has_active_borrow': has_active_borrow,
        'has_borrowed_before': has_borrowed_before,
        'has_reviewed': has_reviewed,
    })


def category_list(request):
    categories = Category.objects.annotate(book_count=Count('books'))
    return render(request, 'books/category_list.html', {'categories': categories})


def author_list(request):
    authors = Author.objects.annotate(book_count=Count('books'))
    return render(request, 'books/author_list.html', {'authors': authors})
