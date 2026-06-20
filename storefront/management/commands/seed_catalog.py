from decimal import Decimal

from django.core.management.base import BaseCommand

from storefront.models import Category, Product


CATALOG = [
    ("Ceramics", "Hand-thrown stoneware, fired in small batches.", [
        ("Stoneware Mug", "240ml mug with a matte glaze, slightly different every time.", "29.00", "CER-MUG-01", True, True),
        ("Footed Bowl", "Wide bowl on a low foot, good for soup or salad.", "48.00", "CER-BWL-02", True, True),
        ("Carafe & Cup Set", "A bedside carafe with a matching cup that sits as a lid.", "62.00", "CER-CAR-03", False, False),
    ]),
    ("Tools", "Things made to be used for a very long time.", [
        ("Carbon Steel Paring Knife", "Forged blade, walnut handle, takes a sharp edge easily.", "85.00", "TLS-KNF-01", True, True),
        ("Canvas Tool Roll", "Holds six tools, waxed canvas, brass buckle.", "54.00", "TLS-ROL-02", True, True),
        ("Brass Bottle Opener", "Solid brass, develops a patina with use.", "22.00", "TLS-OPN-03", False, True),
    ]),
    ("Paper", "Notebooks and stationery for daily use.", [
        ("Field Notebook", "96 pages, dot grid, lays flat when open.", "14.00", "PPR-NTB-01", True, True),
        ("Letterpress Card Set", "Set of eight blank cards, letterpress-printed.", "26.00", "PPR-CRD-02", True, True),
    ]),
    ("Table", "For the table — linens, boards, and serving pieces.", [
        ("Linen Napkin Set", "Set of four, stonewashed for softness.", "38.00", "TBL-NAP-01", True, True),
        ("Olive Wood Board", "End-grain board, food-safe oil finish.", "58.00", "TBL-BRD-02", True, True),
        ("Cast Iron Trivet", "Simple geometric trivet, raw cast finish.", "24.00", "TBL-TRV-03", False, True),
    ]),
]


class Command(BaseCommand):
    help = "Seeds the catalog with sample categories and products."

    def handle(self, *args, **options):
        created_categories = 0
        created_products = 0

        for order, (cat_name, cat_desc, products) in enumerate(CATALOG):
            category, was_created = Category.objects.get_or_create(
                name=cat_name,
                defaults={"description": cat_desc, "display_order": order},
            )
            if was_created:
                created_categories += 1

            for i, (name, desc, price, sku, in_stock, featured) in enumerate(products):
                _, was_created = Product.objects.get_or_create(
                    sku=sku,
                    defaults={
                        "category": category,
                        "name": name,
                        "description": desc,
                        "price": Decimal(price),
                        "in_stock": in_stock,
                        "is_featured": featured,
                    },
                )
                if was_created:
                    created_products += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete: {created_categories} categories, {created_products} products created."
            )
        )
