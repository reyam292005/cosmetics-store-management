"""Tests for product_manager.py.

Each test follows Arrange / Act / Assert and is independent: the `manager`
fixture creates a fresh, empty ProductManager for every test.
"""

from datetime import date

import pytest

from product_manager import ProductManager


# ---------- Fixtures ----------

@pytest.fixture
def manager():
    """A fresh, empty ProductManager (no shared state between tests)."""
    return ProductManager()


@pytest.fixture
def valid_product():
    """Valid arguments for add_product; tests override single fields."""
    return {
        "product_id": "P001",
        "name": "Rose Cream",
        "brand": "Nivea",
        "category": "Skincare",
        "price": 120.5,
        "quantity": 10,
        "expiry_date": "2027-05-30",
    }


@pytest.fixture
def manager_with_product(manager, valid_product):
    """A manager that already contains one product (P001)."""
    manager.add_product(**valid_product)
    return manager


# ---------- Add: normal cases ----------

def test_add_product_stores_all_fields(manager, valid_product):
    product = manager.add_product(**valid_product)

    assert product.product_id == "P001"
    assert product.name == "Rose Cream"
    assert product.brand == "Nivea"
    assert product.category == "Skincare"
    assert product.price == 120.5
    assert product.quantity == 10
    assert product.expiry_date == date(2027, 5, 30)
    assert len(manager.get_all_products()) == 1


def test_add_product_trims_spaces_and_normalizes_category(manager, valid_product):
    valid_product["name"] = "  Rose Cream  "
    valid_product["category"] = "skincare"

    product = manager.add_product(**valid_product)

    assert product.name == "Rose Cream"
    assert product.category == "Skincare"


def test_add_product_allows_zero_quantity(manager, valid_product):
    valid_product["quantity"] = 0

    product = manager.add_product(**valid_product)

    assert product.quantity == 0


# ---------- Add: invalid input ----------

@pytest.mark.parametrize("bad_name", ["", "   ", None])
def test_add_product_rejects_empty_name(manager, valid_product, bad_name):
    valid_product["name"] = bad_name

    with pytest.raises(ValueError, match="Name cannot be empty"):
        manager.add_product(**valid_product)

    assert manager.get_all_products() == []


@pytest.mark.parametrize("bad_price", [0, -5, "-1", "abc", None])
def test_add_product_rejects_invalid_price(manager, valid_product, bad_price):
    valid_product["price"] = bad_price

    with pytest.raises(ValueError):
        manager.add_product(**valid_product)


@pytest.mark.parametrize("bad_quantity", [-1, 2.5, "abc", None])
def test_add_product_rejects_invalid_quantity(manager, valid_product, bad_quantity):
    valid_product["quantity"] = bad_quantity

    with pytest.raises(ValueError):
        manager.add_product(**valid_product)


@pytest.mark.parametrize("bad_date", ["30-01-2027", "2027/01/30", "2027-13-01", "2027-02-30", "", "tomorrow"])
def test_add_product_rejects_invalid_date(manager, valid_product, bad_date):
    valid_product["expiry_date"] = bad_date

    with pytest.raises(ValueError, match="Invalid date"):
        manager.add_product(**valid_product)


def test_add_product_rejects_unknown_category(manager, valid_product):
    valid_product["category"] = "Electronics"

    with pytest.raises(ValueError, match="Invalid category"):
        manager.add_product(**valid_product)


def test_add_product_rejects_duplicate_id(manager_with_product, valid_product):
    valid_product["name"] = "Another Name"

    with pytest.raises(ValueError, match="already exists"):
        manager_with_product.add_product(**valid_product)

    assert len(manager_with_product.get_all_products()) == 1


# ---------- Search / get ----------

def test_search_by_partial_name_is_case_insensitive(manager_with_product):
    results = manager_with_product.search_products("ROSE")

    assert [p.product_id for p in results] == ["P001"]


def test_search_by_exact_id(manager_with_product):
    results = manager_with_product.search_products("p001")

    assert [p.product_id for p in results] == ["P001"]


def test_search_nonexistent_product_returns_empty_list(manager_with_product):
    assert manager_with_product.search_products("xyz") == []


def test_search_with_empty_text_raises(manager_with_product):
    with pytest.raises(ValueError):
        manager_with_product.search_products("   ")


def test_get_product_by_id_nonexistent_raises(manager):
    with pytest.raises(ValueError, match="not found"):
        manager.get_product_by_id("NOPE")


# ---------- Update ----------

def test_update_product_changes_fields(manager_with_product):
    updated = manager_with_product.update_product("P001", price="99.9", quantity="4")

    assert updated.price == 99.9
    assert updated.quantity == 4
    assert updated.name == "Rose Cream"  # untouched fields stay the same


def test_update_product_with_invalid_value_changes_nothing(manager_with_product):
    with pytest.raises(ValueError):
        manager_with_product.update_product("P001", price="150", quantity="-3")

    product = manager_with_product.get_product_by_id("P001")
    assert product.price == 120.5  # valid change was NOT applied
    assert product.quantity == 10


def test_update_product_rejects_unknown_field(manager_with_product):
    with pytest.raises(ValueError, match="cannot be updated"):
        manager_with_product.update_product("P001", color="red")


def test_update_nonexistent_product_raises(manager):
    with pytest.raises(ValueError, match="not found"):
        manager.update_product("NOPE", price=10)


# ---------- Delete ----------

def test_delete_product_removes_it(manager_with_product):
    deleted = manager_with_product.delete_product("P001")

    assert deleted.product_id == "P001"
    assert manager_with_product.get_all_products() == []


def test_delete_nonexistent_product_raises(manager):
    with pytest.raises(ValueError, match="not found"):
        manager.delete_product("NOPE")