# TechBlog з розширеною адмінкою — урок 56, завдання 2

За основу взято TechBlog з уроку 54. Моделі `Tag` і `Article` зроблені за завданням (`blog/models.py`).

## Адмін-панель (`blog/admin.py`)

`ArticleAdmin` налаштований як у завданні:

```python
list_display = ['title', 'author', 'views', 'likes', 'is_featured', 'published_at']
list_filter = ['is_featured', 'published_at', 'author', 'tags']
search_fields = ['title', 'content']
list_editable = ['is_featured']
filter_horizontal = ['tags']
readonly_fields = ['views', 'likes']
```

Також додано `date_hierarchy` і `list_select_related`.

**Кастомні дії** (меню «Дія» над списком статей):

1. **Позначити як рекомендовані (featured)** — масово ставить `is_featured=True`.
2. **Скинути лічильник переглядів** — обнуляє `views` у вибраних статей.
3. **Експортувати обрані статті в CSV** — файл відкривається в Excel без проблем з кирилицею.
4. **Експортувати обрані статті в JSON**.

`TagAdmin`:
- колір обирається через color picker;
- у списку показано превʼю кольору і кількість статей.

## Сайт

- Рекомендовані статті виводяться окремим блоком на головній.
- Теги показані своїм кольором; є фільтр за тегом і сортування: нові, популярні, найбільше вподобань.
- Відкриття статті збільшує `views`.
- Кнопка «Подобається» збільшує `likes`, один раз на сесію.

## Запуск

```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py runserver
```

`seed` створює адміністратора (`admin` / `admin12345`), трьох авторів, 7 тегів і 7 статей.

Адмінка: http://127.0.0.1:8000/admin/
