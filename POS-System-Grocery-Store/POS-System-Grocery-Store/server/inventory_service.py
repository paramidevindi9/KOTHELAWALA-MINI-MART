"""
inventory_service.py - Business logic for the POS system

Provides core operations:
- Adding items to inventory
- Searching items by name
- Creating customer bills
- Generating stock and sales reports

Demonstrates error handling, input validation, and service layer pattern.
"""

from datetime import datetime

from server.models import Item, BillItem, Bill
from server import data_manager


class InventoryService:
    """Service class that manages inventory and billing operations."""

    def __init__(self):
        """Initialize the service and load existing inventory."""
        self._inventory = {}  # Dictionary: item_name (lowercase) -> Item object
        self._load_inventory()

    def _load_inventory(self):
        """Load inventory items from persistent storage."""
        try:
            items_data = data_manager.load_inventory()
            for item_data in items_data:
                item = Item.from_dict(item_data)
                self._inventory[item.name.lower()] = item
        except Exception as e:
            print(f"Warning: Could not load inventory: {e}")
            self._inventory = {}

    def _save_inventory(self):
        """Save current inventory to persistent storage."""
        try:
            items_data = [item.to_dict() for item in self._inventory.values()]
            data_manager.save_inventory(items_data)
        except IOError as e:
            raise IOError(f"Failed to save inventory: {e}")

    # --- Item Management ---

    def add_item(self, name, price_per_unit, unit_type, stock_quantity):
        """
        Add a new item to the inventory.

        Args:
            name (str): Item name
            price_per_unit (float): Price per unit
            unit_type (str): Unit of measurement
            stock_quantity (float): Initial stock quantity

        Returns:
            Item: The newly created Item

        Raises:
            ValueError: If item already exists or validation fails
        """
        # Check for duplicate (case-insensitive)
        clean_name = name.strip().title()
        if clean_name.lower() in self._inventory:
            raise ValueError(
                f"Item '{clean_name}' already exists in inventory. "
                f"Use update stock to modify quantity."
            )

        # Create item — Item constructor handles validation
        new_item = Item(name, price_per_unit, unit_type, stock_quantity)

        # Add to inventory and save
        self._inventory[new_item.name.lower()] = new_item
        self._save_inventory()

        return new_item

    def update_item_stock(self, name, additional_stock):
        """
        Add more stock to an existing item.

        Args:
            name (str): Item name
            additional_stock (float): Quantity to add

        Raises:
            ValueError: If item not found or invalid quantity
        """
        item = self._find_item(name)
        item.add_stock(additional_stock)
        self._save_inventory()

    def update_item_price(self, name, new_price):
        """
        Update the price of an existing item.

        Args:
            name (str): Item name
            new_price (float): New price per unit

        Raises:
            ValueError: If item not found or invalid price
        """
        item = self._find_item(name)
        item.price_per_unit = new_price
        self._save_inventory()

    # --- Search ---

    def search_item(self, search_term):
        """
        Search for items by name (case-insensitive partial match).

        Args:
            search_term (str): Search term

        Returns:
            list[Item]: List of matching items

        Raises:
            ValueError: If search term is empty
        """
        if not search_term or not search_term.strip():
            raise ValueError("Search term cannot be empty.")

        search_lower = search_term.strip().lower()

        # Find all items whose name contains the search term
        results = [
            item for name_key, item in self._inventory.items()
            if search_lower in name_key
        ]

        return results

    def get_item(self, name):
        """
        Get a specific item by exact name.

        Args:
            name (str): Item name

        Returns:
            Item: The matching item

        Raises:
            ValueError: If item not found
        """
        return self._find_item(name)

    # --- Billing ---

    def create_bill(self, purchased_items):
        """
        Create a customer bill.

        Args:
            purchased_items (list[dict]): List of dicts with keys:
                - "item_name" (str): Name of the item
                - "quantity" (float): Quantity purchased

        Returns:
            Bill: The completed bill

        Raises:
            ValueError: If no items provided, item not found, or insufficient stock
        """
        if not purchased_items:
            raise ValueError("Cannot create a bill with no items.")

        # Validate all items BEFORE deducting any stock
        validated_items = []
        for purchase in purchased_items:
            item_name = purchase.get("item_name", "").strip()
            quantity = purchase.get("quantity", 0)

            if not item_name:
                raise ValueError("Item name cannot be empty in bill.")

            try:
                quantity = float(quantity)
            except (TypeError, ValueError):
                raise ValueError(f"Invalid quantity for '{item_name}'.")

            if quantity <= 0:
                raise ValueError(f"Quantity for '{item_name}' must be greater than zero.")

            # Find the item in inventory
            item = self._find_item(item_name)

            # Check stock
            if quantity > item.stock_quantity:
                raise ValueError(
                    f"Insufficient stock for '{item.name}'. "
                    f"Available: {item.stock_quantity} {item.unit_type}, "
                    f"Requested: {quantity} {item.unit_type}"
                )

            validated_items.append((item, quantity))

        # All validations passed — now create the bill
        bill = Bill()

        for item, quantity in validated_items:
            # Deduct stock
            item.deduct_stock(quantity)

            # Create bill item
            bill_item = BillItem(
                item_name=item.name,
                quantity=quantity,
                unit_type=item.unit_type,
                unit_price=item.price_per_unit
            )
            bill.add_item(bill_item)

        # Save updated inventory and record the sale
        self._save_inventory()
        data_manager.append_sale(bill.to_dict())

        return bill

    # --- Reports ---

    def get_stock_report(self):
        """
        Get current stock levels for all items.

        Returns:
            list[dict]: List of item details with stock info
        """
        report = []
        for item in sorted(self._inventory.values(), key=lambda x: x.name):
            report.append({
                "name": item.name,
                "price_per_unit": item.price_per_unit,
                "unit_type": item.unit_type,
                "stock_quantity": item.stock_quantity,
                "stock_value": round(item.price_per_unit * item.stock_quantity, 2)
            })
        return report

    def get_daily_sales_summary(self, date=None):
        """
        Get sales summary for a specific date (defaults to today).

        Args:
            date (str, optional): Date string in "YYYY-MM-DD" format. Defaults to today.

        Returns:
            dict: Summary containing:
                - "date": Date string
                - "total_bills": Number of bills
                - "total_revenue": Total revenue
                - "bills": List of bill summaries
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        try:
            all_sales = data_manager.load_sales()
        except IOError:
            all_sales = []

        # Filter bills for the given date
        daily_bills = []
        total_revenue = 0.0

        for bill_data in all_sales:
            bill_date = bill_data.get("date_time", "")[:10]  # Extract YYYY-MM-DD
            if bill_date == date:
                daily_bills.append(bill_data)
                total_revenue += bill_data.get("grand_total", 0.0)

        return {
            "date": date,
            "total_bills": len(daily_bills),
            "total_revenue": round(total_revenue, 2),
            "bills": daily_bills
        }

    def get_all_items(self):
        """
        Get all items in inventory.

        Returns:
            list[Item]: List of all items
        """
        return list(self._inventory.values())

    # --- Private Helper ---

    def _find_item(self, name):
        """
        Find an item by name (case-insensitive exact match).

        Args:
            name (str): Item name

        Returns:
            Item: The matching item

        Raises:
            ValueError: If item not found
        """
        if not name or not name.strip():
            raise ValueError("Item name cannot be empty.")

        clean_name = name.strip().lower()

        if clean_name not in self._inventory:
            raise ValueError(f"Item '{name.strip()}' not found in inventory.")

        return self._inventory[clean_name]
