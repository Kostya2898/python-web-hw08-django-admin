from django.contrib.auth.models import User
from django.db.models import Count, F
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Article, Tag

TEAM = [
    {
        "name": "Андрій Мельник",
        "role": "Головний редактор, Python-розробник",
        "bio": "Вісім років пише бекенд на Python. Відповідає за технічну точність статей і вибір тем.",
        "initials": "АМ",
        "color": "#4f46e5",
        "links": {"github": "#", "linkedin": "#"},
    },
    {
        "name": "Софія Ткаченко",
        "role": "Frontend-авторка",
        "bio": "Робить інтерфейси, які зручно використовувати. Пише про CSS, доступність і JavaScript.",
        "initials": "СТ",
        "color": "#db2777",
        "links": {"github": "#", "telegram": "#"},
    },
    {
        "name": "Дмитро Литвин",
        "role": "DevOps-інженер",
        "bio": "Налаштовує сервери, Docker і CI/CD. Пояснює, як довести проєкт від ноутбука до продакшну.",
        "initials": "ДЛ",
        "color": "#0d9488",
        "links": {"github": "#", "linkedin": "#"},
    },
]

VALUES = [
    {"icon": "bi-bullseye", "title": "Практика", "text": "Кожна стаття має робочий приклад, який можна запустити."},
    {"icon": "bi-translate", "title": "Українською", "text": "Пишемо зрозумілою мовою і не перекладаємо дослівно документацію."},
    {"icon": "bi-patch-check", "title": "Перевірено", "text": "Код перевіряємо на актуальних версіях Python і Django."},
]

CONTACTS = [
    {"icon": "bi-geo-alt", "title": "Адреса", "value": "м. Київ, вул. Січових Стрільців, 21, офіс 305", "link": ""},
    {"icon": "bi-telephone", "title": "Телефон", "value": "+38 (044) 390-12-45", "link": "tel:+380443901245"},
    {"icon": "bi-envelope", "title": "Email", "value": "hello@techblog.ua", "link": "mailto:hello@techblog.ua"},
    {"icon": "bi-clock", "title": "Години роботи", "value": "Пн–Пт, 10:00–18:00", "link": ""},
]

SOCIALS = [
    {"icon": "bi-telegram", "title": "Telegram", "link": "https://t.me/"},
    {"icon": "bi-github", "title": "GitHub", "link": "https://github.com/"},
    {"icon": "bi-youtube", "title": "YouTube", "link": "https://youtube.com/"},
    {"icon": "bi-linkedin", "title": "LinkedIn", "link": "https://linkedin.com/"},
]


def articles_queryset():
    return Article.objects.select_related("author").prefetch_related("tags")


def home(request):
    context = {
        "featured": articles_queryset().filter(is_featured=True)[:3],
        "latest": articles_queryset()[:3],
        "popular_tags": Tag.objects.annotate(total=Count("articles")).filter(total__gt=0).order_by("-total")[:8],
        "articles_count": Article.objects.count(),
        "authors_count": User.objects.filter(articles__isnull=False).distinct().count(),
        "tags_count": Tag.objects.count(),
    }
    return render(request, "blog/home.html", context)


def article_list(request):
    articles = articles_queryset()
    current_tag = None
    tag_id = request.GET.get("tag", "")
    if tag_id.isdigit():
        current_tag = Tag.objects.filter(pk=tag_id).first()
        if current_tag:
            articles = articles.filter(tags=current_tag)
    sort = request.GET.get("sort", "new")
    if sort == "popular":
        articles = articles.order_by("-views")
    elif sort == "liked":
        articles = articles.order_by("-likes")
    context = {
        "articles": articles,
        "tags": Tag.objects.all(),
        "current_tag": current_tag,
        "sort": sort,
    }
    return render(request, "blog/article_list.html", context)


def article_detail(request, pk):
    Article.objects.filter(pk=pk).update(views=F("views") + 1)
    article = get_object_or_404(articles_queryset(), pk=pk)
    tag_ids = [tag.pk for tag in article.tags.all()]
    related = (
        articles_queryset().filter(tags__in=tag_ids).exclude(pk=article.pk).distinct()[:3]
        if tag_ids
        else []
    )
    liked = pk in request.session.get("liked", [])
    return render(request, "blog/article_detail.html", {"article": article, "related": related, "liked": liked})


@require_POST
def like_article(request, pk):
    article = get_object_or_404(Article, pk=pk)
    liked = request.session.get("liked", [])
    if article.pk not in liked:
        Article.objects.filter(pk=article.pk).update(likes=F("likes") + 1)
        request.session["liked"] = liked + [article.pk]
    return redirect(article)


def about_view(request):
    context = {
        "team": TEAM,
        "values": VALUES,
        "articles_count": Article.objects.count(),
    }
    return render(request, "blog/about.html", context)


def contact_view(request):
    return render(request, "blog/contact.html", {"contacts": CONTACTS, "socials": SOCIALS})
