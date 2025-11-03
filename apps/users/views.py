from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from .forms import CustomUserCreationForm, CustomAuthenticationForm, ProfileEditForm
from django.contrib import messages


# Create your views here.
def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            messages.success(request, "Account created successfully! please login.")
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    return render(request, 'users/register.html', {'form': form})
    
def login_view(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                messages.success(request,f"Welcome back, {user.first_name}")
                return redirect('profile')
            else:
                messages.error(request, "invalid email or password")
    else:
        form = CustomAuthenticationForm()
    return render(request, 'users/login.html', {'form': form})
    
def logout_view(request):
    logout(request)
    messages.info(request, "you have been logged out.")
    return redirect('login')

@login_required
def profile_view(request):
    return render(request, 'users/profile.html', {'user': request.user})

def home_view(request):
    return render(request, 'base/home.html')

@login_required
def profile_edit(request):
    if request.method == 'POST':
        form = ProfileEditForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated sucessfully!')
            return redirect('profile')
    else:
        form = ProfileEditForm(instance=request.user)

    context = {
        'form': form,
        'title': 'Edit Profile',
    }
    return render(request, 'users/profile_edit.html', context)