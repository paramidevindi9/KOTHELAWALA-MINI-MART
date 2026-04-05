"""
data_manager.py - JSON file-based data persistence

Handles reading and writing inventory and sales data to JSON files.
Demonstrates file I/O operations and error handling.
"""

import json
import os

# Base directory for data files (relative to project root)
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

INVENTORY_FILE = os.path.join(DATA_DIR, "inventory.json")
SALES_FILE = os.path.join(DATA_DIR, "sales.json")


def _ensure_data_directory():
    """Create the data directory if it doesn't exist."""
    try:
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
    except OSError as e:
        raise IOError(f"Failed to create data directory: {e}")


def _read_json_file(filepath):
    """
    Read and parse a JSON file.

    Args:
        filepath (str): Path to the JSON file

    Returns:
        list or dict: Parsed JSON data, or empty list if file doesn't exist

    Raises:
        IOError: If file cannot be read
    """
    _ensure_data_directory()

    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data
    except json.JSONDecodeError:
        # File is corrupted or empty — return empty list
        print(f"Warning: '{filepath}' contains invalid JSON. Starting fresh.")
        return []
    except IOError as e:
        raise IOError(f"Error reading file '{filepath}': {e}")


def _write_json_file(filepath, data):
    """
    Write data to a JSON file.

    Args:
        filepath (str): Path to the JSON file
        data (list or dict): Data to write

    Raises:
        IOError: If file cannot be written
    """
    _ensure_data_directory()

    try:
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
    except IOError as e:
        raise IOError(f"Error writing file '{filepath}': {e}")


# --- Inventory Operations ---

def load_inventory():
    """
    Load inventory items from JSON file.

    Returns:
        list[dict]: List of item dictionaries
    """
    return _read_json_file(INVENTORY_FILE)


def save_inventory(items_data):
    """
    Save inventory items to JSON file.

    Args:
        items_data (list[dict]): List of item dictionaries to save
    """
    if not isinstance(items_data, list):
        raise TypeError("Inventory data must be a list of item dictionaries.")
    _write_json_file(INVENTORY_FILE, items_data)


# --- Sales Operations ---

def load_sales():
    """
    Load sales records from JSON file.

    Returns:
        list[dict]: List of bill dictionaries
    """
    return _read_json_file(SALES_FILE)


def save_sales(sales_data):
    """
    Save sales records to JSON file.

    Args:
        sales_data (list[dict]): List of bill dictionaries to save
    """
    if not isinstance(sales_data, list):
        raise TypeError("Sales data must be a list of bill dictionaries.")
    _write_json_file(SALES_FILE, sales_data)


def append_sale(bill_data):
    """
    Append a single sale (bill) to the sales file.

    Args:
        bill_data (dict): Bill dictionary to append
    """
    if not isinstance(bill_data, dict):
        raise TypeError("Bill data must be a dictionary.")

    sales = load_sales()
    sales.append(bill_data)
    save_sales(sales)
