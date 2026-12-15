from django.contrib.auth import authenticate, login, get_user_model
from django.shortcuts import render, redirect
from .forms import UserRegisterForm
from django.contrib import messages


def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Register successfully, you can now login.")
            return redirect('login')
    else:
        form = UserRegisterForm()

    return render(request, 'accounts/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                f"Welcome back, {user.username}!"
            )

            return redirect('staff_dashboard')

        messages.error(request, "Invalid username or password.")

    return render(request, 'accounts/login.html')

def dashboard(request):
    user = request.user

    print(user.role)

    if user.role == 'admin':
        messages.success(request, f"Welcome back, {user.username}!")
        return redirect('admin_dashboard')

    elif user.role == 'staff':
        messages.success(request, f"Welcome back, {user.username}")
        return redirect('staff_dashboard')

    else:
        messages.error(request, "Invalid username or account, please register first")
        return redirect('login')




    


