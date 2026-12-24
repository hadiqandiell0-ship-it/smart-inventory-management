
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date, datetime

st.set_page_config(
    page_title="Apple Store",
    page_icon="🍎",
    layout="wide"
)

DB = "apple_store.db"

CATEGORIES = [
    "iPhone", "iPad", "MacBook", "iMac",
    "Mac mini", "Mac Studio", "Apple Watch",
    "AirPods", "Apple TV", "Apple Accessories"
]

CONDITIONS = ["New", "Used", "Refurbished"]


# ---------------- DATABASE ----------------

def connect():
    return sqlite3.connect(DB, check_same_thread=False)


def initialize():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT,
            model TEXT,
            variant TEXT,
            color TEXT,
            storage TEXT,
            condition TEXT,
            cost REAL,
            price REAL,
            currency TEXT,
            quantity INTEGER,
            min_stock INTEGER,
            created_at TEXT
        );

        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            serial TEXT UNIQUE,
            imei TEXT UNIQUE,
            warranty TEXT,
            status TEXT DEFAULT 'In stock'
        );

        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            email TEXT
        );

        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT
        );

        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice TEXT,
            customer TEXT,
            product TEXT,
            quantity INTEGER,
            price REAL,
            discount REAL,
            total REAL,
            currency TEXT,
            payment TEXT,
            sale_date TEXT
        );

        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier TEXT,
            product TEXT,
            quantity INTEGER,
            cost REAL,
            total REAL,
            currency TEXT,
            purchase_date TEXT
        );

        CREATE TABLE IF NOT EXISTS movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT,
            movement TEXT,
            quantity INTEGER,
            movement_date TEXT
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            amount REAL,
            currency TEXT,
            expense_date TEXT
        );
        """)


initialize()


def read(sql):
    with connect() as con:
        return pd.read_sql_query(sql, con)


def write(sql, values=()):
    with connect() as con:
        con.execute(sql, values)
        con.commit()


# ---------------- DESIGN ----------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

.stApp {
    background: #f4f6fa;
    font-family: Inter, sans-serif;
}

section[data-testid="stSidebar"] {
    background: #10233f;
}

section[data-testid="stSidebar"] * {
    color: white !important;
}

.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}

div[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #e5eaf1;
}

.nova-header {
    background: linear-gradient(120deg,#10233f,#294b73);
    padding: 28px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}

.nova-header h1 {
    color: white;
    font-size: 32px;
}

.nova-header p {
    color: #dbe6f4;
}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# 🍎 NOVA")
    st.caption("APPLE STORE MANAGEMENT")

    page = st.radio(
        "MENU",
        [
            "Dashboard",
            "Apple Products",
            "Device Tracking",
            "Sales & POS",
            "Purchases",
            "Customers",
            "Suppliers",
            "Inventory",
            "Expenses",
            "Reports",
            "Settings"
        ]
    )

    st.divider()
    st.caption("NOVA APPLE STORE · V1.0")


def header(title, subtitle):
    st.markdown(
        f"""
        <div class="nova-header">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def products():
    return read("SELECT * FROM products ORDER BY id DESC")


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    header(
        "Dashboard",
        "Your Apple store overview"
    )

    p = products()
    s = read("SELECT * FROM sales")
    d = read("SELECT * FROM devices")

    total_models = len(p)
    total_stock = int(p.quantity.sum()) if not p.empty else 0
    low_stock = int(
        (p.quantity <= p.min_stock).sum()
    ) if not p.empty else 0

    total_devices = len(d)

    a,b,c,e = st.columns(4)

    a.metric("Apple Models", total_models)
    b.metric("Units in Stock", total_stock)
    c.metric("Low Stock", low_stock)
    e.metric("Registered Devices", total_devices)

    st.subheader("Recent Sales")

    if not s.empty:
        st.dataframe(
            s.tail(10).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No sales recorded yet.")

    if not p.empty:
        st.subheader("Inventory by Category")
        st.bar_chart(
            p.groupby("category").quantity.sum()
        )


# ---------------- PRODUCTS ----------------

elif page == "Apple Products":

    header(
        "Apple Products",
        "Manage all Apple products"
    )

    with st.expander("＋ Add New Apple Product"):

        with st.form("product_form"):

            a,b,c = st.columns(3)

            category = a.selectbox(
                "Category", CATEGORIES
            )

            model = b.text_input(
                "Model", placeholder="iPhone 16 Pro Max"
            )

            variant = c.text_input(
                "Variant", placeholder="Pro Max"
            )

            d,e,f = st.columns(3)

            color = d.text_input("Color")
            storage = e.text_input("Storage / Size")

            condition = f.selectbox(
                "Condition", CONDITIONS
            )

            g,h,i = st.columns(3)

            cost = g.number_input(
                "Purchase Cost", min_value=0.0
            )

            price = h.number_input(
                "Selling Price", min_value=0.0
            )

            currency = i.selectbox(
                "Currency", ["JOD", "USD"]
            )

            j,k = st.columns(2)

            quantity = j.number_input(
                "Quantity", min_value=0, step=1
            )

            minimum = k.number_input(
                "Minimum Stock", min_value=0, value=1
            )

            submitted = st.form_submit_button(
                "Save Product",
                use_container_width=True
            )

            if submitted:

                if not model.strip():
                    st.error("Please enter a model.")
                else:

                    write("""
                    INSERT INTO products
                    (category,model,variant,color,storage,
                    condition,cost,price,currency,quantity,
                    min_stock,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
                    """, (
                        category, model, variant, color,
                        storage, condition, cost, price,
                        currency, quantity, minimum,
                        str(date.today())
                    ))

                    st.success("Apple product added.")
                    st.rerun()

    data = products()

    st.subheader("Product Catalog")

    if not data.empty:

        search = st.text_input("Search Apple products")

        if search:
            data = data[
                data.astype(str).apply(
                    lambda x: x.str.contains(
                        search, case=False, na=False
                    )
                ).any(axis=1)
            ]

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )

        with st.expander("Update Product"):

            product_id = st.selectbox(
                "Product ID", data.id.tolist()
            )

            row = data[data.id == product_id].iloc[0]

            with st.form("update_product"):

                new_price = st.number_input(
                    "Selling Price",
                    min_value=0.0,
                    value=float(row.price)
                )

                new_cost = st.number_input(
                    "Purchase Cost",
                    min_value=0.0,
                    value=float(row.cost)
                )

                new_stock = st.number_input(
                    "Quantity",
                    min_value=0,
                    value=int(row.quantity)
                )

                if st.form_submit_button("Update"):

                    write("""
                    UPDATE products
                    SET price=?, cost=?, quantity=?
                    WHERE id=?
                    """, (
                        new_price, new_cost,
                        new_stock, product_id
                    ))

                    st.success("Product updated.")
                    st.rerun()

    else:
        st.info("Add your first Apple product.")


