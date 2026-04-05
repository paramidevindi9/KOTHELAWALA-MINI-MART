# POS System - Kothalawala Mini Mart (Python)

A Point of Sale system for a small grocery shop selling vegetables and fruits.  
Built with **Python + Tkinter + JSON** file storage.

## Features

1. **Add Items** — Add item name, price per unit, unit type (kg/piece/bunch/etc.), and stock quantity
2. **Search Items** — Search for items by name (case-insensitive) and view pricing
3. **Create Bills** — Enter item name and quantity purchased, calculate total cost, and deduct from stock
4. **Reports** — View current stock levels and daily sales summary

## How to Run

```bash
python main.py
```

> **Requirements:** Python 3.x (Tkinter is included with standard Python installation)

## Project Structure

```
POS-System-Grocery-Store/
├── main.py                      # Entry point
├── data/                        # Auto-created JSON data files
│   ├── inventory.json
│   └── sales.json
├── server/
│   ├── __init__.py
│   ├── models.py                # Item, BillItem, Bill classes (OOP)
│   ├── data_manager.py          # JSON file I/O with error handling
│   └── inventory_service.py     # Business logic (add/search/bill/report)
├── client/
│   ├── __init__.py
│   └── app.py                   # Tkinter GUI application
└── README.md
```

## Technical Competencies Demonstrated

| Requirement | Implementation |
|---|---|
| Fundamental Programming | Loops, conditionals, functions, file I/O, data structures |
| OOP Principles | `Item`, `Bill`, `BillItem` classes with encapsulation, properties, class/static methods |
| Error Handling | try/except blocks in file I/O, stock deduction, billing, and data validation |
| Input Validation | Type checks, range checks, empty-field checks, duplicate detection, unit type validation |