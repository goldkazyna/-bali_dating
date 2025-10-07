from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import date


class Profile(models.Model):
    """Профиль пользователя / Анкета"""
    
    GENDER_CHOICES = [
        ('male', 'Мужчина'),
        ('female', 'Женщина'),
        ('other', 'Другое'),
    ]
    
    BALI_STATUS_CHOICES = [
        ('tourist', 'Турист'),
        ('digital_nomad', 'Цифровой кочевник'),
        ('expat', 'Экспат'),
        ('local', 'Местный житель'),
        ('moving_soon', 'Планирую переезд'),
    ]
    
    LOOKING_FOR_CHOICES = [
        ('friendship', 'Дружба'),
        ('dating', 'Свидания'),
        ('relationship', 'Отношения'),
        ('networking', 'Нетворкинг'),
        ('language_exchange', 'Языковой обмен'),
        ('travel_buddy', 'Попутчик для путешествий'),
    ]
    
    # Связь с пользователем (один к одному)
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Пользователь'
    )
    
    # Основная информация
    birth_date = models.DateField(
        verbose_name='Дата рождения',
        help_text='Минимальный возраст: 18 лет'
    )
    gender = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        verbose_name='Пол'
    )
    
    # Заголовок на разных языках
    title_en = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Заголовок (English)'
    )
    title_ru = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Заголовок (Русский)'
    )
    title_id = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Заголовок (Indonesian)'
    )
    
    # Описание на разных языках
    description_en = models.TextField(
        blank=True,
        verbose_name='Описание (English)'
    )
    description_ru = models.TextField(
        blank=True,
        verbose_name='Описание (Русский)'
    )
    description_id = models.TextField(
        blank=True,
        verbose_name='Описание (Indonesian)'
    )
    
    # Интересы на разных языках
    interests_en = models.TextField(
        blank=True,
        verbose_name='Интересы (English)'
    )
    interests_ru = models.TextField(
        blank=True,
        verbose_name='Интересы (Русский)'
    )
    interests_id = models.TextField(
        blank=True,
        verbose_name='Интересы (Indonesian)'
    )
    
    # Информация о пребывании на Бали
    bali_status = models.CharField(
        max_length=20,
        choices=BALI_STATUS_CHOICES,
        verbose_name='Статус на Бали'
    )
    bali_district = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Район Бали',
        help_text='Например: Canggu, Ubud, Seminyak'
    )
    bali_duration = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Как долго на Бали',
        help_text='Например: 3 месяца, 1 год, постоянно'
    )
    
    # Что ищу (можно выбрать несколько через запятую)
    looking_for = models.CharField(
        max_length=200,
        verbose_name='Что ищу',
        help_text='Можно выбрать несколько вариантов'
    )
    
    # Язык оригинала (на каком языке пользователь создал профиль)
    original_language = models.CharField(
        max_length=2,
        default='en',
        choices=[('en', 'English'), ('ru', 'Русский'), ('id', 'Indonesian')],
        verbose_name='Язык оригинала'
    )
    
    # Видимость профиля
    is_visible = models.BooleanField(
        default=True,
        verbose_name='Профиль виден другим'
    )
    
    # Счётчики активности
    views_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Просмотры'
    )
    likes_received_count = models.PositiveIntegerField(
        default=0,
        verbose_name='Получено лайков'
    )
    
    # Временные метки
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Создан'
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name='Обновлён'
    )
    
    class Meta:
        db_table = 'profiles'
        verbose_name = 'Профиль'
        verbose_name_plural = 'Профили'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Профиль {self.user.email}"
    
    @property
    def age(self):
        """Вычисление возраста"""
        today = date.today()
        age = today.year - self.birth_date.year
        if today.month < self.birth_date.month or \
           (today.month == self.birth_date.month and today.day < self.birth_date.day):
            age -= 1
        return age
    
    def get_title(self, language='en'):
        """Получить заголовок на нужном языке"""
        return getattr(self, f'title_{language}', self.title_en)
    
    def get_description(self, language='en'):
        """Получить описание на нужном языке"""
        return getattr(self, f'description_{language}', self.description_en)
    
    def get_interests(self, language='en'):
        """Получить интересы на нужном языке"""
        return getattr(self, f'interests_{language}', self.interests_en)


class Photo(models.Model):
    """Фотография профиля"""
    
    profile = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        related_name='photos',
        verbose_name='Профиль'
    )
    
    image = models.ImageField(
        upload_to='profile_photos/%Y/%m/%d/',
        verbose_name='Фотография'
    )
    
    thumbnail = models.ImageField(
        upload_to='profile_photos/thumbnails/%Y/%m/%d/',
        blank=True,
        null=True,
        verbose_name='Миниатюра'
    )
    
    is_primary = models.BooleanField(
        default=False,
        verbose_name='Основное фото'
    )
    
    order = models.PositiveIntegerField(
        default=0,
        verbose_name='Порядок отображения'
    )
    
    uploaded_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Загружено'
    )
    
    class Meta:
        db_table = 'photos'
        verbose_name = 'Фотография'
        verbose_name_plural = 'Фотографии'
        ordering = ['order', '-is_primary']
    
    def __str__(self):
        return f"Фото {self.id} профиля {self.profile.user.email}"