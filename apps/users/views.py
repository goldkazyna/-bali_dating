from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from .forms import RegisterForm
from django.contrib.auth import authenticate, login as auth_login
from .forms import LoginForm
from django.contrib.auth import logout
from django.contrib.auth.views import (
    PasswordResetView,
    PasswordResetDoneView,
    PasswordResetConfirmView,
    PasswordResetCompleteView
)
from django.urls import reverse_lazy



def register_view(request):
    """Регистрация нового пользователя"""
    
    if request.user.is_authenticated:
        return redirect('/admin/')
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Автоматический вход после регистрации
            messages.success(request, 'Регистрация успешна! Добро пожаловать!')
            return redirect('/admin/')
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {'form': form})
    
def login_view(request):
    """Вход пользователя"""
    
    if request.user.is_authenticated:
        return redirect('/admin/')
    
    if request.method == 'POST':
        email = request.POST.get('username')  # в форме поле называется username
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            auth_login(request, user)
            
            # Обработка "Запомнить меня"
            if not request.POST.get('remember'):
                request.session.set_expiry(0)
            
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('/admin/')
        else:
            messages.error(request, 'Неверный email или пароль')
            form = LoginForm()  # Пустая форма для повторного ввода
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {'form': form})
    
    
def logout_view(request):
    """Выход пользователя"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из аккаунта')
    return redirect('login')
    
    
class CustomPasswordResetView(PasswordResetView):
    """Запрос на восстановление пароля"""
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject.txt'
    success_url = reverse_lazy('password_reset_done')


class CustomPasswordResetDoneView(PasswordResetDoneView):
    """Подтверждение отправки письма"""
    template_name = 'users/password_reset_done.html'


class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    """Форма нового пароля"""
    template_name = 'users/password_reset_confirm.html'
    success_url = reverse_lazy('password_reset_complete')


class CustomPasswordResetCompleteView(PasswordResetCompleteView):
    """Пароль успешно изменён"""
    template_name = 'users/password_reset_complete.html'    