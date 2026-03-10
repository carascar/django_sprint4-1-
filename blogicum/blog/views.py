from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.contrib.auth import get_user_model

from .models import Category, Post
from .forms import PostForm


NUMBER_OF_POSTS = 10  # Ограничение выдачи постов на главной странице


def filter_posts() -> QuerySet[Post]:
    return Post.objects.select_related(
        'category',
        'location',
        'author'
    ).filter(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True
    )


def index(request: HttpRequest) -> HttpResponse:
    template = 'blog/index.html'
    post_list: QuerySet[Post] = filter_posts()[:NUMBER_OF_POSTS]
    context = {'post_list': post_list}
    return render(request, template, context)


def post_detail(request: HttpRequest, post_id: int) -> HttpResponse:
    template = 'blog/detail.html'
    post: Post = get_object_or_404(filter_posts(), pk=post_id)
    context = {'post': post}
    return render(request, template, context)


def category_posts(request: HttpRequest, category_slug: str) -> HttpResponse:
    template = 'blog/category.html'
    category: Category = get_object_or_404(
        Category, is_published=True, slug=category_slug
    )
    post_list: QuerySet[Post] = filter_posts().filter(category=category)
    context: dict[str, Category | QuerySet[Post]] = {
        'category': category,
        'post_list': post_list
    }
    return render(request, template, context)



User = get_user_model()
def profile(request, username):
    user = get_object_or_404(User, username=username)
    posts = Post.objects.filter(author=user).order_by('-pub_date')

    context = {
        'profile': user,
        'posts': posts,
    }

    return render(request, 'blog/profile.html', context)


def edit_profile(request):
    user = request.user  # текущий авторизованный пользователь

    if request.method == 'POST':
        # Обрабатываем отправленную форму
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.username = request.POST.get('username', user.username)
        user.save()
        return redirect('blog:profile', username=user.username)

    # GET запрос - показываем форму
    return render(request, 'blog/edit_profile.html', {'profile': user})


def create_post(request):
    """Создание нового поста"""
    if request.method == 'POST':
        # Обработка отправленной формы
        form = PostForm(request.POST, request.FILES)  # если есть картинки
        if form.is_valid():
            # Создаем пост, но пока не сохраняем в БД
            post = form.save(commit=False)
            # Устанавливаем автора
            post.author = request.user
            # Сохраняем в БД
            post.save()
            # Перенаправляем на профиль пользователя
            return redirect('blog:profile', username=request.user.username)
    else:
        # GET запрос - показываем пустую форму
        form = PostForm()

    context = {
        'form': form,
        'title': 'Создание поста'
    }
    return render(request, 'blog/create.html', context)
