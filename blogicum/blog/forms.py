# blog/forms.py
from django import forms
from .models import Post, Comment
from django.contrib.auth.models import User


class PostForm(forms.ModelForm):
    """Форма для создания и редактирования постов"""

    class Meta:
        model = Post
        # Укажите поля, которые есть в вашей модели Post
        fields = ['title', 'text', 'pub_date', 'category', 'location', 'image']  # начните с минимального набора

        # Добавим простые виджеты для красоты (необязательно)
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Текст поста'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
        }

        # Подписи для полей (необязательно)
        labels = {
            'title': 'Заголовок',
            'text': 'Содержание',
        }



class CommentForm(forms.ModelForm):
    """Форма для добавления комментария"""

    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Ваш комментарий...'
            })
        }
        labels = {
            'text': ''
        }


class ProfileEditForm(forms.ModelForm):
    """Форма для редактирования профиля пользователя"""

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите имя'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите фамилию'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введите email'
            }),
        }
        labels = {
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Электронная почта',
        }

