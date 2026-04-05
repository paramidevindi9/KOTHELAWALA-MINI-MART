"""
models.py - Domain models for Kothalawala Mini Mart POS System

Demonstrates OOP principles:
- Encapsulation: Private attributes with controlled access
- Classes with clear responsibilities
- Methods for behavior and data transformation
"""

from datetime import datetime


class Item:
    """Represents a grocery item in the inventory."""

    # Valid unit types for grocery items
    VALID_UNIT_TYPES = ["kg", "g", "piece", "bunch", "packet", "liter"]

    def __init__(self, name, price_per_unit, unit_type, stock_quantity):
        """
        Initialize a new Item.

        Args:
            name (str): Name of the item (e.g., "Apple")
            price_per_unit (float): Price per unit in LKR
            unit_type (str): Unit of measurement (kg, piece, bunch, etc.)
            stock_quantity (float): Total available quantity in stock

        Raises:
            ValueError: If any input validation fails
        """
        # Input validation with descriptive error messages
        self._validate_name(name)
        self._validate_price(price_per_unit)
        self._validate_unit_type(unit_type)
        self._validate_stock(stock_quantity)

        self._name = name.strip().title()
        self._price_per_unit = round(float(price_per_unit), 2)
        self._unit_type = unit_type.lower().strip()
        self._stock_quantity = round(float(stock_quantity), 2)

    # --- Properties (Encapsulation) ---

    @property
    def name(self):
        """Get item name."""
        return self._name

    @property
    def price_per_unit(self):
        """Get price per unit."""
        return self._price_per_unit

    @price_per_unit.setter
    def price_per_unit(self, value):
        """Set price per unit with validation."""
        self._validate_price(value)
        self._price_per_unit = round(float(value), 2)

    @property
    def unit_type(self):
        """Get unit type."""
        return self._unit_type

    @property
    def stock_quantity(self):
        """Get current stock quantity."""
        return self._stock_quantity

    # --- Validation Methods ---

    @staticmethod
    def _validate_name(name):
        """Validate item name is not empty and contains only valid characters."""
        if not name or not name.strip():
            raise ValueError("Item name cannot be empty.")
        if not all(c.isalpha() or c.isspace() or c in "-'" for c in name.strip()):
            raise ValueError("Item name can only contain letters, spaces, hyphens, and apostrophes.")

    @staticmethod
    def _validate_price(price):
        """Validate price is a positive number."""
        try:
            price = float(price)
        except (TypeError, ValueError):
            raise ValueError("Price must be a valid number.")
        if price <= 0:
            raise ValueError("Price must be greater than zero.")

    @classmethod
    def _validate_unit_type(cls, unit_type):
        """Validate unit type is one of the allowed types."""
        if not unit_type or unit_type.lower().strip() not in cls.VALID_UNIT_TYPES:
            raise ValueError(
                f"Invalid unit type '{unit_type}'. "
                f"Valid types: {', '.join(cls.VALID_UNIT_TYPES)}"
            )

    @staticmethod
    def _validate_stock(stock):
        """Validate stock quantity is non-negative."""
        try:
            stock = float(stock)
        except (TypeError, ValueError):
            raise ValueError("Stock quantity must be a valid number.")
        if stock < 0:
            raise ValueError("Stock quantity cannot be negative.")

    # --- Business Methods ---

    def deduct_stock(self, quantity):
        """
        Deduct a quantity from the stock.

        Args:
            quantity (float): Quantity to deduct

        Raises:
            ValueError: If quantity is invalid or exceeds available stock
        """
        try:
            quantity = float(quantity)
        except (TypeError, ValueError):
            raise ValueError("Quantity must be a valid number.")

        if quantity <= 0:
            raise ValueError("Quantity to deduct must be greater than zero.")
        if quantity > self._stock_quantity:
            raise ValueError(
                f"Insufficient stock for '{self._name}'. "
                f"Available: {self._stock_quantity} {self._unit_type}, "
                f"Requested: {quantity} {self._unit_type}"
            )

        self._stock_quantity = round(self._stock_quantity - quantity, 2)

    def add_stock(self, quantity):
        """
        Add quantity to the stock.

        Args:
            quantity (float): Quantity to add

        Raises:
            ValueError: If quantity is invalid
        """
        try:
            quantity = float(quantity)
        except (TypeError, ValueError):
            raise ValueError("Quantity must be a valid number.")

        if quantity <= 0:
            raise ValueError("Quantity to add must be greater than zero.")

        self._stock_quantity = round(self._stock_quantity + quantity, 2)

    def to_dict(self):
        """Convert item to dictionary for JSON serialization."""
        return {
            "name": self._name,
            "price_per_unit": self._price_per_unit,
            "unit_type": self._unit_type,
            "stock_quantity": self._stock_quantity
        }

    @classmethod
    def from_dict(cls, data):
        """
        Create an Item from a dictionary.

        Args:
            data (dict): Dictionary with item data

        Returns:
            Item: New Item instance
        """
        return cls(
            name=data["name"],
            price_per_unit=data["price_per_unit"],
            unit_type=data["unit_type"],
            stock_quantity=data["stock_quantity"]
        )

    def __str__(self):
        """String representation of the item."""
        return (
            f"{self._name} - LKR {self._price_per_unit:.2f}/{self._unit_type} "
            f"(Stock: {self._stock_quantity} {self._unit_type})"
        )

    def __repr__(self):
        return f"Item(name='{self._name}', price={self._price_per_unit}, unit='{self._unit_type}', stock={self._stock_quantity})"


