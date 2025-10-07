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
from django.conf import settings


def register_view(request):
    """Регистрация нового пользователя"""
    
    if request.user.is_authenticated:
        return redirect('home') 
    
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Регистрация успешна!')
            return redirect('home')  # ← НА ГЛАВНУЮ
    else:
        form = RegisterForm()
    
    return render(request, 'users/register.html', {
        'form': form,
        'TELEGRAM_BOT_NAME': settings.TELEGRAM_BOT_NAME
    })
    
def login_view(request):
    """Вход пользователя"""
    
    if request.user.is_authenticated:
        # Если суперюзер или staff - в админку
        if request.user.is_superuser or request.user.is_staff:
            return redirect('/admin/')
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('username')  # в форме поле называется username
        password = request.POST.get('password')
        
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            
            if not request.POST.get('remember'):
                request.session.set_expiry(0)
            
            messages.success(request, f'Добро пожаловать, {user.username}!')
            if user.is_superuser or user.is_staff:
                return redirect('/admin/')
            return redirect('home')  # ← НА ГЛАВНУЮ
        else:
            messages.error(request, 'Неверный email или пароль')
            form = LoginForm()  # Пустая форма для повторного ввода
    else:
        form = LoginForm()
    
    return render(request, 'users/login.html', {
        'form': form,
        'TELEGRAM_BOT_NAME': settings.TELEGRAM_BOT_NAME
    })
    
    
def logout_view(request):
    """Выход пользователя"""
    logout(request)
    messages.success(request, 'Вы успешно вышли из аккаунта')
    return redirect('login')
    

def home_view(request):
    """Главная страница"""
    return render(request, 'home.html')  
    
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
    
    
import hashlib
import hmac
from django.conf import settings
from urllib.parse import parse_qs


def telegram_login_view(request):
    """Обработка входа через Telegram"""
    
    # Получаем данные из GET параметров
    telegram_data = {
        'id': request.GET.get('id'),
        'first_name': request.GET.get('first_name'),
        'last_name': request.GET.get('last_name', ''),
        'username': request.GET.get('username', ''),
        'photo_url': request.GET.get('photo_url', ''),
        'auth_date': request.GET.get('auth_date'),
        'hash': request.GET.get('hash'),
    }
    
    # Проверка подлинности данных от Telegram
    if not verify_telegram_authentication(telegram_data):
        messages.error(request, 'Ошибка авторизации Telegram')
        return redirect('login')
    
    # Ищем пользователя с таким Telegram ID
    try:
        user = User.objects.get(oauth_id=telegram_data['id'], oauth_provider='telegram')
    except User.DoesNotExist:
        # Создаём нового пользователя
        email = f"telegram_{telegram_data['id']}@telegram.user"
        username = telegram_data.get('username') or f"telegram_{telegram_data['id']}"
        
        # Проверяем уникальность email
        counter = 1
        original_email = email
        while User.objects.filter(email=email).exists():
            email = f"telegram_{telegram_data['id']}_{counter}@telegram.user"
            counter += 1
        
        user = User.objects.create_user(
            email=email,
            username=username,
            oauth_provider='telegram',
            oauth_id=telegram_data['id']
        )
        user.first_name = telegram_data.get('first_name', '')
        user.last_name = telegram_data.get('last_name', '')
        user.save()
    
    # Вход пользователя
    auth_login(request, user, backend='django.contrib.auth.backends.ModelBackend')
    messages.success(request, f'Добро пожаловать, {user.first_name}!')
    
    return redirect('/admin/')


def verify_telegram_authentication(data):
    """Проверка подлинности данных от Telegram"""
    
    check_hash = data['hash']
    del data['hash']
    
    # Удаляем пустые значения
    data_check_arr = []
    for key, value in data.items():
        if value:
            data_check_arr.append(f'{key}={value}')
    
    data_check_arr.sort()
    data_check_string = '\n'.join(data_check_arr)
    
    secret_key = hashlib.sha256(settings.TELEGRAM_BOT_TOKEN.encode()).digest()
    hash_value = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    
    return hash_value == check_hash    