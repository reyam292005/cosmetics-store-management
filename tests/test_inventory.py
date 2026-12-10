"""Tests for inventory_manager.py.

Stock used in most tests (low-stock threshold is the default, 5):
    P001  quantity 10  -> healthy
    P002  quantity 3   -> low stock
    P003  quantity 0   -> out of stock
    P004  quantity 5   -> low stock (exactly on the threshold)
"""

import pytest

from inventory_manager import InventoryManager
from product_manager import ProductManager


def _add(manager, product_id, name, quantity):
    manager.add_product(product_id, name, "Brand", "Skincare", 10, quantity, "2027-05-30")


@pytest.fixture
def products():
    manager = ProductManager()
    _add(manager, "P001", "Rose Cream", 10)
    _add(manager, "P002", "Lip Gloss", 3)
    _add(manager, "P003", "Hair Oil", 0)
    _add(manager, "P004", "Body Lotion", 5)
    return manager


@pytest.fixture
def inventory(products):
    return InventoryManager(products)


# ---------- View stock ----------

def test_get_stock_returns_current_quantity(inventory):
    assert inventory.get_stock("P001") == 10


def test_get_stock_of_nonexistent_product_raises(inventory):
    with pytest.raises(ValueError, match="not found"):
        inventory.get_stock("NOPE")


def test_stock_report_lists_all_products(inventory):
    assert len(inventory.get_stock_report()) == 4


# ---------- Increase ----------

def test_increase_stock_adds_to_quantity(inventory):
    updated = inventory.increase_stock("P001", 5)

    assert updated.quantity == 15
    assert inventory.get_stock("P001") == 15


def test_increase_stock_accepts_text_number(inventory):
    inventory.increase_stock("P003", "7")

    assert inventory.get_stock("P003") == 7


@pytest.mark.parametrize("bad_amount", [0, -1, 2.5, "abc", None])
def test_increase_stock_rejects_invalid_amount(inventory, bad_amount):
    with pytest.raises(ValueError, match="greater than zero"):
        inventory.increase_stock("P001", bad_amount)

    assert inventory.get_stock("P001") == 10


def test_increase_stock_of_nonexistent_product_raises(inventory):
    with pytest.raises(ValueError, match="not found"):
        inventory.increase_stock("NOPE", 1)


# ---------- Decrease ----------

def test_decrease_stock_subtracts_from_quantity(inventory):
    inventory.decrease_stock("P001", 4)

    assert inventory.get_stock("P001") == 6


def test_decrease_stock_to_exactly_zero_is_allowed(inventory):
    inventory.decrease_stock("P002", 3)

    assert inventory.get_stock("P002") == 0


def test_decrease_more_than_available_raises_and_keeps_stock(inventory):
    with pytest.raises(ValueError, match="Not enough stock"):
        inventory.decrease_stock("P002", 4)

    assert inventory.get_stock("P002") == 3


def test_decrease_from_out_of_stock_product_raises(inventory):
    with pytest.raises(ValueError, match="Not enough stock"):
        inventory.decrease_stock("P003", 1)


@pytest.mark.parametrize("bad_amount", [0, -2, 1.5, "abc", None])
def test_decrease_stock_rejects_invalid_amount(inventory, bad_amount):
    with pytest.raises(ValueError, match="greater than zero"):
        inventory.decrease_stock("P001", bad_amount)

    assert inventory.get_stock("P001") == 10


def test_decrease_stock_of_nonexistent_product_raises(inventory):
    with pytest.raises(ValueError, match="not found"):
        inventory.decrease_stock("NOPE", 1)


# ---------- Low stock / out of stock ----------

def test_low_stock_includes_threshold_and_excludes_out_of_stock(inventory):
    ids = [p.product_id for p in inventory.get_low_stock_products()]

    assert sorted(ids) == ["P002", "P004"]


def test_low_stock_with_custom_threshold(inventory):
    ids = [p.product_id for p in inventory.get_low_stock_products(threshold=10)]

    assert sorted(ids) == ["P001", "P002", "P004"]


@pytest.mark.parametrize("bad_threshold", [-1, 2.5, "abc"])
def test_low_stock_rejects_invalid_threshold(inventory, bad_threshold):
    with pytest.raises(ValueError, match="threshold"):
        inventory.get_low_stock_products(threshold=bad_threshold)


def test_invalid_default_threshold_is_rejected_at_creation(products):
    with pytest.raises(ValueError, match="threshold"):
        InventoryManager(products, low_stock_threshold=-3)


def test_out_of_stock_returns_only_zero_quantity_products(inventory):
    ids = [p.product_id for p in inventory.get_out_of_stock_products()]

    assert ids == ["P003"]


def test_product_moves_from_low_stock_to_out_of_stock(inventory):
    inventory.decrease_stock("P002", 3)

    low_ids = [p.product_id for p in inventory.get_low_stock_products()]
    out_ids = [p.product_id for p in inventory.get_out_of_stock_products()]
    assert "P002" not in low_ids
    assert "P002" in out_ids


# ---------- Works together with JSON persistence ----------

def test_stock_changes_are_saved_to_the_json_file(tmp_path):
    file = tmp_path / "products.json"
    manager = ProductManager(file)
    _add(manager, "P001", "Rose Cream", 10)
    InventoryManager(manager).decrease_stock("P001", 4)

    reloaded = ProductManager(file)

    assert reloaded.get_product_by_id("P001").quantity == 6