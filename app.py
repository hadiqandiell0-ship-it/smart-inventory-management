import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Apple Store", page_icon="🍎", layout="wide")

DB = "apple_store.db"

# Keep data saved under the previous database name.
if os.path.exists("nova_apple_store.db") and not os.path.exists(DB):
    os.rename("nova_apple_store.db", DB)
CATALOG_VERSION = "2026-12"

CATEGORIES = [
    "iPhone", "iPad", "MacBook", "iMac", "Mac mini", "Mac Studio",
    "Apple Watch", "AirPods", "Apple TV", "Apple Accessories",
]
CONDITIONS = ["New", "Used", "Refurbished"]
CURRENCIES = ["JOD", "USD"]
PAYMENTS = ["Cash", "Card", "Bank Transfer", "Other"]


# ================= APPLE CATALOG =================
# Prices are US starting prices in USD, for reference only (not Jordan prices).
# 0 means: set your own price before selling.

def build_catalog():
    items = []

    def add(category, model, colors, storages, variant=""):
        for color in colors:
            for storage, price in storages:
                items.append((category, model, variant, color, storage, price))

    # iPhone
    pro = ["Burgundy", "Glacier", "Silver", "Black"]
    add("iPhone", "iPhone 18 Pro", pro,
        [("256GB", 1199), ("512GB", 1399), ("1TB", 1799), ("2TB", 2399)], "Pro")
    add("iPhone", "iPhone 18 Pro Max", pro,
        [("256GB", 1299), ("512GB", 1499), ("1TB", 1899), ("2TB", 2499)], "Pro Max")
    add("iPhone", "iPhone Duo", ["Star White", "Night Sky"],
        [("256GB", 1999), ("512GB", 2199), ("1TB", 2599), ("2TB", 3199)], "Foldable")
    add("iPhone", "iPhone Air", ["Sky Blue", "Light Gold", "Cloud White", "Space Black"],
        [("256GB", 1099), ("512GB", 0), ("1TB", 0)])
    add("iPhone", "iPhone 17", ["Black", "White", "Mist Blue", "Sage", "Lavender"],
        [("256GB", 899), ("512GB", 0)])
    add("iPhone", "iPhone 17e", ["Black", "White", "Soft Pink"],
        [("256GB", 699), ("512GB", 0)])
    add("iPhone", "iPhone 16", ["Black", "White", "Pink", "Teal", "Ultramarine"],
        [("128GB", 799)])

    # iPad
    for size, price in [("11-inch", 1199), ("13-inch", 1499)]:
        add("iPad", f"iPad Pro {size} (M5)", ["Space Black", "Silver"],
            [("256GB", price), ("512GB", 0), ("1TB", 0), ("2TB", 0)], "Pro")
    for size, price in [("11-inch", 749), ("13-inch", 949)]:
        add("iPad", f"iPad Air {size} (M4)", ["Space Gray", "Starlight", "Blue", "Purple"],
            [("128GB", price), ("256GB", 0), ("512GB", 0), ("1TB", 0)], "Air")
    add("iPad", "iPad mini (A20 Pro)", ["Midnight", "Starlight"],
        [("128GB", 699), ("256GB", 0), ("512GB", 0)], "mini")
    add("iPad", "iPad (A16)", ["Blue", "Pink", "Yellow", "Silver"],
        [("128GB", 449), ("256GB", 0), ("512GB", 0)])

    # Mac
    add("MacBook", "MacBook Neo", ["Silver", "Blush", "Citrus", "Indigo"],
        [("256GB", 699), ("512GB", 799)])
    for size, price in [("13-inch", 1299), ("15-inch", 1499)]:
        add("MacBook", f"MacBook Air {size} (M5)",
            ["Sky Blue", "Silver", "Starlight", "Midnight"],
            [("512GB", price), ("1TB", 0), ("2TB", 0)], "Air")
    add("MacBook", "MacBook Pro 14-inch (M6)", ["Space Black", "Silver"],
        [("1TB", 1999)], "Pro")
    for size, price in [("14-inch", 2899), ("16-inch", 3399)]:
        add("MacBook", f"MacBook Pro {size} PROLED XDR", ["Space Black", "Silver"],
            [("Base", price)], "Pro")
    add("iMac", "iMac 24-inch (M6)",
        ["Blue", "Green", "Pink", "Yellow", "Purple", "Orange", "Silver"],
        [("256GB", 1499), ("512GB", 0)])
    add("Mac mini", "Mac mini (M6)", ["Silver"], [("Base", 899)])
    add("Mac mini", "Mac mini (M5 Pro)", ["Silver"], [("Base", 1699)])
    add("Mac Studio", "Mac Studio (M5 Max)", ["Silver"], [("Base", 2499)])
    add("Mac Studio", "Mac Studio (M5 Ultra)", ["Silver"], [("Base", 5499)])

    # Apple Watch
    watch = ["Black", "Space Gray", "Light Gold", "Dark Bronze"]
    add("Apple Watch", "Apple Watch Series 12", watch, [("42mm", 399), ("46mm", 449)])
    add("Apple Watch", "Apple Watch Ultra 4", ["Natural", "Black"], [("Standard", 799)])
    add("Apple Watch", "Apple Watch SE 3", ["Midnight", "Starlight"], [("Standard", 249)])

    # AirPods
    add("AirPods", "AirPods 5", ["White"], [("Standard", 129)])
    add("AirPods", "AirPods Pro 3", ["White"], [("Standard", 249)])
    add("AirPods", "AirPods Max 2",
        ["Midnight", "Starlight", "Blue", "Orange", "Purple"], [("Standard", 549)])

    # TV & accessories
    add("Apple TV", "Apple TV 4K (4th gen)", ["Black"], [("Standard", 299)])
    for name, price in [
        ("HomePod mini 2", 149), ("AirTag", 0), ("Apple Pencil Pro", 0),
        ("Apple Pencil (USB-C)", 0), ("Magic Keyboard", 0), ("Magic Mouse", 0),
        ("MagSafe Charger", 0), ("iPhone Duo Case", 79), ("iPhone Duo Folio", 129),
    ]:
        add("Apple Accessories", name, ["Default"], [("Standard", price)])

    return items