# ---------------- DEVICE TRACKING ----------------

elif page == "Device Tracking":

    header(
        "Device Tracking",
        "Serial Number, IMEI and warranty management"
    )

    p = products()

    if p.empty:
        st.info("Add products first.")

    else:

        with st.form("device_form"):

            product_id = st.selectbox(
                "Product",
                p.id.tolist(),
                format_func=lambda x:
                f'{p[p.id == x].iloc[0]["model"]} '
                f'({p[p.id == x].iloc[0]["category"]})'
            )

            serial = st.text_input("Serial Number")
            imei = st.text_input("IMEI")

            warranty = st.date_input(
                "Warranty Expiry",
                value=date.today()
            )

            submitted = st.form_submit_button(
                "Register Device"
            )

            if submitted:

                if not serial.strip() and not imei.strip():
                    st.error("Enter Serial Number or IMEI.")

                else:
                    try:
                        write("""
                        INSERT INTO devices
                        (product_id,serial,imei,warranty)
                        VALUES (?,?,?,?)
                        """, (
                            product_id,
                            serial.strip() or None,
                            imei.strip() or None,
                            str(warranty)
                        ))

                        st.success("Device registered.")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error("Serial Number or IMEI already exists.")

    data = read("""
    SELECT devices.id, products.category,
    products.model, devices.serial, devices.imei,
    devices.warranty, devices.status
    FROM devices
    JOIN products ON products.id=devices.product_id
    ORDER BY devices.id DESC
    """)

    st.subheader("Registered Devices")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- CUSTOMERS ----------------

