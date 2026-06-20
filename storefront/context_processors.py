from .models import Category


def nav_categories(request):
    """Makes the category list available to every template (for the nav bar)
    without needing every view to pass it explicitly."""
    return {"nav_categories": Category.objects.all()}
