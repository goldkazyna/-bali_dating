from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import ProfileForm
from .models import Profile


@login_required
def create_profile(request):
    """Создание профиля"""
    
    # Проверяем, есть ли уже профиль
    if hasattr(request.user, 'profile'):
        messages.info(request, 'У вас уже есть профиль')
        return redirect('profile_detail', pk=request.user.profile.pk)
    
    if request.method == 'POST':
        form = ProfileForm(request.POST)
        if form.is_valid():
            profile = form.save(commit=False)
            profile.user = request.user
            
            # Определяем язык пользователя (пока ставим английский по умолчанию)
            # В следующих этапах добавим определение языка
            profile.original_language = 'en'
            
            # Сохраняем контент на языке оригинала
            title = form.cleaned_data['title']
            description = form.cleaned_data['description']
            interests = form.cleaned_data['interests']
            
            # Пока сохраняем только на английском (автоперевод добавим позже)
            profile.title_en = title
            profile.description_en = description
            profile.interests_en = interests
            
            profile.save()
            
            messages.success(request, 'Профиль успешно создан!')
            return redirect('profile_detail', pk=profile.pk)
    else:
        form = ProfileForm()
    
    return render(request, 'profiles/profile_form.html', {
        'form': form,
        'title': 'Создание профиля'
    })


@login_required
def profile_detail(request, pk):
    """Детальная страница профиля (заглушка)"""
    try:
        profile = Profile.objects.get(pk=pk)
        return render(request, 'profiles/profile_detail.html', {'profile': profile})
    except Profile.DoesNotExist:
        messages.error(request, 'Профиль не найден')
        return redirect('create_profile')