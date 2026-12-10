"""Console interface for the Cosmetics Store Management System."""

from pathlib import Path

from inventory_manager import InventoryManager
from product_manager import CATEGORIES, DATE_FORMAT, ProductManager

# Stored next to main.py, so the app works no matter where it is started from.
PRODUCTS_FILE = Path(__file__).parent / "data" / "products.json"


def print_products(products):
    if not products:
        print("No products found.")
        return
    header = f"{'ID':<8}{'Name':<22}{'Brand':<14}{'Category':<12}{'Price':>9}{'Qty':>6}  {'Expiry':<10}"
    print(header)
    print("-" * len(header))
    for p in products:
        print(
            f"{p.product_id:<8}{p.name:<22}{p.brand:<14}{p.category:<12}"
            f"{p.price:>9.2f}{p.quantity:>6}  {p.expiry_date.strftime(DATE_FORMAT):<10}"
        )


def print_product_details(p):
    print(f"ID:       {p.product_id}")
    print(f"Name:     {p.name}")
    print(f"Brand:    {p.brand}")
    print(f"Category: {p.category}")
    print(f"Price:    {p.price:.2f}")
    print(f"Quantity: {p.quantity}")
    print(f"Expiry:   {p.expiry_date.strftime(DATE_FORMAT)}")


def add_product_ui(manager):
    print("\n--- Add Product ---")
    product_id = input("Product ID: ")
    name = input("Name: ")
    brand = input("Brand: ")
    print(f"Categories: {', '.join(CATEGORIES)}")
    category = input("Category: ")
    price = input("Price: ")
    quantity = input("Quantity: ")
    expiry = input(f"Expiry date (YYYY-MM-DD): ")
    try:
        product = manager.add_product(product_id, name, brand, category, price, quantity, expiry)
        print(f"Product '{product.name}' added successfully.")
    except ValueError as error:
        print(f"Error: {error}")


def view_all_ui(manager):
    print("\n--- All Products ---")
    print_products(manager.get_all_products())


def search_ui(manager):
    print("\n--- Search Products ---")
    try:
        print_products(manager.search_products(input("Enter ID or name: ")))
    except ValueError as error:
        print(f"Error: {error}")


def details_ui(manager):
    print("\n--- Product Details ---")
    try:
        print_product_details(manager.get_product_by_id(input("Product ID: ")))
    except ValueError as error:
        print(f"Error: {error}")


def update_ui(manager):
    print("\n--- Update Product ---")
    product_id = input("Product ID: ")
    try:
        manager.get_product_by_id(product_id)
    except ValueError as error:
        print(f"Error: {error}")
        return

    print("Press Enter to keep the current value.")
    prompts = [
        ("name", "New name: "),
        ("brand", "New brand: "),
        ("category", f"New category ({', '.join(CATEGORIES)}): "),
        ("price", "New price: "),
        ("quantity", "New quantity: "),
        ("expiry_date", f"New expiry date (YYYY-MM-DD): "),
    ]
    changes = {}
    for field, text in prompts:
        value = input(text)
        if value.strip():
            changes[field] = value
    try:
        manager.update_product(product_id, **changes)
        print("Product updated successfully.")
    except ValueError as error:
        print(f"Error: {error}")


def delete_ui(manager):
    print("\n--- Delete Product ---")
    product_id = input("Product ID: ")
    if input("Are you sure? (y/n): ").strip().lower() != "y":
        print("Deletion cancelled.")
        return
    try:
        product = manager.delete_product(product_id)
        print(f"Product '{product.name}' deleted.")
    except ValueError as error:
        print(f"Error: {error}")


def view_stock_ui(inventory):
    print("\n--- Current Stock ---")
    print_products(inventory.get_stock_report())


def change_stock_ui(title, operation):
    """Shared screen for increasing and decreasing stock."""
    print(f"\n--- {title} ---")
    product_id = input("Product ID: ")
    amount = input("Amount: ")
    try:
        product = operation(product_id, amount)
        print(f"Stock of '{product.name}' is now {product.quantity}.")
    except ValueError as error:
        print(f"Error: {error}")


def low_stock_ui(inventory):
    print("\n--- Low-Stock Products ---")
    print_products(inventory.get_low_stock_products())


def out_of_stock_ui(inventory):
    print("\n--- Out-of-Stock Products ---")
    print_products(inventory.get_out_of_stock_products())


def main():
    try:
        manager = ProductManager(storage_path=PRODUCTS_FILE)
    except ValueError as error:
        print(f"Cannot load product data: {error}")
        print("Fix or remove the data file, then start the program again.")
        return
    inventory = InventoryManager(manager)
    actions = {
        "1": lambda: add_product_ui(manager),
        "2": lambda: view_all_ui(manager),
        "3": lambda: search_ui(manager),
        "4": lambda: details_ui(manager),
        "5": lambda: update_ui(manager),
        "6": lambda: delete_ui(manager),
        "7": lambda: view_stock_ui(inventory),
        "8": lambda: change_stock_ui("Increase Stock", inventory.increase_stock),
        "9": lambda: change_stock_ui("Decrease Stock", inventory.decrease_stock),
        "10": lambda: low_stock_ui(inventory),
        "11": lambda: out_of_stock_ui(inventory),
    }
    while True:
        print("\n=== Cosmetics Store ===")
        print("1. Add product")
        print("2. View all products")
        print("3. Search product (ID or name)")
        print("4. View product details")
        print("5. Update product")
        print("6. Delete product")
        print("7. View current stock")
        print("8. Increase stock")
        print("9. Decrease stock")
        print("10. Low-stock products")
        print("11. Out-of-stock products")
        print("0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action:
            try:
                action()
            except OSError as error:
                print(f"File error: could not read or write product data ({error}).")
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()