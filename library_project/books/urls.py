from django.urls import path
from . import views

urlpatterns = [
    path('books/', views.book_list, name='book_list'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('categories/', views.category_list, name='category_list'),
    path('authors/', views.author_list, name='author_list'),
]
