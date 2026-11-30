
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Book, UserProfile
from .forms import BookForm, SignupForm, ProfileForm, InquiryForm


def home(request):
    books = Book.objects.filter(status='Available').order_by('-created_at')[:6]
    return render(request, 'books/home.html', {'books': books})


def catalog(request):
    book_list = Book.objects.all().order_by('-created_at')
    paginator = Paginator(book_list, 6)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'books/catalog.html', {'page_obj': page_obj})


def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    form = InquiryForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        messages.success(request, 'Your inquiry has been submitted.')
        return redirect('book_detail', pk=pk)
    return render(request, 'books/detail.html', {'book': book, 'form': form})


@login_required
def add_book(request):
    form = BookForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        book = form.save(commit=False)
        book.owner = request.user
        book.save()
        messages.success(request, 'Book listed successfully!')
        return redirect('catalog')
    return render(request, 'books/book_form.html', {'form': form, 'heading': 'Add Book'})


@login_required
def edit_book(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    form = BookForm(request.POST or None, instance=book)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('book_detail', pk=book.pk)
    return render(request, 'books/book_form.html', {'form': form, 'heading': 'Edit Book'})


@login_required
def delete_book(request, pk):
    book = get_object_or_404(Book, pk=pk, owner=request.user)
    if request.method == 'POST':
        book.delete()
        return redirect('catalog')
    return render(request, 'books/delete.html', {'book': book})


def signup(request):
    form = SignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        UserProfile.objects.create(user=user)
        login(request, user)
        return redirect('home')
    return render(request, 'books/signup.html', {'form': form})


@login_required
def profile(request):
    profile_obj, created = UserProfile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, request.FILES or None, instance=profile_obj)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('profile')
    return render(request, 'books/profile.html', {'form': form, 'profile_obj': profile_obj})
