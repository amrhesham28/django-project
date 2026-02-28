from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import timedelta
from books.models import Book
from .models import Borrow


@login_required
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    # Check available copies
    if book.available_copies <= 0:
        messages.error(request, 'This book is not available for borrowing.')
        return redirect('book_detail', book_id=book.id)

    # Check if already borrowed
    if Borrow.objects.filter(student=request.user, book=book, return_date__isnull=True).exists():
        messages.warning(request, 'You already have this book borrowed.')
        return redirect('book_detail', book_id=book.id)

    # Check borrow limit (max 5)
    active_borrows = Borrow.objects.filter(student=request.user, return_date__isnull=True).count()
    if active_borrows >= 5:
        messages.error(request, 'You have reached the maximum borrowing limit (5 books).')
        return redirect('book_detail', book_id=book.id)

    # Create borrow
    Borrow.objects.create(
        student=request.user,
        book=book,
        due_date=timezone.now() + timedelta(days=14),
    )
    book.available_copies -= 1
    book.save()

    messages.success(request, f'You have successfully borrowed "{book.title}".')
    return redirect('my_books')


@login_required
def return_book(request, borrow_id):
    borrow = get_object_or_404(Borrow, id=borrow_id, student=request.user)

    if borrow.return_date:
        messages.warning(request, 'This book has already been returned.')
        return redirect('my_books')

    borrow.return_date = timezone.now()
    borrow.status = 'late' if borrow.is_overdue else 'on_time'
    borrow.save()

    borrow.book.available_copies += 1
    borrow.book.save()

    messages.success(request, f'You have returned "{borrow.book.title}".')
    return redirect('my_books')


@login_required
def my_books(request):
    active_borrows = Borrow.objects.filter(
        student=request.user, return_date__isnull=True
    ).select_related('book', 'book__author')

    history = Borrow.objects.filter(
        student=request.user, return_date__isnull=False
    ).select_related('book', 'book__author').order_by('-return_date')

    return render(request, 'borrowing/my_books.html', {
        'active_borrows': active_borrows,
        'history': history,
    })
