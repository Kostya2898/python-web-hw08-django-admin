from django.contrib.auth.models import User
from django.db import models
from django.urls import reverse


class Tag(models.Model):
    name = models.CharField("Назва", max_length=50, unique=True)
    color = models.CharField("Колір", max_length=7, default="#007bff")

    class Meta:
        ordering = ["name"]
        verbose_name = "Тег"
        verbose_name_plural = "Теги"

    def __str__(self):
        return self.name


class Article(models.Model):
    title = models.CharField("Заголовок", max_length=200)
    content = models.TextField("Текст")
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name="articles", verbose_name="Автор")
    tags = models.ManyToManyField(Tag, blank=True, related_name="articles", verbose_name="Теги")
    is_featured = models.BooleanField("Рекомендована", default=False)
    views = models.PositiveIntegerField("Перегляди", default=0)
    likes = models.PositiveIntegerField("Вподобання", default=0)
    published_at = models.DateTimeField("Опубліковано", auto_now_add=True)

    class Meta:
        ordering = ["-published_at"]
        verbose_name = "Стаття"
        verbose_name_plural = "Статті"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("article_detail", args=[self.pk])

    @property
    def read_time(self):
        return max(1, round(len(self.content.split()) / 180))
