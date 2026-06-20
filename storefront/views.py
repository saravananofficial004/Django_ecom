from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Category, Product


def home(request):
    featured = Product.objects.filter(is_featured=True, in_stock=True).select_related("category")[:5]
    latest = Product.objects.filter(in_stock=True).select_related("category")[:9]
    categories = Category.objects.all()
    return render(
        request,
        "storefront/home.html",
        {
            "featured": featured,
            "latest": latest,
            "categories": categories,
        },
    )


def product_list(request):
    products = Product.objects.select_related("category").all()
    categories = Category.objects.all()

    query = request.GET.get("q", "").strip()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    category_slug = request.GET.get("category", "").strip()
    active_category = None
    if category_slug:
        active_category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=active_category)

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "storefront/product_list.html",
        {
            "page_obj": page_obj,
            "categories": categories,
            "active_category": active_category,
            "query": query,
        },
    )


def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    products = Product.objects.filter(category=category).select_related("category")
    categories = Category.objects.all()

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "storefront/product_list.html",
        {
            "page_obj": page_obj,
            "categories": categories,
            "active_category": category,
            "query": "",
        },
    )


def product_detail(request, slug):
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    related = (
        Product.objects.filter(category=product.category, in_stock=True)
        .exclude(pk=product.pk)
        .select_related("category")[:4]
    )
    return render(
        request,
        "storefront/product_detail.html",
        {"product": product, "related": related},
    )
