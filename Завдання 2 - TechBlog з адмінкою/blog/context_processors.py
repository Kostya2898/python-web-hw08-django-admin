from datetime import date


def site_info(request):
    return {
        "site_name": "TechBlog",
        "site_slogan": "Про код, інструменти та розробку без зайвої води",
        "current_year": date.today().year,
    }
