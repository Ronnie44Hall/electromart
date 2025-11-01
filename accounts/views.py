# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .forms import RegisterForm
from cart.utils import merge_cart_after_login
from django.views.decorators.http import require_http_methods

def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password1']
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            messages.success(request, "Account created successfully. Please login.")
            return redirect('accounts:login')
        else:
            # form invalid — render with errors
            return render(request, "accounts/register.html", {'form': form})
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {'form': form})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Merge guest cart into user's cart
            merge_cart_after_login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            # redirect to next or homepage
            next_url = request.GET.get('next') or request.POST.get('next') or '/'
            return redirect(next_url)
        else:
            messages.error(request, "Invalid credentials.")
            return render(request, "accounts/login.html", {'next': request.GET.get('next', '')})
    return render(request, "accounts/login.html")



def logout_view(request):
    logout(request)
    return redirect('home')
