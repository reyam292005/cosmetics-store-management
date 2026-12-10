# Cosmetics Store Management System

A Python console application for managing a cosmetics shop.
Built as a practical project for the Software Maintenance and Evolution course.

## Current features

- Product management with validation: add, view, search, update and delete products (stored in JSON)
- Validation of names, prices, quantities, categories and expiry dates
- Local data storage in a JSON file (`data/products.json`)

## Requirements

- Python 3
- PyTest (see `requirements.txt`)

## Run the application

```powershell
python main.py
```

## Run the tests

```powershell
python -m pytest
```