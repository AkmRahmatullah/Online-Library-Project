from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Avg
from .models import Book, Review
from .forms import UserRegisterForm, BookForm, ReviewForm

def is_admin(user):
    return user.is_superuser

def home(request):
    books = Book.objects.all()
    query = request.GET.get('q', '')
    category = request.GET.get('category', '')
    
    if query:
        books = books.filter(
            Q(title__icontains=query) | Q(author__icontains=query)
        )
    
    if category:
        books = books.filter(category=category)
    
    categories = Book.CATEGORY_CHOICES
    
    context = {
        'books': books,
        'query': query,
        'selected_category': category,
        'categories': categories,
    }
    return render(request, 'books/home.html', context)

def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    reviews = book.reviews.all()
    
    if request.method == 'POST' and request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.book = book
            review.user = request.user
            try:
                review.save()
                messages.success(request, 'Your review has been posted!')
                return redirect('book_detail', pk=pk)
            except:
                messages.error(request, 'You have already reviewed this book!')
    else:
        form = ReviewForm()
    
    context = {
        'book': book,
        'reviews': reviews,
        'form': form,
    }
    return render(request, 'books/book_detail.html', context)

@login_required
@user_passes_test(is_admin)
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Book added successfully!')
            return redirect('home')
    else:
        form = BookForm()
    
    return render(request, 'books/add_book.html', {'form': form})

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Account created successfully! Welcome, {user.username}!')
            return redirect('home')
    else:
        form = UserRegisterForm()
    
    return render(request, 'registration/register.html', {'form': form})