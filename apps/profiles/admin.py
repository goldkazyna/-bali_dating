from django.contrib import admin
from .models import Profile, Photo


class PhotoInline(admin.TabularInline):
    """Inline для фотографий в профиле"""
    model = Photo
    extra = 1
    fields = ['image', 'is_primary', 'order']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'age', 'gender', 'bali_status', 'is_visible', 'created_at']
    list_filter = ['gender', 'bali_status', 'is_visible', 'original_language']
    search_fields = ['user__email', 'user__username', 'bali_district']
    readonly_fields = ['created_at', 'updated_at', 'views_count', 'likes_received_count']
    
    fieldsets = (
        ('Пользователь', {
            'fields': ('user',)
        }),
        ('Основная информация', {
            'fields': ('birth_date', 'gender', 'bali_status', 'bali_district', 'bali_duration', 'looking_for')
        }),
        ('Контент (English)', {
            'fields': ('title_en', 'description_en', 'interests_en'),
            'classes': ('collapse',)
        }),
        ('Контент (Русский)', {
            'fields': ('title_ru', 'description_ru', 'interests_ru'),
            'classes': ('collapse',)
        }),
        ('Контент (Indonesian)', {
            'fields': ('title_id', 'description_id', 'interests_id'),
            'classes': ('collapse',)
        }),
        ('Настройки', {
            'fields': ('original_language', 'is_visible')
        }),
        ('Статистика', {
            'fields': ('views_count', 'likes_received_count', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [PhotoInline]


@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ['id', 'profile', 'is_primary', 'order', 'uploaded_at']
    list_filter = ['is_primary', 'uploaded_at']
    search_fields = ['profile__user__email']
    ordering = ['profile', 'order']