# ================= DATABASE =================

@contextmanager
def db():
    """Open, commit (or roll back), and always close the connection."""
    con = sqlite3.connect(DB, timeout=10)
    try:
        with con:
            yield con
    finally:
        con.close()


def read(sql, params=()):
    with db() as con:
        return pd.read_sql_query(sql, con, params=params)


def write(sql, values=()):
    with db() as con:
        con.execute(sql, values)


def load_catalog(con):
    """Add missing catalog items (quantity 0). Never changes existing rows."""
    existing = {
        tuple(str(v or "").strip().lower() for v in row)
        for row in con.execute(
            "SELECT model,color,storage,condition FROM products")
    }
    added = 0
    for category, model, variant, color, storage, price in build_catalog():
        key = tuple(v.lower() for v in (model, color, storage, "New"))
        if key in existing:
            continue
        con.execute(
            """INSERT INTO products (category,model,variant,color,storage,
               condition,cost,price,currency,quantity,min_stock,created_at)
               VALUES (?,?,?,?,?,'New',0,?,'USD',0,0,?)""",
            (category, model, variant, color, storage, price, str(date.today())))
        added += 1
    return added


def initialize():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT, model TEXT,
            variant TEXT, color TEXT, storage TEXT, condition TEXT, cost REAL,
            price REAL, currency TEXT, quantity INTEGER, min_stock INTEGER,
            created_at TEXT);
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER,
            serial TEXT UNIQUE, imei TEXT UNIQUE, warranty TEXT,
            status TEXT DEFAULT 'In stock');
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT, email TEXT);
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT);
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT, invoice TEXT, customer TEXT,
            product TEXT, quantity INTEGER, price REAL, discount REAL,
            total REAL, currency TEXT, payment TEXT, sale_date TEXT);
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT, supplier TEXT, product TEXT,
            quantity INTEGER, cost REAL, total REAL, currency TEXT,
            purchase_date TEXT);
        CREATE TABLE IF NOT EXISTS movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT, product TEXT, movement TEXT,
            quantity INTEGER, movement_date TEXT);
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, amount REAL,
            currency TEXT, expense_date TEXT);
        CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
        """)
        row = con.execute("SELECT value FROM meta WHERE key='catalog'").fetchone()
        if not row or row[0] != CATALOG_VERSION:
            load_catalog(con)
            con.execute("INSERT OR REPLACE INTO meta VALUES ('catalog',?)",
                        (CATALOG_VERSION,))


initialize()


# ================= DESIGN =================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea,
.stApp button, .stApp li, .stApp h1, .stApp h2, .stApp h3 {
    font-family: 'Plus Jakarta Sans', 'IBM Plex Sans Arabic', sans-serif;
}
.stApp p, .stApp label { font-size: 15.5px; }
.stApp h2, .stApp h3 { font-weight: 700; letter-spacing: -0.01em; }

.block-container { padding-top: 3.5rem; max-width: 1400px; }

section[data-testid="stSidebar"] { background: #0f1b2d; }
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label { color: #f5f7fb; }

div[data-testid="stMetric"] {
    padding: 18px;
    border-radius: 16px;
    border: 1px solid rgba(128,140,160,.3);
}
div[data-testid="stMetricValue"] { font-weight: 800; }

.app-header {
    background: linear-gradient(120deg,#0f1b2d,#6e1f36);
    padding: 24px 28px;
    border-radius: 18px;
    margin-bottom: 22px;
}
.stApp .app-header h1 { color: #fff; font-size: 30px; font-weight: 800; margin: 0; padding: 0; }
.stApp .app-header p { color: #e8dfe6; margin: 6px 0 0; }
</style>
""", unsafe_allow_html=True)


