"""Product management: business logic only (no input/print here)."""

from dataclasses import dataclass
from datetime import date, datetime

from data_manager import load_json, save_json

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

    def to_dict(self):
        """Convert to a JSON-friendly dictionary (date stored as YYYY-MM-DD text)."""
        return {
            "product_id": self.product_id,
            "name": self.name,
            "brand": self.brand,
            "category": self.category,
            "price": self.price,
            "quantity": self.quantity,
            "expiry_date": self.expiry_date.strftime(DATE_FORMAT),
        }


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
        raise ValueError("Invalid date. Use the format YYYY-MM-DD (e.g. 2027-05-30).")


_VALIDATORS = {
    "name": lambda v: validate_text(v, "Name"),
    "brand": lambda v: validate_text(v, "Brand"),
    "category": validate_category,
    "price": validate_price,
    "quantity": validate_quantity,
    "expiry_date": validate_expiry_date,
}


def build_product(product_id, name, brand, category, price, quantity, expiry_date):
    """Validate every field and return a Product (single place for these rules)."""
    return Product(
        product_id=validate_text(product_id, "Product ID"),
        name=validate_text(name, "Name"),
        brand=validate_text(brand, "Brand"),
        category=validate_category(category),
        price=validate_price(price),
        quantity=validate_quantity(quantity),
        expiry_date=validate_expiry_date(expiry_date),
    )


# ---------- Manager ----------

class ProductManager:
    def __init__(self, storage_path=None):
        """Create a manager.

        With no `storage_path` the data lives in memory only.
        With a path, products are loaded from that JSON file at start-up
        and saved after every change.
        """
        self._products = {}  # product_id -> Product
        self._storage_path = storage_path
        if storage_path is not None:
            self._load()

    # ----- persistence -----

    def _load(self):
        records = load_json(self._storage_path, default=[])
        if not isinstance(records, list):
            raise ValueError(f"Data file '{self._storage_path}' must contain a list of products.")

        for record in records:
            try:
                product = build_product(**record)
                if product.product_id in self._products:
                    raise ValueError(f"duplicate Product ID '{product.product_id}'")
            except (TypeError, ValueError) as error:
                raise ValueError(f"Invalid record in '{self._storage_path}': {error}") from error
            self._products[product.product_id] = product

    def _save(self):
        if self._storage_path is not None:
            save_json(self._storage_path, [p.to_dict() for p in self._products.values()])

    # ----- operations -----

    def add_product(self, product_id, name, brand, category, price, quantity, expiry_date):
        product = build_product(product_id, name, brand, category, price, quantity, expiry_date)
        if product.product_id in self._products:
            raise ValueError(f"Product ID '{product.product_id}' already exists.")

        self._products[product.product_id] = product
        self._save()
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
        self._save()
        return product

    def delete_product(self, product_id):
        product = self.get_product_by_id(product_id)
        del self._products[product.product_id]
        self._save()
        return product