class BillItem:
    """Represents a single item entry in a bill."""

    def __init__(self, item_name, quantity, unit_type, unit_price):
        """
        Initialize a bill item.

        Args:
            item_name (str): Name of the purchased item
            quantity (float): Quantity purchased
            unit_type (str): Unit of measurement
            unit_price (float): Price per unit at time of purchase
        """
        self._item_name = item_name
        self._quantity = round(float(quantity), 2)
        self._unit_type = unit_type
        self._unit_price = round(float(unit_price), 2)
        self._total_price = round(self._quantity * self._unit_price, 2)

    @property
    def item_name(self):
        return self._item_name

    @property
    def quantity(self):
        return self._quantity

    @property
    def unit_type(self):
        return self._unit_type

    @property
    def unit_price(self):
        return self._unit_price

    @property
    def total_price(self):
        return self._total_price

    def to_dict(self):
        """Convert bill item to dictionary."""
        return {
            "item_name": self._item_name,
            "quantity": self._quantity,
            "unit_type": self._unit_type,
            "unit_price": self._unit_price,
            "total_price": self._total_price
        }

    @classmethod
    def from_dict(cls, data):
        """Create a BillItem from a dictionary."""
        return cls(
            item_name=data["item_name"],
            quantity=data["quantity"],
            unit_type=data["unit_type"],
            unit_price=data["unit_price"]
        )

    def __str__(self):
        return (
            f"{self._item_name}: {self._quantity} {self._unit_type} "
            f"x LKR {self._unit_price:.2f} = LKR {self._total_price:.2f}"
        )


class Bill:
    """Represents a customer bill/invoice."""

    def __init__(self, bill_id=None):
        """
        Initialize a new Bill.

        Args:
            bill_id (str, optional): Unique bill identifier. Auto-generated if not provided.
        """
        self._bill_id = bill_id or self._generate_bill_id()
        self._date_time = datetime.now()
        self._items = []
        self._grand_total = 0.0

    @property
    def bill_id(self):
        return self._bill_id

    @property
    def date_time(self):
        return self._date_time

    @property
    def items(self):
        """Return a copy of items list to maintain encapsulation."""
        return list(self._items)

    @property
    def grand_total(self):
        return self._grand_total

    @staticmethod
    def _generate_bill_id():
        """Generate a unique bill ID based on timestamp."""
        now = datetime.now()
        return f"BILL-{now.strftime('%Y%m%d-%H%M%S')}"

    def add_item(self, bill_item):
        """
        Add a BillItem to the bill.

        Args:
            bill_item (BillItem): The item to add

        Raises:
            TypeError: If argument is not a BillItem instance
        """
        if not isinstance(bill_item, BillItem):
            raise TypeError("Only BillItem instances can be added to a bill.")

        self._items.append(bill_item)
        self._calculate_total()

    def _calculate_total(self):
        """Recalculate the grand total from all bill items."""
        self._grand_total = round(
            sum(item.total_price for item in self._items), 2
        )

    def to_dict(self):
        """Convert bill to dictionary for JSON serialization."""
        return {
            "bill_id": self._bill_id,
            "date_time": self._date_time.strftime("%Y-%m-%d %H:%M:%S"),
            "items": [item.to_dict() for item in self._items],
            "grand_total": self._grand_total
        }

    @classmethod
    def from_dict(cls, data):
        """Create a Bill from a dictionary."""
        bill = cls(bill_id=data["bill_id"])
        bill._date_time = datetime.strptime(data["date_time"], "%Y-%m-%d %H:%M:%S")
        for item_data in data["items"]:
            bill._items.append(BillItem.from_dict(item_data))
        bill._calculate_total()
        return bill

    def __str__(self):
        """Formatted string representation of the bill."""
        lines = [
            "=" * 45,
            "       KOTHALAWALA MINI MART",
            "         Sales Invoice",
            "=" * 45,
            f"  Bill No  : {self._bill_id}",
            f"  Date     : {self._date_time.strftime('%Y-%m-%d %H:%M:%S')}",
            "-" * 45,
            f"  {'Item':<15} {'Qty':<8} {'Rate':<10} {'Total':<10}",
            "-" * 45,
        ]

        for item in self._items:
            lines.append(
                f"  {item.item_name:<15} "
                f"{item.quantity:<8.2f} "
                f"{item.unit_price:<10.2f} "
                f"{item.total_price:<10.2f}"
            )

        lines.extend([
            "-" * 45,
            f"  {'GRAND TOTAL':>33} LKR {self._grand_total:.2f}",
            "=" * 45,
            "     Thank you for shopping with us!",
            "=" * 45,
        ])

        return "\n".join(lines)
