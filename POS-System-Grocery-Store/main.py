"""
Kothalawala Mini Mart - POS System
===================================
Main entry point for the application.

A Point of Sale system for a small grocery shop
selling vegetables and fruits.

Features:
- Add items to inventory (name, price, unit type, stock)
- Search items by name
- Create customer bills with automatic stock deduction
- View stock reports and daily sales summary

Technical: Python + Tkinter + JSON file storage
"""

from client.app import run_app


def main():
    """Application entry point."""
    print("=" * 50)
    print("  Kothalawala Mini Mart - POS System")
    print("  Starting application...")
    print("=" * 50)

    try:
        run_app()
    except Exception as e:
        print(f"\n[ERROR] Application failed to start: {e}")
        print("Please ensure you are running from the project root directory.")
        raise


if __name__ == "__main__":
    main()
