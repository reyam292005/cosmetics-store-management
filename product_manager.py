"""Product management: business logic only (no input/print here)."""

from dataclasses import dataclass
from datetime import date, datetime

DATE_FORMAT = "%Y-%m-%d"
CATEGORIES = ("Skincare", "Makeup", "Haircare", "Fragrance", "Body Care")
UPDATABLE_FIELDS = ("name", "brand", "category", "price", "quantity", "expiry_date")


@dataclass
class Product:
    product_id: str
    name: str
    brand: str
    category: str
    price: float
    quantity: int
    expiry_date: date


# ---------- Validation helpers ----------

def validate_text(value, field_name):
    """Return the stripped text; reject empty or spaces-only values."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")
    return value.strip()


def validate_category(value):
    """Return the canonical category name (case-insensitive match)."""
    text = validate_text(value, "Category")
    for category in CATEGORIES:
        if category.lower() == text.lower():
            return category
    raise ValueError(f"Invalid category. Choose one of: {', '.join(CATEGORIES)}.")


def validate_price(value):
    """Price must be a number greater than zero."""
    try:
        price = float(value)
    except (TypeError, ValueError):
        raise ValueError("Price must be a number.")
    if price <= 0:
        raise ValueError("Price must be greater than zero.")
    return price


def validate_quantity(value):
    """Quantity must be a whole number >= 0."""
    if isinstance(value, (float, bool)):
        raise ValueError("Quantity must be a whole number.")
    try:
        quantity = int(value)
    except (TypeError, ValueError):
        raise ValueError("Quantity must be a whole number.")
    if quantity < 0:
        raise ValueError("Quantity cannot be negative.")
    return quantity


def validate_expiry_date(value):
    """Accept a date object or a string in YYYY-MM-DD format."""
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(str(value).strip(), DATE_FORMAT).date()
    except ValueError:
        raise ValueError(f"Invalid date. Use the format YYYY-MM-DD (e.g. 2027-05-30).")


_VALIDATORS = {
    "name": lambda v: validate_text(v, "Name"),
    "brand": lambda v: validate_text(v, "Brand"),
    "category": validate_category,
    "price": validate_price,
    "quantity": validate_quantity,
    "expiry_date": validate_expiry_date,
}


# ---------- Manager ----------

class ProductManager:
    def __init__(self):
        self._products = {}  # product_id -> Product

    def add_product(self, product_id, name, brand, category, price, quantity, expiry_date):
        product_id = validate_text(product_id, "Product ID")
        if product_id in self._products:
            raise ValueError(f"Product ID '{product_id}' already exists.")

        product = Product(
            product_id=product_id,
            name=validate_text(name, "Name"),
            brand=validate_text(brand, "Brand"),
            category=validate_category(category),
            price=validate_price(price),
            quantity=validate_quantity(quantity),
            expiry_date=validate_expiry_date(expiry_date),
        )
        self._products[product_id] = product
        return product

    def get_all_products(self):
        return list(self._products.values())

    def get_product_by_id(self, product_id):
        """Return the product, or raise ValueError if it does not exist."""
        product = self._products.get(str(product_id).strip())
        if product is None:
            raise ValueError(f"Product '{product_id}' not found.")
        return product

    def search_products(self, query):
        """Case-insensitive search by ID (exact) or name (partial)."""
        query = validate_text(query, "Search text").lower()
        return [
            p for p in self._products.values()
            if p.product_id.lower() == query or query in p.name.lower()
        ]

    def update_product(self, product_id, **changes):
        """Update fields. All changes are validated before any is applied."""
        product = self.get_product_by_id(product_id)
        if not changes:
            raise ValueError("No changes provided.")

        validated = {}
        for field, value in changes.items():
            if field not in UPDATABLE_FIELDS:
                raise ValueError(f"Field '{field}' cannot be updated.")
            validated[field] = _VALIDATORS[field](value)

        for field, value in validated.items():
            setattr(product, field, value)
        return product

    def delete_product(self, product_id):
        product = self.get_product_by_id(product_id)
        del self._products[product.product_id]
        return product