# ================= HELPERS =================

def header(title, subtitle):
    st.markdown(
        f'<div class="app-header"><h1>{title}</h1><p>{subtitle}</p></div>',
        unsafe_allow_html=True)


def done(message):
    """Keep the success message visible after the page reruns."""
    st.session_state["flash"] = message
    st.rerun()


def products():
    return read("SELECT * FROM products ORDER BY id")


def label(r):
    parts = [r.model, r.storage, r.color, r.condition]
    return " · ".join(str(x) for x in parts if x and x != "Default")


def labels(df):
    return {int(r.id): label(r) for r in df.itertuples()}


def table(df, empty="Nothing to show yet."):
    if df.empty:
        st.info(empty)
    else:
        st.dataframe(df, width="stretch", hide_index=True)


def low_stock_mask(df):
    return (df.min_stock > 0) & (df.quantity <= df.min_stock)


# ================= SIDEBAR =================

with st.sidebar:
    st.markdown("# 🍎 Apple Store")
    st.markdown("إدارة المخزون الذكي")
    page = st.radio("Menu", [
        "Dashboard", "Apple Products", "Device Tracking", "Sales & POS",
        "Purchases", "Customers", "Suppliers", "Inventory", "Expenses",
        "Reports", "Settings",
    ])
    st.divider()
    st.markdown("V2.0")

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


# ================= DASHBOARD =================

if page == "Dashboard":
    header("Dashboard", "Your Apple store at a glance")
    p = products()
    today = read("SELECT total,currency FROM sales WHERE sale_date=?",
                 (str(date.today()),))

    a, b, c, d = st.columns(4)
    a.metric("Apple Models", p.model.nunique())
    b.metric("Units in Stock", int(p.quantity.sum()))
    c.metric("Low Stock", int(low_stock_mask(p).sum()))
    d.metric("Devices In Stock", int(
        read("SELECT COUNT(*) n FROM devices WHERE status='In stock'").n[0]))

    a, b = st.columns(2)
    for col, curr in zip((a, b), CURRENCIES):
        col.metric(f"Today's Sales · {curr}",
                   f"{today[today.currency == curr].total.sum():,.2f}")

    st.subheader("Recent Sales")
    table(read("SELECT * FROM sales ORDER BY id DESC LIMIT 10"),
          "No sales recorded yet.")

    if p.quantity.sum() > 0:
        st.subheader("Stock by Category")
        st.bar_chart(p.groupby("category").quantity.sum())


# ================= PRODUCTS =================