elif page == "Customers":

    header("Customers", "Customer database")

    with st.form("customer_form"):

        name = st.text_input("Customer Name")
        phone = st.text_input("Phone")
        email = st.text_input("Email")

        if st.form_submit_button("Add Customer"):

            if name.strip():

                write("""
                INSERT INTO customers(name,phone,email)
                VALUES(?,?,?)
                """, (name, phone, email))

                st.success("Customer added.")
                st.rerun()

            else:
                st.error("Enter customer name.")

    data = read("SELECT * FROM customers")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- SUPPLIERS ----------------

elif page == "Suppliers":

    header("Suppliers", "Manage Apple suppliers")

    with st.form("supplier_form"):

        name = st.text_input("Supplier Name")
        phone = st.text_input("Phone")

        if st.form_submit_button("Add Supplier"):

            if name.strip():

                write("""
                INSERT INTO suppliers(name,phone)
                VALUES(?,?)
                """, (name, phone))

                st.success("Supplier added.")
                st.rerun()

            else:
                st.error("Enter supplier name.")

    data = read("SELECT * FROM suppliers")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- PURCHASES ----------------

elif page == "Purchases":

    header("Purchases", "Record Apple inventory purchases")

    p = products()
    suppliers = read("SELECT * FROM suppliers")

    if p.empty:
        st.info("Add products first.")

    elif suppliers.empty:
        st.info("Add suppliers first.")

    else:

        with st.form("purchase_form"):

            product_id = st.selectbox(
                "Product", p.id.tolist(),
                format_func=lambda x:
                p[p.id == x].iloc[0]["model"]
            )

            supplier_id = st.selectbox(
                "Supplier",
                suppliers.id.tolist(),
                format_func=lambda x:
                suppliers[suppliers.id == x].iloc[0]["name"]
            )

            a,b,c = st.columns(3)

            qty = a.number_input(
                "Quantity", min_value=1, step=1
            )

            cost = b.number_input(
                "Unit Cost", min_value=0.0
            )

            currency = c.selectbox(
                "Currency", ["JOD", "USD"]
            )

            if st.form_submit_button("Record Purchase"):

                supplier = suppliers[
                    suppliers.id == supplier_id
                ].iloc[0]["name"]

                product = p[
                    p.id == product_id
                ].iloc[0]["model"]

                write("""
                INSERT INTO purchases
                (supplier,product,quantity,cost,total,currency,purchase_date)
                VALUES (?,?,?,?,?,?,?)
                """, (
                    supplier, product, qty, cost,
                    qty * cost, currency, str(date.today())
                ))

                write("""
                UPDATE products
                SET quantity=quantity+?, cost=?
                WHERE id=?
                """, (qty, cost, product_id))

                write("""
                INSERT INTO movements
                (product,movement,quantity,movement_date)
                VALUES (?,?,?,?)
                """, (
                    product, "Purchase", qty, str(date.today())
                ))

                st.success("Purchase recorded.")
                st.rerun()

    data = read("SELECT * FROM purchases ORDER BY id DESC")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- SALES ----------------

