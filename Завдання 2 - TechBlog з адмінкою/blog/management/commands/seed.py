import random
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Article, Tag

AUTHORS = [
    ("andrii", "Андрій", "Мельник"),
    ("sofiia", "Софія", "Ткаченко"),
    ("dmytro", "Дмитро", "Литвин"),
]

TAGS = [
    ("Python", "#3776ab"),
    ("Django", "#0c4b33"),
    ("CSS", "#db2777"),
    ("Шаблони", "#7c3aed"),
    ("DevOps", "#0891b2"),
    ("Новачкам", "#f59e0b"),
    ("Продуктивність", "#16a34a"),
]

ARTICLES = [
    (
        "andrii",
        ["Django", "Шаблони"],
        True,
        "Наслідування шаблонів у Django: один base.html для всього сайту",
        "Коли сайт росте, однакові шапка, меню і футер з'являються в кожному шаблоні. Копіювати їх — найкоротший шлях до помилок.\n\n"
        "Django пропонує простий механізм: базовий шаблон з блоками, які дочірні шаблони перевизначають. У base.html описуємо структуру сторінки, а в шаблоні статті лише заголовок і контент.\n\n"
        "Повторювані шматки, наприклад картку статті, варто винести в include.",
    ),
    (
        "sofiia",
        ["CSS", "Новачкам"],
        False,
        "CSS-змінні замість копіпасти кольорів",
        "Якщо основний колір сайту записаний у двадцяти місцях, зміна бренду перетворюється на пошук і заміну по всьому проєкту.\n\n"
        "Оголосіть змінні в :root і використовуйте var(--primary) всюди, де потрібен колір. Темну тему можна зробити, перевизначивши змінні в одному селекторі.",
    ),
    (
        "dmytro",
        ["Django", "DevOps"],
        True,
        "Статичні файли в Django: від runserver до продакшну",
        "Під час розробки runserver сам віддає статичні файли, тому здається, що все працює. Проблеми починаються після вимкнення DEBUG.\n\n"
        "Для продакшну потрібно зібрати статику командою collectstatic і віддавати її через nginx або WhiteNoise.",
    ),
    (
        "andrii",
        ["Python", "Продуктивність"],
        False,
        "Генератори в Python: економимо пам'ять на великих даних",
        "Список на мільйон елементів займає пам'ять одразу. Генератор обчислює значення по одному, коли вони потрібні.\n\n"
        "Генератори чудово поєднуються в конвеєри: читаємо файл рядок за рядком, фільтруємо й агрегуємо без проміжних списків.",
    ),
    (
        "sofiia",
        ["Django", "Шаблони", "CSS"],
        False,
        "Активне посилання в меню: дрібниця, яка покращує UX",
        "Користувач завжди має розуміти, де він знаходиться. Підсвічений пункт меню — найпростіший спосіб це показати.\n\n"
        "У Django поточний маршрут доступний через request.resolver_match.url_name.",
    ),
    (
        "dmytro",
        ["Python", "Новачкам"],
        False,
        "Віртуальні середовища: чому без venv не варто починати проєкт",
        "Глобально встановлені пакети рано чи пізно конфліктують між собою.\n\n"
        "Віртуальне середовище ізолює залежності кожного проєкту, а requirements.txt дозволяє відтворити його будь-де.",
    ),
    (
        "andrii",
        ["Django", "Продуктивність"],
        True,
        "Django Admin на максимум: list_editable, фільтри та власні дії",
        "Стандартна адмінка вміє набагато більше, ніж просто CRUD. list_filter і search_fields роблять навігацію швидкою, а list_editable дозволяє редагувати поля прямо у списку.\n\n"
        "Власні дії (actions) закривають масові операції: позначити статті рекомендованими, скинути лічильники чи вивантажити дані в CSV.",
    ),
]


class Command(BaseCommand):
    help = "Заповнює TechBlog тегами, авторами та статтями і створює адміністратора"

    def handle(self, *args, **options):
        random.seed(56)
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@techblog.ua", "admin12345")

        users = {}
        for username, first_name, last_name in AUTHORS:
            user, created = User.objects.get_or_create(
                username=username, defaults={"first_name": first_name, "last_name": last_name}
            )
            if created:
                user.set_password("techblog123")
                user.save()
            users[username] = user

        tags = {}
        for name, color in TAGS:
            tags[name], _ = Tag.objects.update_or_create(name=name, defaults={"color": color})

        Article.objects.all().delete()
        now = timezone.now()
        for index, (author, tag_names, featured, title, content) in enumerate(ARTICLES):
            article = Article.objects.create(
                author=users[author],
                title=title,
                content=content,
                is_featured=featured,
                views=random.randint(40, 900),
                likes=random.randint(0, 60),
            )
            article.tags.set([tags[name] for name in tag_names])
            Article.objects.filter(pk=article.pk).update(
                published_at=now - timedelta(days=(len(ARTICLES) - index) * 3, hours=index)
            )

        self.stdout.write(self.style.SUCCESS(f"Тегів: {len(TAGS)}, статей: {len(ARTICLES)}"))
        self.stdout.write("Адмінка: admin / admin12345")
