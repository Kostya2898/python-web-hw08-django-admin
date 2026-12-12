import csv
import json

from django import forms
from django.contrib import admin
from django.db.models import Count
from django.http import HttpResponse
from django.utils import timezone
from django.utils.html import format_html

from .models import Article, Tag

admin.site.site_header = "TechBlog — адміністрування"
admin.site.site_title = "TechBlog"
admin.site.index_title = "Керування блогом"


class TagForm(forms.ModelForm):
    class Meta:
        model = Tag
        fields = ["name", "color"]
        widgets = {"color": forms.TextInput(attrs={"type": "color"})}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    form = TagForm
    list_display = ["name", "color_preview", "articles_count"]
    search_fields = ["name"]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total=Count("articles"))

    @admin.display(description="Колір")
    def color_preview(self, obj):
        return format_html(
            '<span style="display:inline-block;padding:2px 10px;border-radius:10px;background:{};color:#fff">{}</span>',
            obj.color,
            obj.color,
        )

    @admin.display(description="Статей", ordering="total")
    def articles_count(self, obj):
        return obj.total


class ArticleAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "views", "likes", "is_featured", "published_at"]
    list_filter = ["is_featured", "published_at", "author", "tags"]
    search_fields = ["title", "content"]
    list_editable = ["is_featured"]
    filter_horizontal = ["tags"]
    readonly_fields = ["views", "likes"]
    list_select_related = ["author"]
    date_hierarchy = "published_at"
    actions = ["make_featured", "reset_views", "export_csv", "export_json"]

    @admin.action(description="Позначити як рекомендовані (featured)")
    def make_featured(self, request, queryset):
        updated = queryset.update(is_featured=True)
        self.message_user(request, f"Позначено як рекомендовані: {updated}")

    @admin.action(description="Скинути лічильник переглядів")
    def reset_views(self, request, queryset):
        updated = queryset.update(views=0)
        self.message_user(request, f"Лічильник переглядів скинуто для статей: {updated}")

    def export_rows(self, queryset):
        for article in queryset.select_related("author").prefetch_related("tags"):
            yield {
                "id": article.pk,
                "title": article.title,
                "author": article.author.get_username(),
                "tags": ", ".join(tag.name for tag in article.tags.all()),
                "is_featured": article.is_featured,
                "views": article.views,
                "likes": article.likes,
                "published_at": timezone.localtime(article.published_at).strftime("%Y-%m-%d %H:%M"),
            }

    @admin.action(description="Експортувати обрані статті в CSV")
    def export_csv(self, request, queryset):
        filename = f"articles_{timezone.localdate():%Y%m%d}.csv"
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        response.write("﻿")
        fields = ["id", "title", "author", "tags", "is_featured", "views", "likes", "published_at"]
        writer = csv.DictWriter(response, fieldnames=fields, delimiter=";")
        writer.writeheader()
        writer.writerows(self.export_rows(queryset))
        return response

    @admin.action(description="Експортувати обрані статті в JSON")
    def export_json(self, request, queryset):
        filename = f"articles_{timezone.localdate():%Y%m%d}.json"
        response = HttpResponse(
            json.dumps(list(self.export_rows(queryset)), ensure_ascii=False, indent=2),
            content_type="application/json; charset=utf-8",
        )
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response


admin.site.register(Article, ArticleAdmin)