elif page == "Sales & POS":

    header("Sales & POS", "Apple Store point of sale")

    p = products()
    customers = read("SELECT * FROM customers")

    if p.empty:
        st.info("Add Apple products first.")

    else:

        with st.form("sale_form"):

            product_id = st.selectbox(
                "Product",
                p.id.tolist(),
                format_func=lambda x:
                f'{p[p.id == x].iloc[0]["model"]} '
                f'(Stock: {p[p.id == x].iloc[0]["quantity"]})'
            )

            row = p[p.id == product_id].iloc[0]

            customer_options = ["Walk-in"] + customers.name.tolist()

            customer = st.selectbox(
                "Customer", customer_options
            )

            a,b,c = st.columns(3)

            qty = a.number_input(
                "Quantity",
                min_value=1,
                max_value=max(1, int(row.quantity)),
                step=1
            )

            price = b.number_input(
                "Unit Price",
                min_value=0.0,
                value=float(row.price)
            )

            discount = c.number_input(
                "Discount",
                min_value=0.0
            )

            currency = st.selectbox(
                "Currency", ["JOD", "USD"]
            )

            payment = st.selectbox(
                "Payment",
                ["Cash", "Card", "Bank Transfer", "Other"]
            )

            if st.form_submit_button(
                "Create Invoice",
                use_container_width=True
            ):

                subtotal = qty * price
                total = subtotal - discount

                if qty > row.quantity:
                    st.error("Insufficient stock.")

                elif discount > subtotal:
                    st.error("Discount exceeds subtotal.")

                else:

                    invoice = "NOVA-" + datetime.now().strftime(
                        "%Y%m%d%H%M%S"
                    )

                    write("""
                    INSERT INTO sales
                    (invoice,customer,product,quantity,
                    price,discount,total,currency,payment,sale_date)
                    VALUES (?,?,?,?,?,?,?,?,?,?)
                    """, (
                        invoice, customer, row.model,
                        qty, price, discount, total,
                        currency, payment, str(date.today())
                    ))

                    write("""
                    UPDATE products
                    SET quantity=quantity-?
                    WHERE id=?
                    """, (qty, product_id))

                    write("""
                    INSERT INTO movements
                    (product,movement,quantity,movement_date)
                    VALUES (?,?,?,?)
                    """, (
                        row.model, "Sale", -qty, str(date.today())
                    ))

                    st.success(
                        f"Invoice {invoice} created. Total: {total:.2f} {currency}"
                    )

                    st.rerun()

    data = read("SELECT * FROM sales ORDER BY id DESC")

    st.subheader("Sales Invoices")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- INVENTORY ----------------

elif page == "Inventory":

    header("Inventory", "Apple stock management")

    data = products()

    if not data.empty:

        data["Stock Status"] = data.apply(
            lambda r:
            "Low Stock" if r.quantity <= r.min_stock
            else "In Stock",
            axis=1
        )

        st.dataframe(
            data,
            use_container_width=True,
            hide_index=True
        )

        movements = read("""
        SELECT * FROM movements
        ORDER BY id DESC
        """)

        st.subheader("Stock Movements")
        st.dataframe(
            movements,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Inventory is empty.")


# ---------------- EXPENSES ----------------

elif page == "Expenses":

    header("Expenses", "Store operating expenses")

    with st.form("expense_form"):

        title = st.text_input("Expense Description")

        a,b = st.columns(2)

        amount = a.number_input(
            "Amount", min_value=0.0
        )

        currency = b.selectbox(
            "Currency", ["JOD", "USD"]
        )

        if st.form_submit_button("Add Expense"):

            if title.strip():

                write("""
                INSERT INTO expenses
                (title,amount,currency,expense_date)
                VALUES (?,?,?,?)
                """, (
                    title, amount, currency, str(date.today())
                ))

                st.success("Expense recorded.")
                st.rerun()

    data = read("SELECT * FROM expenses ORDER BY id DESC")
    st.dataframe(data, use_container_width=True, hide_index=True)


# ---------------- REPORTS ----------------

elif page == "Reports":

    header("Reports & Analytics", "Business performance")

    sales = read("SELECT * FROM sales")
    p = products()

    if not sales.empty:

        for curr in ["JOD", "USD"]:

            total = sales[
                sales.currency == curr
            ].total.sum()

            st.metric(
                f"Sales Revenue · {curr}",
                f"{total:,.2f} {curr}"
            )

    else:
        st.info("Sales reports will appear after your first sale.")

    if not p.empty:

        st.subheader("Stock by Apple Category")
        st.bar_chart(
            p.groupby("category").quantity.sum()
        )


# ---------------- SETTINGS ----------------

elif page == "Settings":

    header("Settings & Backup", "Store configuration")

    st.markdown("### NOVA Apple Store")

    st.info(
        "Your database is stored in nova_apple_store.db. "
        "Download backups regularly."
    )

    try:
        with open(DB, "rb") as file:

            st.download_button(
                "Download Database Backup",
                data=file,
                file_name="nova_apple_backup.db",
                mime="application/octet-stream"
            )

    except FileNotFoundError:
        st.warning("Database not found.")
