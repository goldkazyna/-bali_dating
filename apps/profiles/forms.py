from django import forms
from .models import Profile, Photo
from datetime import date, timedelta


class ProfileForm(forms.ModelForm):
    """Форма создания/редактирования профиля"""
    
    # Переопределяем поле даты рождения для удобного выбора
    birth_date = forms.DateField(
        label='Дата рождения',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'max': (date.today() - timedelta(days=18*365)).strftime('%Y-%m-%d'),  # Максимум = 18 лет назад
        }),
        help_text='Вам должно быть минимум 18 лет'
    )
    
    # Поля для ввода контента (пользователь вводит на одном языке)
    title = forms.CharField(
        label='Заголовок',
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Например: Ищу друзей в Чангу'
        })
    )
    
    description = forms.CharField(
        label='О себе',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Расскажите о себе...'
        })
    )
    
    interests = forms.CharField(
        label='Интересы',
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Ваши интересы и хобби...'
        }),
        required=False
    )
    
    class Meta:
        model = Profile
        fields = [
            'birth_date',
            'gender',
            'bali_status',
            'bali_district',
            'bali_duration',
            'looking_for',
        ]
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'bali_status': forms.Select(attrs={'class': 'form-select'}),
            'bali_district': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: Canggu, Ubud, Seminyak'
            }),
            'bali_duration': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: 3 месяца, 1 год'
            }),
            'looking_for': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Например: дружба, путешествия'
            }),
        }
    
    def clean_birth_date(self):
        """Проверка возраста 18+"""
        birth_date = self.cleaned_data.get('birth_date')
        today = date.today()
        age = today.year - birth_date.year
        
        if today.month < birth_date.month or \
           (today.month == birth_date.month and today.day < birth_date.day):
            age -= 1
        
        if age < 18:
            raise forms.ValidationError('Вам должно быть минимум 18 лет для регистрации.')
        
        return birth_date