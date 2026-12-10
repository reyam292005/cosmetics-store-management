"""Tests for saving and loading products with ProductManager(storage_path=...)."""

import json
from datetime import date

import pytest

from product_manager import ProductManager


@pytest.fixture
def storage_file(tmp_path):
    """Path of a products file that does not exist yet (each test gets its own)."""
    return tmp_path / "data" / "products.json"


@pytest.fixture
def valid_product():
    return {
        "product_id": "P001",
        "name": "Rose Cream",
        "brand": "Nivea",
        "category": "Skincare",
        "price": 120.5,
        "quantity": 10,
        "expiry_date": "2027-05-30",
    }


def test_added_product_survives_restart(storage_file, valid_product):
    ProductManager(storage_file).add_product(**valid_product)

    reloaded = ProductManager(storage_file)  # simulates restarting the app

    products = reloaded.get_all_products()
    assert len(products) == 1
    assert products[0].name == "Rose Cream"
    assert products[0].price == 120.5
    assert products[0].expiry_date == date(2027, 5, 30)


def test_updated_product_survives_restart(storage_file, valid_product):
    manager = ProductManager(storage_file)
    manager.add_product(**valid_product)
    manager.update_product("P001", quantity="3")

    reloaded = ProductManager(storage_file)

    assert reloaded.get_product_by_id("P001").quantity == 3


def test_deleted_product_stays_deleted_after_restart(storage_file, valid_product):
    manager = ProductManager(storage_file)
    manager.add_product(**valid_product)
    manager.delete_product("P001")

    assert ProductManager(storage_file).get_all_products() == []


def test_expiry_date_is_stored_as_text(storage_file, valid_product):
    ProductManager(storage_file).add_product(**valid_product)

    saved = json.loads(storage_file.read_text(encoding="utf-8"))

    assert saved[0]["expiry_date"] == "2027-05-30"


def test_missing_file_starts_empty_and_is_not_created_early(storage_file):
    manager = ProductManager(storage_file)

    assert manager.get_all_products() == []
    assert not storage_file.exists()


def test_empty_file_starts_empty(storage_file):
    storage_file.parent.mkdir(parents=True)
    storage_file.write_text("", encoding="utf-8")  # same as the empty data/products.json

    assert ProductManager(storage_file).get_all_products() == []


def test_corrupted_file_raises_and_is_not_overwritten(storage_file):
    storage_file.parent.mkdir(parents=True)
    storage_file.write_text("{broken", encoding="utf-8")

    with pytest.raises(ValueError, match="not valid JSON"):
        ProductManager(storage_file)

    assert storage_file.read_text(encoding="utf-8") == "{broken"


def test_file_with_invalid_record_is_rejected(storage_file):
    storage_file.parent.mkdir(parents=True)
    bad_record = {
        "product_id": "P001", "name": "Rose Cream", "brand": "Nivea",
        "category": "Skincare", "price": -5, "quantity": 1, "expiry_date": "2027-05-30",
    }
    storage_file.write_text(json.dumps([bad_record]), encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid record"):
        ProductManager(storage_file)


def test_file_with_duplicate_ids_is_rejected(storage_file, valid_product):
    storage_file.parent.mkdir(parents=True)
    record = dict(valid_product)
    storage_file.write_text(json.dumps([record, record]), encoding="utf-8")

    with pytest.raises(ValueError, match="duplicate"):
        ProductManager(storage_file)


def test_rejected_add_does_not_write_the_file(storage_file, valid_product):
    manager = ProductManager(storage_file)
    valid_product["price"] = -1

    with pytest.raises(ValueError):
        manager.add_product(**valid_product)

    assert not storage_file.exists()