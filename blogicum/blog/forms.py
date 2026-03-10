# blog/forms.py
from django import forms
from .models import Post


class PostForm(forms.ModelForm):
    """Форма для создания и редактирования постов"""

    class Meta:
        model = Post
        # Укажите поля, которые есть в вашей модели Post
        fields = ['title', 'text']  # начните с минимального набора

        # Добавим простые виджеты для красоты (необязательно)
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите заголовок'}),
            'text': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Текст поста'}),
        }

        # Подписи для полей (необязательно)
        labels = {
            'title': 'Заголовок',
            'text': 'Содержание',
        }