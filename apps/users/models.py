from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Расширенная модель пользователя"""
    
    OAUTH_PROVIDERS = [
        ('email', 'Email'),
        ('google', 'Google'),
        ('telegram', 'Telegram'),
    ]
    
    email = models.EmailField(unique=True, verbose_name='Email')
    oauth_provider = models.CharField(
        max_length=20, 
        choices=OAUTH_PROVIDERS, 
        default='email',
        verbose_name='Способ регистрации'
    )
    oauth_id = models.CharField(
        max_length=255, 
        blank=True, 
        null=True,
        verbose_name='OAuth ID'
    )
    
    # Email как основное поле для входа
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    class Meta:
        db_table = 'users'
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'
    
    def __str__(self):
        return self.email