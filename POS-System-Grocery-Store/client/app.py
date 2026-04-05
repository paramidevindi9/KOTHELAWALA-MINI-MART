"""
app.py - Tkinter GUI for Kothalawala Mini Mart POS System

A tabbed interface with 4 tabs:
1. Add Item - Add new items to inventory
2. Search Item - Search for items by name
3. Create Bill - Create customer bills
4. Stock & Sales Report - View current stock and daily sales

Demonstrates GUI programming, event handling, and user interaction.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from server.inventory_service import InventoryService
from server.models import Item


class POSApplication:
    """Main POS Application GUI class."""

    # --- Color Palette ---
    COLORS = {
        "bg_dark": "#1a1a2e",
        "bg_medium": "#16213e",
        "bg_light": "#0f3460",
        "accent": "#e94560",
        "accent_hover": "#ff6b81",
        "text_primary": "#ffffff",
        "text_secondary": "#a0a0b0",
        "success": "#2ed573",
        "warning": "#ffa502",
        "error": "#ff4757",
        "table_stripe": "#1e2a4a",
        "input_bg": "#233554",
        "input_border": "#3a4f7a",
        "button_primary": "#e94560",
        "button_secondary": "#0f3460",
    }

    def __init__(self, root):
        """
        Initialize the POS application.

        Args:
            root (tk.Tk): The root Tkinter window
        """
        self._root = root
        self._service = InventoryService()

        # Bill items being added in the current bill session
        self._current_bill_items = []

        self._setup_window()
        self._setup_styles()
        self._create_widgets()

    def _setup_window(self):
        """Configure the main application window."""
        self._root.title("Kothalawala Mini Mart - POS System")
        self._root.geometry("950x700")
        self._root.minsize(850, 600)
        self._root.configure(bg=self.COLORS["bg_dark"])

        # Center the window on screen
        self._root.update_idletasks()
        x = (self._root.winfo_screenwidth() // 2) - (950 // 2)
        y = (self._root.winfo_screenheight() // 2) - (700 // 2)
        self._root.geometry(f"950x700+{x}+{y}")

    def _setup_styles(self):
        """Configure ttk styles for a modern dark theme."""
        self._style = ttk.Style()
        self._style.theme_use("clam")

        # Notebook (tabs) styling
        self._style.configure("TNotebook", background=self.COLORS["bg_dark"],
                              borderwidth=0)
        self._style.configure("TNotebook.Tab",
                              background=self.COLORS["bg_medium"],
                              foreground=self.COLORS["text_secondary"],
                              padding=[20, 10],
                              font=("Segoe UI", 11, "bold"))
        self._style.map("TNotebook.Tab",
                        background=[("selected", self.COLORS["accent"])],
                        foreground=[("selected", self.COLORS["text_primary"])])

        # Frame styling
        self._style.configure("Dark.TFrame", background=self.COLORS["bg_dark"])
        self._style.configure("Card.TFrame", background=self.COLORS["bg_medium"])

        # Label styling
        self._style.configure("Dark.TLabel",
                              background=self.COLORS["bg_dark"],
                              foreground=self.COLORS["text_primary"],
                              font=("Segoe UI", 11))
        self._style.configure("Card.TLabel",
                              background=self.COLORS["bg_medium"],
                              foreground=self.COLORS["text_primary"],
                              font=("Segoe UI", 11))
        self._style.configure("Header.TLabel",
                              background=self.COLORS["bg_dark"],
                              foreground=self.COLORS["accent"],
                              font=("Segoe UI", 18, "bold"))
        self._style.configure("SubHeader.TLabel",
                              background=self.COLORS["bg_medium"],
                              foreground=self.COLORS["text_secondary"],
                              font=("Segoe UI", 10))

        # Treeview (table) styling
        self._style.configure("Custom.Treeview",
                              background=self.COLORS["bg_medium"],
                              foreground=self.COLORS["text_primary"],
                              fieldbackground=self.COLORS["bg_medium"],
                              borderwidth=0,
                              font=("Segoe UI", 10),
                              rowheight=30)
        self._style.configure("Custom.Treeview.Heading",
                              background=self.COLORS["bg_light"],
                              foreground=self.COLORS["text_primary"],
                              font=("Segoe UI", 10, "bold"),
                              borderwidth=0)
        self._style.map("Custom.Treeview",
                        background=[("selected", self.COLORS["accent"])],
                        foreground=[("selected", self.COLORS["text_primary"])])

    def _create_styled_button(self, parent, text, command, style="primary", width=18):
        """Create a styled button with hover effects."""
        if style == "primary":
            bg = self.COLORS["button_primary"]
            hover_bg = self.COLORS["accent_hover"]
        elif style == "success":
            bg = self.COLORS["success"]
            hover_bg = "#4cd787"
        elif style == "warning":
            bg = self.COLORS["warning"]
            hover_bg = "#ffb732"
        else:
            bg = self.COLORS["button_secondary"]
            hover_bg = self.COLORS["bg_light"]

        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=("Segoe UI", 11, "bold"),
            bg=bg,
            fg=self.COLORS["text_primary"],
            activebackground=hover_bg,
            activeforeground=self.COLORS["text_primary"],
            relief="flat",
            cursor="hand2",
            width=width,
            pady=8,
            bd=0,
        )

        # Hover effects
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover_bg))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))

        return btn

    def _create_styled_entry(self, parent, **kwargs):
        """Create a styled entry widget."""
        entry = tk.Entry(
            parent,
            font=("Segoe UI", 11),
            bg=self.COLORS["input_bg"],
            fg=self.COLORS["text_primary"],
            insertbackground=self.COLORS["text_primary"],
            relief="flat",
            highlightthickness=2,
            highlightcolor=self.COLORS["accent"],
            highlightbackground=self.COLORS["input_border"],
            **kwargs
        )
        return entry

    def _create_styled_combobox(self, parent, values, **kwargs):
        """Create a styled combobox (dropdown)."""
        combo = ttk.Combobox(
            parent,
            values=values,
            state="readonly",
            font=("Segoe UI", 11),
            **kwargs
        )
        return combo

    def _create_widgets(self):
        """Create all GUI widgets."""
        # --- Header ---
        header_frame = tk.Frame(self._root, bg=self.COLORS["bg_dark"], pady=10)
        header_frame.pack(fill="x")

        title_label = tk.Label(
            header_frame,
            text="🛒  KOTHALAWALA MINI MART",
            font=("Segoe UI", 22, "bold"),
            bg=self.COLORS["bg_dark"],
            fg=self.COLORS["accent"],
        )
        title_label.pack()

        subtitle_label = tk.Label(
            header_frame,
            text="Point of Sale System — Vegetables & Fruits",
            font=("Segoe UI", 11),
            bg=self.COLORS["bg_dark"],
            fg=self.COLORS["text_secondary"],
        )
        subtitle_label.pack()

        # --- Notebook (Tabs) ---
        self._notebook = ttk.Notebook(self._root, style="TNotebook")
        self._notebook.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        # Create tab frames
        self._tab_add_item = tk.Frame(self._notebook, bg=self.COLORS["bg_dark"])
        self._tab_search = tk.Frame(self._notebook, bg=self.COLORS["bg_dark"])
        self._tab_billing = tk.Frame(self._notebook, bg=self.COLORS["bg_dark"])
        self._tab_reports = tk.Frame(self._notebook, bg=self.COLORS["bg_dark"])

        self._notebook.add(self._tab_add_item, text="  📦 Add Item  ")
        self._notebook.add(self._tab_search, text="  🔍 Search Item  ")
        self._notebook.add(self._tab_billing, text="  🧾 Create Bill  ")
        self._notebook.add(self._tab_reports, text="  📊 Reports  ")

        # Build each tab
        self._build_add_item_tab()
        self._build_search_tab()
        self._build_billing_tab()
        self._build_reports_tab()

        # Refresh reports when tab is selected
        self._notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

    # ========================================================================
    # TAB 1: ADD ITEM
    # ========================================================================

    def _build_add_item_tab(self):
        """Build the Add Item tab."""
        tab = self._tab_add_item

        # Section header
        header = tk.Label(tab, text="Add New Item to Inventory",
                          font=("Segoe UI", 16, "bold"),
                          bg=self.COLORS["bg_dark"], fg=self.COLORS["text_primary"])
        header.pack(pady=(20, 5))

        desc = tk.Label(tab, text="Enter the item details below to add it to the store inventory",
                        font=("Segoe UI", 10),
                        bg=self.COLORS["bg_dark"], fg=self.COLORS["text_secondary"])
        desc.pack(pady=(0, 15))

        # Form card
        card = tk.Frame(tab, bg=self.COLORS["bg_medium"], padx=30, pady=25)
        card.pack(padx=80, fill="x")

        # Item Name
        tk.Label(card, text="Item Name", font=("Segoe UI", 11, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).grid(
            row=0, column=0, sticky="w", pady=(0, 5))
        self._add_name_entry = self._create_styled_entry(card, width=35)
        self._add_name_entry.grid(row=1, column=0, pady=(0, 15), ipady=5, sticky="ew")

        # Price Per Unit
        tk.Label(card, text="Price Per Unit (LKR)", font=("Segoe UI", 11, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).grid(
            row=0, column=1, sticky="w", pady=(0, 5), padx=(20, 0))
        self._add_price_entry = self._create_styled_entry(card, width=20)
        self._add_price_entry.grid(row=1, column=1, pady=(0, 15), padx=(20, 0), ipady=5, sticky="ew")

        # Unit Type
        tk.Label(card, text="Unit Type", font=("Segoe UI", 11, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).grid(
            row=2, column=0, sticky="w", pady=(0, 5))
        self._add_unit_combo = self._create_styled_combobox(card, values=Item.VALID_UNIT_TYPES)
        self._add_unit_combo.grid(row=3, column=0, pady=(0, 15), ipady=5, sticky="ew")
        self._add_unit_combo.current(0)

        # Stock Quantity
        tk.Label(card, text="Stock Quantity", font=("Segoe UI", 11, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).grid(
            row=2, column=1, sticky="w", pady=(0, 5), padx=(20, 0))
        self._add_stock_entry = self._create_styled_entry(card, width=20)
        self._add_stock_entry.grid(row=3, column=1, pady=(0, 15), padx=(20, 0), ipady=5, sticky="ew")

        # Configure grid weights
        card.grid_columnconfigure(0, weight=3)
        card.grid_columnconfigure(1, weight=2)

        # Buttons
        btn_frame = tk.Frame(tab, bg=self.COLORS["bg_dark"])
        btn_frame.pack(pady=20)

        add_btn = self._create_styled_button(btn_frame, "✅  Add Item", self._on_add_item,
                                              style="success", width=20)
        add_btn.pack(side="left", padx=10)

        clear_btn = self._create_styled_button(btn_frame, "🗑  Clear Fields", self._on_clear_add_form,
                                                style="secondary", width=20)
        clear_btn.pack(side="left", padx=10)

    def _on_add_item(self):
        """Handle Add Item button click."""
        name = self._add_name_entry.get().strip()
        price = self._add_price_entry.get().strip()
        unit_type = self._add_unit_combo.get()
        stock = self._add_stock_entry.get().strip()

        # Validate inputs
        if not name:
            messagebox.showwarning("Validation Error", "Please enter the item name.")
            self._add_name_entry.focus()
            return
        if not price:
            messagebox.showwarning("Validation Error", "Please enter the price per unit.")
            self._add_price_entry.focus()
            return
        if not stock:
            messagebox.showwarning("Validation Error", "Please enter the stock quantity.")
            self._add_stock_entry.focus()
            return

        try:
            item = self._service.add_item(name, price, unit_type, stock)
            messagebox.showinfo(
                "Success",
                f"Item '{item.name}' added successfully!\n\n"
                f"Price: LKR {item.price_per_unit:.2f}/{item.unit_type}\n"
                f"Stock: {item.stock_quantity} {item.unit_type}"
            )
            self._on_clear_add_form()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
        except IOError as e:
            messagebox.showerror("System Error", f"Failed to save: {e}")

    def _on_clear_add_form(self):
        """Clear all fields in the Add Item form."""
        self._add_name_entry.delete(0, tk.END)
        self._add_price_entry.delete(0, tk.END)
        self._add_stock_entry.delete(0, tk.END)
        self._add_unit_combo.current(0)
        self._add_name_entry.focus()

    # ========================================================================
    # TAB 2: SEARCH ITEM
    # ========================================================================

    def _build_search_tab(self):
        """Build the Search Item tab."""
        tab = self._tab_search

        # Section header
        header = tk.Label(tab, text="Search Item by Name",
                          font=("Segoe UI", 16, "bold"),
                          bg=self.COLORS["bg_dark"], fg=self.COLORS["text_primary"])
        header.pack(pady=(20, 5))

        desc = tk.Label(tab, text="Enter the item name to search for its price and details",
                        font=("Segoe UI", 10),
                        bg=self.COLORS["bg_dark"], fg=self.COLORS["text_secondary"])
        desc.pack(pady=(0, 15))

        # Search bar
        search_frame = tk.Frame(tab, bg=self.COLORS["bg_dark"])
        search_frame.pack(padx=80, fill="x")

        self._search_entry = self._create_styled_entry(search_frame, width=40)
        self._search_entry.pack(side="left", expand=True, fill="x", ipady=8)
        self._search_entry.bind("<Return>", lambda e: self._on_search())

        search_btn = self._create_styled_button(search_frame, "🔍 Search", self._on_search,
                                                 width=12)
        search_btn.pack(side="left", padx=(10, 0))

        # Results area
        result_frame = tk.Frame(tab, bg=self.COLORS["bg_dark"])
        result_frame.pack(padx=80, pady=20, fill="both", expand=True)

        # Results Treeview
        columns = ("Name", "Price (LKR)", "Unit Type", "Stock Available")
        self._search_tree = ttk.Treeview(result_frame, columns=columns, show="headings",
                                          style="Custom.Treeview", height=8)

        for col in columns:
            self._search_tree.heading(col, text=col)
            self._search_tree.column(col, anchor="center", width=150)

        self._search_tree.column("Name", width=200, anchor="w")

        scrollbar = ttk.Scrollbar(result_frame, orient="vertical", command=self._search_tree.yview)
        self._search_tree.configure(yscrollcommand=scrollbar.set)

        self._search_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Status label
        self._search_status = tk.Label(tab, text="",
                                        font=("Segoe UI", 10),
                                        bg=self.COLORS["bg_dark"],
                                        fg=self.COLORS["text_secondary"])
        self._search_status.pack(pady=(0, 10))

    def _on_search(self):
        """Handle Search button click."""
        search_term = self._search_entry.get().strip()

        if not search_term:
            messagebox.showwarning("Validation Error", "Please enter a search term.")
            self._search_entry.focus()
            return

        # Clear previous results
        for row in self._search_tree.get_children():
            self._search_tree.delete(row)

        try:
            results = self._service.search_item(search_term)

            if not results:
                self._search_status.config(
                    text=f"No items found matching '{search_term}'.",
                    fg=self.COLORS["warning"]
                )
            else:
                self._search_status.config(
                    text=f"Found {len(results)} item(s) matching '{search_term}'.",
                    fg=self.COLORS["success"]
                )
                for item in results:
                    self._search_tree.insert("", "end", values=(
                        item.name,
                        f"{item.price_per_unit:.2f}",
                        item.unit_type,
                        f"{item.stock_quantity} {item.unit_type}"
                    ))

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    # ========================================================================
    # TAB 3: CREATE BILL
    # ========================================================================

    def _build_billing_tab(self):
        """Build the Create Bill tab."""
        tab = self._tab_billing

        # Section header
        header = tk.Label(tab, text="Create Customer Bill",
                          font=("Segoe UI", 16, "bold"),
                          bg=self.COLORS["bg_dark"], fg=self.COLORS["text_primary"])
        header.pack(pady=(15, 5))

        # Main content split into left (input) and right (bill preview)
        main_frame = tk.Frame(tab, bg=self.COLORS["bg_dark"])
        main_frame.pack(fill="both", expand=True, padx=20, pady=5)

        # --- Left: Item entry ---
        left_frame = tk.Frame(main_frame, bg=self.COLORS["bg_medium"], padx=20, pady=15)
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        tk.Label(left_frame, text="Add Items to Bill",
                 font=("Segoe UI", 13, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["accent"]).pack(anchor="w")

        # Item name
        tk.Label(left_frame, text="Item Name", font=("Segoe UI", 10, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).pack(
            anchor="w", pady=(10, 3))
        self._bill_item_entry = self._create_styled_entry(left_frame)
        self._bill_item_entry.pack(fill="x", ipady=5)

        # Quantity
        tk.Label(left_frame, text="Quantity / Weight", font=("Segoe UI", 10, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["text_primary"]).pack(
            anchor="w", pady=(10, 3))
        self._bill_qty_entry = self._create_styled_entry(left_frame)
        self._bill_qty_entry.pack(fill="x", ipady=5)

        # Buttons
        btn_frame = tk.Frame(left_frame, bg=self.COLORS["bg_medium"])
        btn_frame.pack(pady=15, fill="x")

        add_to_bill_btn = self._create_styled_button(
            btn_frame, "➕ Add to Bill", self._on_add_to_bill, width=15)
        add_to_bill_btn.pack(side="left", padx=(0, 5))

        remove_btn = self._create_styled_button(
            btn_frame, "❌ Remove", self._on_remove_from_bill, style="secondary", width=12)
        remove_btn.pack(side="left", padx=5)

        # Item info display
        self._bill_item_info = tk.Label(left_frame, text="",
                                         font=("Segoe UI", 9),
                                         bg=self.COLORS["bg_medium"],
                                         fg=self.COLORS["text_secondary"],
                                         wraplength=300, justify="left")
        self._bill_item_info.pack(anchor="w", pady=(5, 0))

        # Bottom buttons
        bottom_btn_frame = tk.Frame(left_frame, bg=self.COLORS["bg_medium"])
        bottom_btn_frame.pack(side="bottom", fill="x", pady=(10, 0))

        generate_btn = self._create_styled_button(
            bottom_btn_frame, "🧾 Generate Bill", self._on_generate_bill,
            style="success", width=18)
        generate_btn.pack(side="left", padx=(0, 5))

        clear_bill_btn = self._create_styled_button(
            bottom_btn_frame, "🗑 Clear Bill", self._on_clear_bill,
            style="warning", width=14)
        clear_bill_btn.pack(side="left", padx=5)

        # --- Right: Bill preview table ---
        right_frame = tk.Frame(main_frame, bg=self.COLORS["bg_medium"], padx=15, pady=15)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))

        tk.Label(right_frame, text="Bill Preview",
                 font=("Segoe UI", 13, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["accent"]).pack(anchor="w")

        # Bill items table
        columns = ("Item", "Qty", "Unit", "Rate", "Total")
        self._bill_tree = ttk.Treeview(right_frame, columns=columns, show="headings",
                                        style="Custom.Treeview", height=10)

        self._bill_tree.heading("Item", text="Item")
        self._bill_tree.heading("Qty", text="Qty")
        self._bill_tree.heading("Unit", text="Unit")
        self._bill_tree.heading("Rate", text="Rate (LKR)")
        self._bill_tree.heading("Total", text="Total (LKR)")

        self._bill_tree.column("Item", width=120, anchor="w")
        self._bill_tree.column("Qty", width=60, anchor="center")
        self._bill_tree.column("Unit", width=60, anchor="center")
        self._bill_tree.column("Rate", width=90, anchor="e")
        self._bill_tree.column("Total", width=90, anchor="e")

        self._bill_tree.pack(fill="both", expand=True, pady=(10, 0))

        # Grand total label
        self._bill_total_label = tk.Label(
            right_frame,
            text="Grand Total: LKR 0.00",
            font=("Segoe UI", 14, "bold"),
            bg=self.COLORS["bg_medium"],
            fg=self.COLORS["success"]
        )
        self._bill_total_label.pack(anchor="e", pady=(10, 0))

    def _on_add_to_bill(self):
        """Handle Add to Bill button click."""
        item_name = self._bill_item_entry.get().strip()
        qty_str = self._bill_qty_entry.get().strip()

        if not item_name:
            messagebox.showwarning("Validation Error", "Please enter the item name.")
            self._bill_item_entry.focus()
            return
        if not qty_str:
            messagebox.showwarning("Validation Error", "Please enter the quantity.")
            self._bill_qty_entry.focus()
            return

        try:
            quantity = float(qty_str)
            if quantity <= 0:
                raise ValueError("Quantity must be greater than zero.")
        except ValueError as e:
            messagebox.showerror("Invalid Quantity", str(e))
            self._bill_qty_entry.focus()
            return

        # Check if item exists and has enough stock
        try:
            item = self._service.get_item(item_name)

            # Calculate already-added quantity for this item
            already_added = sum(
                bi["quantity"] for bi in self._current_bill_items
                if bi["item_name"].lower() == item.name.lower()
            )

            if (already_added + quantity) > item.stock_quantity:
                available = item.stock_quantity - already_added
                messagebox.showerror(
                    "Insufficient Stock",
                    f"Not enough stock for '{item.name}'.\n"
                    f"Available: {available} {item.unit_type}\n"
                    f"Already in bill: {already_added} {item.unit_type}"
                )
                return

            # Add to current bill items
            self._current_bill_items.append({
                "item_name": item.name,
                "quantity": quantity,
                "unit_type": item.unit_type,
                "unit_price": item.price_per_unit,
                "total_price": round(quantity * item.price_per_unit, 2)
            })

            # Update the bill preview
            self._refresh_bill_preview()

            # Show item info
            self._bill_item_info.config(
                text=f"✅ Added: {item.name} x {quantity} {item.unit_type} = "
                     f"LKR {quantity * item.price_per_unit:.2f}",
                fg=self.COLORS["success"]
            )

            # Clear inputs
            self._bill_item_entry.delete(0, tk.END)
            self._bill_qty_entry.delete(0, tk.END)
            self._bill_item_entry.focus()

        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _on_remove_from_bill(self):
        """Remove selected item from bill."""
        selected = self._bill_tree.selection()
        if not selected:
            messagebox.showwarning("Selection Required", "Please select an item to remove.")
            return

        # Get the index of selected item
        index = self._bill_tree.index(selected[0])
        if 0 <= index < len(self._current_bill_items):
            removed = self._current_bill_items.pop(index)
            self._refresh_bill_preview()
            self._bill_item_info.config(
                text=f"❌ Removed: {removed['item_name']}",
                fg=self.COLORS["warning"]
            )

    def _refresh_bill_preview(self):
        """Refresh the bill preview table and total."""
        # Clear existing rows
        for row in self._bill_tree.get_children():
            self._bill_tree.delete(row)

        grand_total = 0.0

        for item in self._current_bill_items:
            self._bill_tree.insert("", "end", values=(
                item["item_name"],
                f"{item['quantity']:.2f}",
                item["unit_type"],
                f"{item['unit_price']:.2f}",
                f"{item['total_price']:.2f}"
            ))
            grand_total += item["total_price"]

        self._bill_total_label.config(text=f"Grand Total: LKR {grand_total:.2f}")

    def _on_generate_bill(self):
        """Generate the final bill."""
        if not self._current_bill_items:
            messagebox.showwarning("Empty Bill", "Please add items to the bill first.")
            return

        # Confirm with user
        grand_total = sum(item["total_price"] for item in self._current_bill_items)
        confirm = messagebox.askyesno(
            "Confirm Bill",
            f"Generate bill with {len(self._current_bill_items)} item(s)?\n\n"
            f"Grand Total: LKR {grand_total:.2f}\n\n"
            f"This will deduct items from stock."
        )

        if not confirm:
            return

        try:
            # Create the bill through the service
            purchase_list = [
                {"item_name": item["item_name"], "quantity": item["quantity"]}
                for item in self._current_bill_items
            ]

            bill = self._service.create_bill(purchase_list)

            # Show the bill receipt
            self._show_bill_receipt(bill)

            # Clear the current bill
            self._on_clear_bill()

        except ValueError as e:
            messagebox.showerror("Billing Error", str(e))
        except IOError as e:
            messagebox.showerror("System Error", f"Failed to save bill: {e}")

    def _show_bill_receipt(self, bill):
        """Display the bill receipt in a popup window."""
        receipt_window = tk.Toplevel(self._root)
        receipt_window.title(f"Receipt - {bill.bill_id}")
        receipt_window.geometry("480x520")
        receipt_window.configure(bg=self.COLORS["bg_dark"])
        receipt_window.resizable(False, False)

        # Center receipt window
        receipt_window.update_idletasks()
        x = (receipt_window.winfo_screenwidth() // 2) - (480 // 2)
        y = (receipt_window.winfo_screenheight() // 2) - (520 // 2)
        receipt_window.geometry(f"480x520+{x}+{y}")

        # Receipt text
        text_frame = tk.Frame(receipt_window, bg=self.COLORS["bg_medium"], padx=15, pady=15)
        text_frame.pack(fill="both", expand=True, padx=20, pady=20)

        receipt_text = tk.Text(
            text_frame,
            font=("Consolas", 11),
            bg=self.COLORS["bg_medium"],
            fg=self.COLORS["text_primary"],
            relief="flat",
            wrap="word",
            height=20,
            width=50,
        )
        receipt_text.pack(fill="both", expand=True)
        receipt_text.insert("1.0", str(bill))
        receipt_text.config(state="disabled")

        # Close button
        close_btn = self._create_styled_button(
            receipt_window, "Close", receipt_window.destroy, width=15)
        close_btn.pack(pady=(0, 15))

    def _on_clear_bill(self):
        """Clear the current bill."""
        self._current_bill_items.clear()
        self._refresh_bill_preview()
        self._bill_item_info.config(text="")
        self._bill_item_entry.delete(0, tk.END)
        self._bill_qty_entry.delete(0, tk.END)
        self._bill_item_entry.focus()

    # ========================================================================
    # TAB 4: REPORTS
    # ========================================================================

    def _build_reports_tab(self):
        """Build the Stock & Sales Report tab."""
        tab = self._tab_reports

        # Section header
        header = tk.Label(tab, text="Stock & Sales Reports",
                          font=("Segoe UI", 16, "bold"),
                          bg=self.COLORS["bg_dark"], fg=self.COLORS["text_primary"])
        header.pack(pady=(15, 5))

        # Refresh button
        refresh_btn = self._create_styled_button(
            tab, "🔄 Refresh Reports", self._refresh_reports, width=18)
        refresh_btn.pack(pady=(0, 10))

        # Main content - split into stock report (top) and sales summary (bottom)
        paned = tk.PanedWindow(tab, orient="vertical", bg=self.COLORS["bg_dark"],
                                sashwidth=5, sashrelief="flat")
        paned.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        # --- Stock Report ---
        stock_frame = tk.Frame(paned, bg=self.COLORS["bg_medium"], padx=15, pady=10)

        tk.Label(stock_frame, text="📦 Current Stock Levels",
                 font=("Segoe UI", 12, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["accent"]).pack(anchor="w")

        stock_columns = ("Item", "Price (LKR)", "Unit", "Stock Qty", "Stock Value (LKR)")
        self._stock_tree = ttk.Treeview(stock_frame, columns=stock_columns, show="headings",
                                         style="Custom.Treeview", height=7)

        for col in stock_columns:
            self._stock_tree.heading(col, text=col)
            self._stock_tree.column(col, anchor="center", width=120)

        self._stock_tree.column("Item", width=160, anchor="w")
        self._stock_tree.pack(fill="both", expand=True, pady=(5, 0))

        paned.add(stock_frame)

        # --- Daily Sales Summary ---
        sales_frame = tk.Frame(paned, bg=self.COLORS["bg_medium"], padx=15, pady=10)

        sales_header_frame = tk.Frame(sales_frame, bg=self.COLORS["bg_medium"])
        sales_header_frame.pack(fill="x")

        tk.Label(sales_header_frame, text="💰 Today's Sales Summary",
                 font=("Segoe UI", 12, "bold"),
                 bg=self.COLORS["bg_medium"], fg=self.COLORS["accent"]).pack(side="left")

        self._sales_summary_label = tk.Label(
            sales_header_frame, text="",
            font=("Segoe UI", 11, "bold"),
            bg=self.COLORS["bg_medium"], fg=self.COLORS["success"])
        self._sales_summary_label.pack(side="right")

        sales_columns = ("Bill ID", "Time", "Items", "Total (LKR)")
        self._sales_tree = ttk.Treeview(sales_frame, columns=sales_columns, show="headings",
                                         style="Custom.Treeview", height=5)

        for col in sales_columns:
            self._sales_tree.heading(col, text=col)
            self._sales_tree.column(col, anchor="center", width=120)

        self._sales_tree.column("Bill ID", width=200, anchor="w")
        self._sales_tree.column("Items", width=60, anchor="center")
        self._sales_tree.pack(fill="both", expand=True, pady=(5, 0))

        paned.add(sales_frame)

    def _refresh_reports(self):
        """Refresh both stock and sales reports."""
        self._refresh_stock_report()
        self._refresh_sales_report()

    def _refresh_stock_report(self):
        """Refresh the stock report table."""
        # Clear existing rows
        for row in self._stock_tree.get_children():
            self._stock_tree.delete(row)

        try:
            stock_report = self._service.get_stock_report()

            if not stock_report:
                return

            for item in stock_report:
                self._stock_tree.insert("", "end", values=(
                    item["name"],
                    f"{item['price_per_unit']:.2f}",
                    item["unit_type"],
                    f"{item['stock_quantity']:.2f}",
                    f"{item['stock_value']:.2f}"
                ))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load stock report: {e}")

    def _refresh_sales_report(self):
        """Refresh the daily sales summary."""
        # Clear existing rows
        for row in self._sales_tree.get_children():
            self._sales_tree.delete(row)

        try:
            summary = self._service.get_daily_sales_summary()

            self._sales_summary_label.config(
                text=f"Bills: {summary['total_bills']}  |  Revenue: LKR {summary['total_revenue']:.2f}"
            )

            for bill in summary["bills"]:
                time_str = bill.get("date_time", "")
                if len(time_str) > 10:
                    time_str = time_str[11:]  # Extract time portion
                items_count = len(bill.get("items", []))

                self._sales_tree.insert("", "end", values=(
                    bill.get("bill_id", ""),
                    time_str,
                    items_count,
                    f"{bill.get('grand_total', 0):.2f}"
                ))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load sales report: {e}")

    # ========================================================================
    # EVENT HANDLERS
    # ========================================================================

    def _on_tab_changed(self, event):
        """Handle tab change events — auto-refresh reports tab."""
        selected_tab = event.widget.index("current")
        if selected_tab == 3:  # Reports tab
            self._refresh_reports()


def run_app():
    """Create and run the POS application."""
    root = tk.Tk()
    app = POSApplication(root)
    root.mainloop()
