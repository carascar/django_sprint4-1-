from django.contrib.auth.decorators import login_required
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse, Http404
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
from .models import Category, Post, Comment
from .forms import PostForm, CommentForm, ProfileEditForm
from django.contrib import messages
from django.db.models import Count


NUMBER_OF_POSTS = 10


def filter_posts() -> QuerySet[Post]:
    return Post.objects.select_related(
        'category',
        'location',
        'author'
    ).filter(
        pub_date__lte=timezone.now(),
        is_published=True,
        category__is_published=True
    ).order_by('-pub_date')


def index(request: HttpRequest) -> HttpResponse:
    template = 'blog/index.html'
    all_posts: QuerySet[Post] = filter_posts().annotate(
        comment_count=Count('comments'))
    paginator = Paginator(all_posts, NUMBER_OF_POSTS)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    context = {
        'page_obj': page_obj,
    }

    return render(request, template, context)


def post_detail(request: HttpRequest, post_id: int) -> HttpResponse:
    template = 'blog/detail.html'
    post = get_object_or_404(Post, pk=post_id)

    if request.user == post.author:
        pass
    else:
        if not post.is_published:
            raise Http404("Пост не найден")
        if post.pub_date > timezone.now():
            raise Http404("Пост будет доступен позже")
        if post.category and not post.category.is_published:
            raise Http404("Категория недоступна")

    comments = post.comments.all()

    comment_form = CommentForm()

    context = {'post': post,
               'comment_form': comment_form,
                'now': timezone.now(),
               'comments': comments,
               }
    return render(request, template, context)


def category_posts(request: HttpRequest, category_slug: str) -> HttpResponse:
    template = 'blog/category.html'
    category: Category = get_object_or_404(
        Category, is_published=True, slug=category_slug
    )
    all_posts: QuerySet[Post] = filter_posts().filter(category=category).annotate(
        comment_count=Count('comments'))
    paginator = Paginator(all_posts, NUMBER_OF_POSTS)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context: dict[str, Category | QuerySet[Post]] = {
        'category': category,
        'page_obj': page_obj,
    }
    return render(request, template, context)



User = get_user_model()
def profile(request, username):
    user = get_object_or_404(User, username=username)

    if request.user == user:
        posts = Post.objects.filter(author=user).order_by('-pub_date').annotate(
        comment_count=Count('comments'))
    else:
        posts = (Post.objects.filter(author=user,
                                    is_published=True,
                                    pub_date__lte=timezone.now()).annotate(
        comment_count=Count('comments'))
                 .order_by('-pub_date'))

    paginator = Paginator(posts, NUMBER_OF_POSTS)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'profile': user,
        'page_obj': page_obj,

    }

    return render(request, 'blog/profile.html', context)

@login_required
def edit_profile(request):
    user = request.user

    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', '')
        user.last_name = request.POST.get('last_name', '')
        user.email = request.POST.get('email', '')
        user.username = request.POST.get('username', user.username)
        user.save()
        return redirect('blog:profile', username=user.username)

    form = ProfileEditForm(instance=request.user)

    # GET запрос - показываем форму
    return render(request, 'blog/edit_profile.html', {'form': form})

@login_required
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
            #post.pub_date = timezone.now()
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

@login_required
def edit_post(request, post_id):
    """Редактирование поста"""
    post = get_object_or_404(Post, pk=post_id)

    # Проверка, что текущий пользователь - автор
    if request.user != post.author:
        return redirect('blog:post_detail', post_id=post.id)

    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', post_id=post.id)
    else:
        form = PostForm(instance=post)

    context = {
        'form': form,
        'post': post,
        'title': 'Редактирование поста'
    }
    return render(request, 'blog/create.html', context)

@login_required
def delete_post(request, post_id):
    """Удаление поста"""
    post = get_object_or_404(Post, pk=post_id)

    # Проверка прав: только автор может удалять
    if request.user != post.author:
        messages.error(request, 'Вы не можете удалить этот пост')
        return redirect('blog:post_detail', post_id=post.id)

    if request.method == 'POST':
        # Если подтверждение получено - удаляем
        post.delete()
        messages.success(request, 'Пост успешно удален')
        return redirect('blog:profile', username=request.user.username)

    # GET запрос - показываем страницу подтверждения
    # Используем тот же шаблон create.html
    form = PostForm(instance=post)  # Создаем форму с данными поста

    context = {
        'form': form,  # передаем форму, чтобы шаблон мог показать пост
        'title': 'Удаление поста'
    }
    return render(request, 'blog/create.html', context)


@login_required
def add_comment(request, post_id):
    """Добавление комментария к посту"""
    post = get_object_or_404(Post, pk=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.post = post
            comment.author = request.user
            comment.save()

    # В любом случае возвращаемся на страницу поста
    return redirect('blog:post_detail', post_id=post.id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Редактирование комментария"""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    # Проверка прав: только автор может редактировать
    if request.user != comment.author:
        messages.error(request, 'Вы не можете редактировать этот комментарий')
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        form = CommentForm(request.POST, instance=comment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Комментарий обновлен')
            return redirect('blog:post_detail', post_id=post_id)
    else:
        form = CommentForm(instance=comment)

    context = {
        'comment_form': form,
        'comment': comment,
        'post': comment.post,
        'title': 'Редактирование комментария'
    }
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    """Удаление комментария"""
    comment = get_object_or_404(Comment, pk=comment_id, post_id=post_id)

    if request.user != comment.author:
        messages.error(request, 'Вы не можете удалить этот комментарий')
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        # Если подтверждение получено - удаляем
        comment.delete()
        messages.success(request, 'Комментарий удален')
        return redirect('blog:post_detail', post_id=post_id)

        # GET запрос - показываем страницу подтверждения
    form = CommentForm(instance=comment)

    context = {
        'post': comment.post,
        'comment': comment,
        'title': 'Удаление комментария'

    }
    return render(request, 'blog/comment.html', context)