elif page == "Apple Products":
    header("Apple Products", "Catalog, prices and quantities")

    with st.expander("＋ Add a custom product"):
        with st.form("product_form", clear_on_submit=True):
            a, b, c = st.columns(3)
            category = a.selectbox("Category", CATEGORIES)
            model = b.text_input("Model", placeholder="iPhone 18 Pro")
            variant = c.text_input("Variant", placeholder="Pro")
            a, b, c = st.columns(3)
            color = a.text_input("Color", placeholder="Burgundy")
            storage = b.text_input("Storage / Size", placeholder="256GB")
            condition = c.selectbox("Condition", CONDITIONS)
            a, b, c = st.columns(3)
            cost = a.number_input("Purchase Cost", min_value=0.0)
            price = b.number_input("Selling Price", min_value=0.0)
            currency = c.selectbox("Currency", CURRENCIES)
            a, b = st.columns(2)
            quantity = a.number_input("Quantity", min_value=0, step=1)
            minimum = b.number_input("Minimum Stock", min_value=0, value=1)

            if st.form_submit_button("Save Product", width="stretch"):
                if not model.strip():
                    st.error("Please enter a model.")
                else:
                    with db() as con:
                        con.execute(
                            """INSERT INTO products (category,model,variant,color,
                               storage,condition,cost,price,currency,quantity,
                               min_stock,created_at)
                               VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                            (category, model.strip(), variant.strip(),
                             color.strip(), storage.strip(), condition, cost,
                             price, currency, quantity, minimum, str(date.today())))
                        if quantity:
                            con.execute(
                                """INSERT INTO movements
                                   (product,movement,quantity,movement_date)
                                   VALUES (?,'Opening stock',?,?)""",
                                (model.strip(), quantity, str(date.today())))
                    done("Product added.")

    data = products()
    a, b, c = st.columns([2, 1, 1])
    search = a.text_input("Search", placeholder="18 pro burgundy")
    category = b.selectbox("Category filter", ["All"] + CATEGORIES)
    in_stock = c.checkbox("In stock only")

    if category != "All":
        data = data[data.category == category]
    if in_stock:
        data = data[data.quantity > 0]
    if search.strip():
        text = data[["category", "model", "color", "storage", "condition"]] \
            .fillna("").agg(" ".join, axis=1).str.lower() if not data.empty else None
        for word in search.lower().split():
            if text is None:
                break
            data = data[text.loc[data.index].str.contains(word, regex=False)]

    st.caption(f"{len(data)} products · edit price, cost or quantity in the table, then Save")

    if data.empty:
        st.info("No matching products.")
    else:
        editable = ["price", "cost", "currency", "quantity", "min_stock"]
        view = data.set_index("id")[
            ["category", "model", "storage", "color", "condition"] + editable]
        edited = st.data_editor(
            view, width="stretch", hide_index=True,
            disabled=[c for c in view.columns if c not in editable],
            column_config={
                "price": st.column_config.NumberColumn("Selling Price", min_value=0.0, format="%.2f", required=True),
                "cost": st.column_config.NumberColumn("Cost", min_value=0.0, format="%.2f", required=True),
                "currency": st.column_config.SelectboxColumn("Currency", options=CURRENCIES, required=True),
                "quantity": st.column_config.NumberColumn("Qty", min_value=0, step=1, required=True),
                "min_stock": st.column_config.NumberColumn("Min", min_value=0, step=1, required=True),
            },
            key=f"editor_{category}_{search}_{in_stock}")

        if st.button("Save Changes", type="primary", width="stretch"):
            count = 0
            with db() as con:
                for pid in view.index:
                    old, new = view.loc[pid], edited.loc[pid]
                    if old[editable].equals(new[editable]):
                        continue
                    con.execute(
                        """UPDATE products SET price=?,cost=?,currency=?,
                           quantity=?,min_stock=? WHERE id=?""",
                        (float(new.price), float(new.cost), new.currency,
                         int(new.quantity), int(new.min_stock), int(pid)))
                    diff = int(new.quantity) - int(old.quantity)
                    if diff:
                        con.execute(
                            """INSERT INTO movements
                               (product,movement,quantity,movement_date)
                               VALUES (?,'Adjustment',?,?)""",
                            (f"{old.model} {old.storage} {old.color}", diff,
                             str(date.today())))
                    count += 1
            done(f"{count} product(s) updated.")


# ================= DEVICE TRACKING =================

elif page == "Device Tracking":
    header("Device Tracking", "Serial number, IMEI and warranty")
    p = products()
    names = labels(p)

    with st.form("device_form", clear_on_submit=True):
        pid = st.selectbox("Product", list(names), format_func=names.get)
        serial = st.text_input("Serial Number")
        imei = st.text_input("IMEI")
        warranty = st.date_input("Warranty Expiry",
                                 value=date.today() + timedelta(days=365))

        if st.form_submit_button("Register Device", width="stretch"):
            serial, imei = serial.strip().upper(), imei.strip()
            if not serial and not imei:
                st.error("Enter a serial number or IMEI.")
            elif imei and not (imei.isdigit() and len(imei) == 15):
                st.error("IMEI must be exactly 15 digits.")
            else:
                try:
                    write("""INSERT INTO devices (product_id,serial,imei,warranty)
                             VALUES (?,?,?,?)""",
                          (pid, serial or None, imei or None, str(warranty)))
                    done("Device registered.")
                except sqlite3.IntegrityError:
                    st.error("This serial number or IMEI already exists.")

    st.subheader("Registered Devices")
    table(read("""SELECT devices.id, category, model, storage, color, serial,
                  imei, warranty, status FROM devices
                  JOIN products ON products.id=devices.product_id
                  ORDER BY devices.id DESC"""), "No devices registered yet.")


# ================= SALES =================

elif page == "Sales & POS":
    header("Sales & POS", "Point of sale")
    p = products()
    p = p[p.quantity > 0]

    if p.empty:
        st.info("No stock yet. Add quantities in Apple Products or record a purchase.")
    else:
        names = labels(p)
        # Outside a form, so price and stock refresh when the product changes.
        pid = st.selectbox("Product", list(names), format_func=names.get)
        row = p[p.id == pid].iloc[0]
        stock, currency = int(row.quantity), row.currency
        st.caption(f"Available: {stock} · Currency: {currency}")

        customers = read("SELECT name FROM customers ORDER BY name").name.tolist()
        customer = st.selectbox("Customer", ["Walk-in"] + customers)

        a, b, c = st.columns(3)
        qty = a.number_input("Quantity", min_value=1, max_value=stock, key=f"q{pid}")
        price = b.number_input(f"Unit Price ({currency})", min_value=0.0,
                               value=float(row.price), key=f"p{pid}")
        discount = c.number_input(f"Discount ({currency})", min_value=0.0, key=f"d{pid}")

        devices = read("""SELECT id, COALESCE(serial, imei) code FROM devices
                          WHERE product_id=? AND status='In stock'""", (pid,))
        codes = dict(zip(devices.id.tolist(), devices.code))
        picked = st.multiselect("Devices sold (serial / IMEI)", list(codes),
                                format_func=codes.get, key=f"s{pid}")
        payment = st.selectbox("Payment", PAYMENTS)

        total = qty * price - discount
        st.metric("Invoice Total", f"{max(total, 0):,.2f} {currency}")

        if st.button("Create Invoice", type="primary", width="stretch"):
            if price <= 0:
                st.error("Set a unit price first.")
            elif total < 0:
                st.error("Discount exceeds the subtotal.")
            elif len(picked) > qty:
                st.error("You selected more devices than the quantity.")
            else:
                invoice = "INV-" + datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
                with db() as con:
                    updated = con.execute(
                        """UPDATE products SET quantity=quantity-?
                           WHERE id=? AND quantity>=?""", (qty, pid, qty)).rowcount
                    if updated:
                        con.execute(
                            """INSERT INTO sales (invoice,customer,product,quantity,
                               price,discount,total,currency,payment,sale_date)
                               VALUES (?,?,?,?,?,?,?,?,?,?)""",
                            (invoice, customer, names[pid], qty, price, discount,
                             total, currency, payment, str(date.today())))
                        con.execute(
                            """INSERT INTO movements
                               (product,movement,quantity,movement_date)
                               VALUES (?,'Sale',?,?)""",
                            (names[pid], -qty, str(date.today())))
                        for device_id in picked:
                            con.execute("UPDATE devices SET status='Sold' WHERE id=?",
                                        (device_id,))
                if updated:
                    done(f"Invoice {invoice} · Total {total:,.2f} {currency}")
                else:
                    st.error("Insufficient stock.")

    st.subheader("Sales Invoices")
    table(read("SELECT * FROM sales ORDER BY id DESC"), "No sales yet.")


# ================= PURCHASES =================

elif page == "Purchases":
    header("Purchases", "Record inventory purchases")
    p = products()
    suppliers = read("SELECT * FROM suppliers ORDER BY name")

    if suppliers.empty:
        st.info("Add a supplier first.")
    else:
        names = labels(p)
        sup = dict(zip(suppliers.id.tolist(), suppliers.name))
        pid = st.selectbox("Product", list(names), format_func=names.get)
        currency = p[p.id == pid].iloc[0].currency

        with st.form("purchase_form", clear_on_submit=True):
            sid = st.selectbox("Supplier", list(sup), format_func=sup.get)
            a, b = st.columns(2)
            qty = a.number_input("Quantity", min_value=1, step=1)
            cost = b.number_input(f"Unit Cost ({currency})", min_value=0.0)

            if st.form_submit_button("Record Purchase", width="stretch"):
                today = str(date.today())
                with db() as con:
                    con.execute(
                        """INSERT INTO purchases (supplier,product,quantity,cost,
                           total,currency,purchase_date) VALUES (?,?,?,?,?,?,?)""",
                        (sup[sid], names[pid], qty, cost, qty * cost, currency, today))
                    con.execute(
                        "UPDATE products SET quantity=quantity+?, cost=? WHERE id=?",
                        (qty, cost, pid))
                    con.execute(
                        """INSERT INTO movements (product,movement,quantity,movement_date)
                           VALUES (?,'Purchase',?,?)""", (names[pid], qty, today))
                done("Purchase recorded.")

    table(read("SELECT * FROM purchases ORDER BY id DESC"), "No purchases yet.")


# ================= CUSTOMERS & SUPPLIERS =================

elif page == "Customers":
    header("Customers", "Customer database")
    with st.form("customer_form", clear_on_submit=True):
        name = st.text_input("Customer Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")
        if st.form_submit_button("Add Customer", width="stretch"):
            if name.strip():
                write("INSERT INTO customers (name,phone,email) VALUES (?,?,?)",
                      (name.strip(), phone.strip(), email.strip()))
                done("Customer added.")
            else:
                st.error("Enter the customer name.")
    table(read("SELECT * FROM customers ORDER BY id DESC"), "No customers yet.")

elif page == "Suppliers":
    header("Suppliers", "Manage your suppliers")
    with st.form("supplier_form", clear_on_submit=True):
        name = st.text_input("Supplier Name")
        phone = st.text_input("Phone")
        if st.form_submit_button("Add Supplier", width="stretch"):
            if name.strip():
                write("INSERT INTO suppliers (name,phone) VALUES (?,?)",
                      (name.strip(), phone.strip()))
                done("Supplier added.")
            else:
                st.error("Enter the supplier name.")
    table(read("SELECT * FROM suppliers ORDER BY id DESC"), "No suppliers yet.")


# ================= INVENTORY =================

elif page == "Inventory":
    header("Inventory", "Stock status and movements")
    p = products()
    p = p[(p.quantity > 0) | (p.min_stock > 0)].copy()
    p["status"] = "In Stock"
    p.loc[low_stock_mask(p), "status"] = "Low Stock"
    p.loc[p.quantity == 0, "status"] = "Out of Stock"

    table(p[["category", "model", "storage", "color", "quantity", "min_stock", "status"]],
          "Inventory is empty.")
    st.subheader("Stock Movements")
    table(read("SELECT * FROM movements ORDER BY id DESC"), "No movements yet.")


# ================= EXPENSES =================

elif page == "Expenses":
    header("Expenses", "Store operating expenses")
    with st.form("expense_form", clear_on_submit=True):
        title = st.text_input("Description")
        a, b = st.columns(2)
        amount = a.number_input("Amount", min_value=0.0)
        currency = b.selectbox("Currency", CURRENCIES)
        if st.form_submit_button("Add Expense", width="stretch"):
            if title.strip() and amount > 0:
                write("""INSERT INTO expenses (title,amount,currency,expense_date)
                         VALUES (?,?,?,?)""",
                      (title.strip(), amount, currency, str(date.today())))
                done("Expense recorded.")
            else:
                st.error("Enter a description and an amount above zero.")
    table(read("SELECT * FROM expenses ORDER BY id DESC"), "No expenses yet.")


# ================= REPORTS =================

elif page == "Reports":
    header("Reports & Analytics", "Business performance")
    sales = read("SELECT * FROM sales")
    purchases = read("SELECT * FROM purchases")
    expenses = read("SELECT * FROM expenses")

    for curr in CURRENCIES:
        st.subheader(curr)
        a, b, c = st.columns(3)
        a.metric("Sales", f"{sales[sales.currency == curr].total.sum():,.2f}")
        b.metric("Purchases", f"{purchases[purchases.currency == curr].total.sum():,.2f}")
        c.metric("Expenses", f"{expenses[expenses.currency == curr].amount.sum():,.2f}")

    if not sales.empty:
        st.subheader("Daily Sales")
        st.bar_chart(sales.pivot_table(index="sale_date", columns="currency",
                                       values="total", aggfunc="sum"))


# ================= SETTINGS =================

elif page == "Settings":
    header("Settings & Backup", "Catalog and data safety")

    if st.button("Restore missing catalog products", width="stretch"):
        with db() as con:
            added = load_catalog(con)
        done(f"{added} product(s) added.")

    st.info("Your data is stored in apple_store.db. Download backups regularly.")
    with open(DB, "rb") as file:
        st.download_button("Download Database Backup", data=file.read(),
                           file_name=f"apple_store_backup_{date.today()}.db",
                           mime="application/octet-stream", width="stretch")
