"""Inventory management: stock levels and stock changes.

Works on top of ProductManager, so validation and saving to the JSON
file are reused instead of duplicated.
"""

from product_manager import validate_quantity

DEFAULT_LOW_STOCK_THRESHOLD = 5


def validate_amount(value):
    """An amount to add or remove must be a whole number greater than zero."""
    try:
        amount = validate_quantity(value)
    except ValueError:
        raise ValueError("Amount must be a whole number greater than zero.")
    if amount == 0:
        raise ValueError("Amount must be a whole number greater than zero.")
    return amount


def validate_threshold(value):
    """The low-stock threshold must be a whole number >= 0."""
    try:
        return validate_quantity(value)
    except ValueError:
        raise ValueError("Low-stock threshold must be a whole number, zero or more.")


class InventoryManager:
    def __init__(self, product_manager, low_stock_threshold=DEFAULT_LOW_STOCK_THRESHOLD):
        self._products = product_manager
        self._low_stock_threshold = validate_threshold(low_stock_threshold)

    def get_stock(self, product_id):
        """Current quantity of one product (ValueError if it does not exist)."""
        return self._products.get_product_by_id(product_id).quantity

    def get_stock_report(self):
        """All products, so the caller can show the current stock of each."""
        return self._products.get_all_products()

    def increase_stock(self, product_id, amount):
        """Add stock (e.g. after a purchase). Returns the updated product."""
        amount = validate_amount(amount)
        new_quantity = self.get_stock(product_id) + amount
        return self._products.update_product(product_id, quantity=new_quantity)

    def decrease_stock(self, product_id, amount):
        """Remove stock (e.g. after a sale). Cannot remove more than is available."""
        amount = validate_amount(amount)
        product = self._products.get_product_by_id(product_id)
        if amount > product.quantity:
            raise ValueError(
                f"Not enough stock for '{product.name}': "
                f"available {product.quantity}, requested {amount}."
            )
        return self._products.update_product(product_id, quantity=product.quantity - amount)

    def get_low_stock_products(self, threshold=None):
        """Products with 1..threshold items left (out-of-stock products are excluded)."""
        limit = self._low_stock_threshold if threshold is None else validate_threshold(threshold)
        return [p for p in self._products.get_all_products() if 0 < p.quantity <= limit]

    def get_out_of_stock_products(self):
        return [p for p in self._products.get_all_products() if p.quantity == 0]