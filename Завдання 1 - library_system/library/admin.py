from django.contrib import admin
from django.db.models import Count, Q
from django.utils import timezone

from .models import Author, Book, Loan, Reader

admin.site.site_header = "Бібліотека — адміністрування"
admin.site.site_title = "Бібліотека"
admin.site.index_title = "Керування фондом і читачами"


class BookInline(admin.TabularInline):
    model = Book
    extra = 0
    fields = ["title", "isbn", "publication_year", "is_available"]


class LoanInline(admin.TabularInline):
    model = Loan
    extra = 0
    fields = ["book", "loan_date", "return_date"]
    readonly_fields = ["loan_date"]
    autocomplete_fields = ["book"]


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ["name", "country", "birth_year", "books_count"]
    list_filter = ["country"]
    search_fields = ["name", "country"]
    inlines = [BookInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(total_books=Count("book"))

    @admin.display(description="Книг", ordering="total_books")
    def books_count(self, obj):
        return obj.total_books


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ["title", "author", "isbn", "pages", "publication_year", "is_available"]
    list_filter = ["is_available", "author", "publication_year"]
    search_fields = ["title", "isbn", "author__name"]
    list_select_related = ["author"]
    autocomplete_fields = ["author"]


@admin.register(Reader)
class ReaderAdmin(admin.ModelAdmin):
    list_display = ["name", "email", "active_loans"]
    search_fields = ["name", "email"]
    inlines = [LoanInline]

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            active=Count("loan", filter=Q(loan__return_date__isnull=True))
        )

    @admin.display(description="Книг на руках", ordering="active")
    def active_loans(self, obj):
        return obj.active


class ReturnedFilter(admin.SimpleListFilter):
    title = "стан позики"
    parameter_name = "state"

    def lookups(self, request, model_admin):
        return [("active", "На руках"), ("returned", "Повернені")]

    def queryset(self, request, queryset):
        if self.value() == "active":
            return queryset.filter(return_date__isnull=True)
        if self.value() == "returned":
            return queryset.filter(return_date__isnull=False)
        return queryset


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = ["reader", "book", "loan_date", "return_date", "is_returned"]
    list_filter = [ReturnedFilter, "loan_date"]
    search_fields = ["reader__name", "book__title"]
    list_select_related = ["reader", "book"]
    autocomplete_fields = ["reader", "book"]
    actions = ["mark_returned"]

    @admin.display(description="Повернена", boolean=True)
    def is_returned(self, obj):
        return obj.return_date is not None

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        obj.book.is_available = obj.return_date is not None
        obj.book.save(update_fields=["is_available"])

    @admin.action(description="Позначити як повернені")
    def mark_returned(self, request, queryset):
        loans = list(queryset.filter(return_date__isnull=True).select_related("book"))
        for loan in loans:
            loan.return_date = timezone.localdate()
            loan.save(update_fields=["return_date"])
            loan.book.is_available = True
            loan.book.save(update_fields=["is_available"])
        self.message_user(request, f"Повернено книг: {len(loans)}")
