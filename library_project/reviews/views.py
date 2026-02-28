from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from books.models import Book
from borrowing.models import Borrow
from .models import Review
from .forms import ReviewForm


@login_required
def add_review(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    # Must have borrowed before
    if not Borrow.objects.filter(student=request.user, book=book).exists():
        messages.error(request, 'You can only review books you have borrowed.')
        return redirect('book_detail', book_id=book.id)

    # One review per user per book
    if Review.objects.filter(student=request.user, book=book).exists():
        messages.warning(request, 'You have already reviewed this book.')
        return redirect('book_detail', book_id=book.id)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.student = request.user
            review.book = book
            review.save()
            messages.success(request, 'Review submitted successfully!')
            return redirect('book_detail', book_id=book.id)
    else:
        form = ReviewForm()

    return render(request, 'reviews/add_review.html', {'form': form, 'book': book})
