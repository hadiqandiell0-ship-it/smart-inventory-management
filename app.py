
import streamlit as st
import sqlite3
import hashlib
import secrets
import html

# =====================================================
# 1) PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="نظام إدارة المخزون",
    page_icon="📦",
    layout="wide"
)

DB_NAME = "inventory.db"

# =====================================================
# 2) CATALOG
# =====================================================
pro_colors = ["Burgundy", "Glacier", "Silver", "Black"]

catalog = [
    ["iPhone", "iPhone 18 Pro", pro_colors,
     [["256GB", 1199], ["512GB", 1399], ["1TB", 1799], ["2TB", 2399]]],
    ["iPhone", "iPhone 18 Pro Max", pro_colors,
     [["256GB", 1299], ["512GB", 1499], ["1TB", 1899], ["2TB", 2499]]],
    ["iPhone", "iPhone Duo", ["Star White", "Night Sky"],
     [["256GB", 1999], ["512GB", 2199], ["1TB", 2599], ["2TB", 3199]]],
    ["iPhone", "iPhone Air", ["Sky Blue", "Light Gold", "Cloud White", "Space Black"],
     [["256GB", 1099]]],
    ["iPhone", "iPhone 17", ["Black", "White", "Mist Blue", "Sage", "Lavender"],
     [["256GB", 899]]],
    ["iPhone", "iPhone 17e", ["Black", "White", "Soft Pink"],
     [["256GB", 699]]],
    ["iPad", "iPad Pro 11-inch (M5)", ["Space Black", "Silver"],
     [["256GB", 1199]]],
    ["iPad", "iPad Air 11-inch (M4)", ["Space Gray", "Starlight", "Blue", "Purple"],
     [["128GB", 749]]],
    ["iPad", "iPad mini (A20 Pro)", ["Midnight", "Starlight"],
     [["128GB", 699]]],
    ["iPad", "iPad (A16)", ["Blue", "Pink", "Yellow", "Silver"],
     [["128GB", 449]]],
    ["Mac", "MacBook Neo", ["Silver", "Blush", "Citrus", "Indigo"],
     [["256GB", 699], ["512GB", 799]]],
    ["Mac", "MacBook Air 13-inch (M5)", ["Sky Blue", "Silver", "Starlight", "Midnight"],
     [["512GB", 1299]]],
    ["Mac", "MacBook Pro 14-inch (M6)", ["Space Black", "Silver"],
     [["1TB", 1999]]],
    ["Mac", "iMac 24-inch (M6)", ["Blue", "Green", "Pink", "Silver"],
     [["256GB", 1499]]],
    ["Mac", "Mac mini (M6)", ["Silver"], [["Base", 899]]],
    ["Mac", "Mac Studio (M5 Max)", ["Silver"], [["Base", 2499]]],
    ["Watch", "Apple Watch Series 12",
     ["Black", "Space Gray", "Light Gold", "Dark Bronze"],
     [["42mm", 399], ["46mm", 449]]],
    ["Watch", "Apple Watch Ultra 4", ["Natural", "Black"],
     [["Standard", 799]]],
    ["AirPods", "AirPods 5", ["White"], [["Standard", 129]]],
    ["AirPods", "AirPods Pro 3", ["White"], [["Standard", 249]]],
    ["AirPods", "AirPods Max 2", ["Midnight", "Starlight", "Blue"],
     [["Standard", 549]]],
    ["Accessories", "Apple TV 4K", ["Black"], [["Standard", 299]]],
    ["Accessories", "HomePod mini 2", ["White"], [["Standard", 149]]],
]

CATEGORIES = [
    "iPhone", "iPad", "Mac", "Watch",
    "AirPods", "Accessories", "Other"
]

# =====================================================
# 3) DATABASE
# =====================================================
def connect_db():
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return f"{salt}${hashed}"


def check_password(password, stored):
    try:
        salt, saved_hash = stored.split("$")
        return hash_password(password, salt).split("$")[1] == saved_hash
    except Exception:
        return False


def initialize_database():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            model TEXT NOT NULL,
            color TEXT DEFAULT '',
            storage TEXT DEFAULT '',
            price REAL NOT NULL DEFAULT 0,
            quantity INTEGER NOT NULL DEFAULT 0,
            reorder_level INTEGER NOT NULL DEFAULT 3
        )
    """)

    # Add reorder_level if an older database does not have it
    columns = [
        row["name"]
        for row in cur.execute("PRAGMA table_info(products)").fetchall()
    ]

    if "reorder_level" not in columns:
        cur.execute("""
            ALTER TABLE products
            ADD COLUMN reorder_level INTEGER NOT NULL DEFAULT 3
        """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice TEXT,
            product TEXT,
            quantity INTEGER,
            total REAL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT,
            quantity INTEGER,
            unit_cost REAL,
            total REAL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product TEXT,
            serial TEXT,
            imei TEXT,
            warranty TEXT
        )
    """)

    # Default password
    cur.execute(
        "SELECT value FROM settings WHERE key = 'password'"
    )

    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?)",
            ("password", hash_password("1234"))
        )

    # Default reorder level for new products
    cur.execute(
        "SELECT value FROM settings WHERE key = 'default_reorder'"
    )

    if cur.fetchone() is None:
        cur.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?)",
            ("default_reorder", "3")
        )

    # Insert catalog products only when the database is empty
    cur.execute("SELECT COUNT(*) AS total FROM products")

    if cur.fetchone()["total"] == 0:
        for item in catalog:
            for color in item[2]:
                for option in item[3]:
                    quantity = 3 + (
                        cur.execute("SELECT COUNT(*) FROM products").fetchone()[0] % 10
                    )

                    cur.execute("""
                        INSERT INTO products
                        (category, model, color, storage, price, quantity, reorder_level)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (
                        item[0], item[1], color,
                        option[0], option[1], quantity, 3
                    ))

    conn.commit()
    conn.close()


def get_setting(key):
    conn = connect_db()
    result = conn.execute(
        "SELECT value FROM settings WHERE key = ?",
        (key,)
    ).fetchone()
    conn.close()
    return result["value"] if result else None


def set_setting(key, value):
    conn = connect_db()
    conn.execute("""
        INSERT INTO settings (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, str(value)))
    conn.commit()
    conn.close()


def get_products():
    conn = connect_db()
    result = conn.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in result]


def add_product(category, model, color, storage, price, quantity, reorder):
    conn = connect_db()
    conn.execute("""
        INSERT INTO products
        (category, model, color, storage, price, quantity, reorder_level)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (category, model, color, storage, price, quantity, reorder))
    conn.commit()
    conn.close()


def update_product(product_id, category, model, color,
                   storage, price, quantity, reorder):
    conn = connect_db()
    conn.execute("""
        UPDATE products
        SET category=?, model=?, color=?, storage=?,
            price=?, quantity=?, reorder_level=?
        WHERE id=?
    """, (
        category, model, color, storage,
        price, quantity, reorder, product_id
    ))
    conn.commit()
    conn.close()


def delete_product(product_id):
    conn = connect_db()
    conn.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()


def update_quantity(product_id, new_quantity):
    conn = connect_db()
    conn.execute(
        "UPDATE products SET quantity=? WHERE id=?",
        (new_quantity, product_id)
    )
    conn.commit()
    conn.close()


def get_records(table):
    allowed = ["sales", "purchases", "devices"]
    if table not in allowed:
        return []

    conn = connect_db()
    result = conn.execute(
        f"SELECT * FROM {table} ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in result]


def initialize_records():
    conn = connect_db()
    conn.close()


initialize_database()

# =====================================================
# 4) LANGUAGE
# =====================================================
language = st.radio(
    "Language",
    ["العربية", "English"],
    horizontal=True,
    label_visibility="collapsed"
)

ar = language == "العربية"
direction = "rtl" if ar else "ltr"

# =====================================================
# 5) TRANSLATIONS
# =====================================================
TEXT = {
    "home": "الرئيسية" if ar else "Home",
    "dashboard": "لوحة التحكم" if ar else "Dashboard",
    "products": "المنتجات" if ar else "Products",
    "sales": "المبيعات" if ar else "Sales",
    "purchases": "المشتريات" if ar else "Purchases",
    "devices": "الأجهزة" if ar else "Devices",
    "inventory": "المخزون" if ar else "Inventory",
    "reports": "التقارير" if ar else "Reports",
    "settings": "الإعدادات" if ar else "Settings",
    "search": "بحث" if ar else "Search",
    "product": "المنتج" if ar else "Product",
    "category": "الفئة" if ar else "Category",
    "model": "الموديل" if ar else "Model",
    "color": "اللون" if ar else "Color",
    "storage": "السعة" if ar else "Storage",
    "price": "السعر" if ar else "Price",
    "quantity": "الكمية" if ar else "Quantity",
    "reorder": "حد إعادة الطلب" if ar else "Reorder Level",
    "add": "إضافة" if ar else "Add",
    "edit": "تعديل المنتج" if ar else "Edit Product",
    "delete": "حذف المنتج" if ar else "Delete Product",
    "save": "حفظ التغييرات" if ar else "Save Changes",
    "confirm": "تأكيد الحذف" if ar else "Confirm Delete",
    "all": "الكل" if ar else "All",
    "filter": "تصفية حسب الفئة" if ar else "Filter by Category",
    "low_only": "المخزون المنخفض فقط" if ar else "Low Stock Only",
    "available": "متوفر" if ar else "Available",
    "low": "منخفض" if ar else "Low",
    "out": "نفد" if ar else "Out",
    "stock_value": "قيمة المخزون" if ar else "Inventory Value",
    "total_products": "عدد الأصناف" if ar else "Total Products",
    "total_quantity": "إجمالي الكمية" if ar else "Total Units",
    "low_stock": "أصناف تحتاج إعادة طلب" if ar else "Items to Reorder",
    "sales_total": "إجمالي المبيعات" if ar else "Total Sales",
    "purchase_total": "إجمالي المشتريات" if ar else "Total Purchases",
    "no_products": "لا توجد منتجات حالياً" if ar else "No products available",
    "added": "تمت إضافة المنتج بنجاح" if ar else "Product added successfully",
    "updated": "تم تحديث المنتج بنجاح" if ar else "Product updated successfully",
    "deleted": "تم حذف المنتج بنجاح" if ar else "Product deleted successfully",
    "saved": "تم الحفظ بنجاح" if ar else "Saved successfully",
    "required": "يرجى إدخال اسم المنتج والسعر" if ar else "Enter a product name and price",
    "already_exists": "هذا المنتج موجود مسبقاً" if ar else "This product already exists",
    "select": "اختر المنتج" if ar else "Select Product",
    "password": "كلمة المرور" if ar else "Password",
    "login": "دخول" if ar else "Sign in",
    "wrong_password": "كلمة المرور غير صحيحة" if ar else "Incorrect password",
    "logout": "تسجيل الخروج" if ar else "Logout",
    "add_product": "إضافة منتج جديد" if ar else "Add New Product",
    "low_message": "منتجات وصلت إلى حد إعادة الطلب" if ar else "Products have reached their reorder level",
    "no_low": "لا توجد منتجات تحتاج إلى إعادة طلب حالياً" if ar else "No products need reordering right now",
    "quantity_available": "الكمية المتوفرة" if ar else "Available Quantity",
    "discount": "الخصم" if ar else "Discount",
    "total": "المجموع" if ar else "Total",
    "invoice": "إنشاء الفاتورة" if ar else "Create Invoice",
    "unit_cost": "تكلفة القطعة" if ar else "Unit Cost",
    "record_purchase": "تسجيل المشتريات" if ar else "Record Purchase",
    "serial": "الرقم التسلسلي" if ar else "Serial Number",
    "imei": "رقم IMEI" if ar else "IMEI",
    "warranty": "انتهاء الكفالة" if ar else "Warranty Expiry",
    "register": "تسجيل الجهاز" if ar else "Register Device",
    "change_password": "تغيير كلمة المرور" if ar else "Change Password",
    "old_password": "كلمة المرور الحالية" if ar else "Current Password",
    "new_password": "كلمة المرور الجديدة" if ar else "New Password",
    "confirm_password": "تأكيد كلمة المرور" if ar else "Confirm Password",
    "update_password": "تحديث كلمة المرور" if ar else "Update Password",
    "password_changed": "تم تغيير كلمة المرور بنجاح" if ar else "Password changed successfully",
    "incorrect_old": "كلمة المرور الحالية غير صحيحة" if ar else "Current password is incorrect",
    "password_mismatch": "كلمتا المرور غير متطابقتين" if ar else "Passwords do not match",
    "default_reorder": "حد التنبيه الافتراضي للمنتجات الجديدة" if ar else "Default Reorder Level for New Products",
}

# =====================================================
# 6) DESIGN - ORIGINAL STYLE
# =====================================================
style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&family=Inter:wght@300;400;600;700&display=swap');

html, body, .stApp p, .stApp label, .stApp input, .stApp button,
.stApp h1, .stApp h3, .stApp td, .stApp th {
    font-family: 'Inter', 'IBM Plex Sans Arabic', sans-serif;
}

.block-container {
    max-width: 1100px;
    direction: DIRECTION;
}

.hero {
    text-align: center;
    padding: 30px 8px;
}

.stApp .hero h1 {
    font-size: 40px;
    font-weight: 700;
}

.grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
    gap: 14px;
}

.card {
    background: rgba(128,128,140,.09);
    border-radius: 22px;
    padding: 24px;
    text-align: center;
}

.stButton button {
    border-radius: 999px;
}

button[kind="primary"] {
    background: #0071e3;
    border-color: #0071e3;
}

.wide {
    overflow-x: auto;
}

.wide table {
    width: 100%;
}

.wide th, .wide td {
    padding: 10px;
    text-align: center;
    border-bottom: 1px solid rgba(128,128,140,.2);
}

/* Menu and language */
div[role="radiogroup"] {
    flex-wrap: wrap;
    gap: 8px;
}

[data-testid="stRadioOption"] {
    margin: 0;
    padding: 7px 14px;
    border-radius: 10px;
    border: 1px solid rgba(128,128,128,.35);
}

[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) {
    display: none;
}

[data-testid="stRadioOption"]:has(input:checked) {
    background: #0071e3;
    border-color: #0071e3;
}

[data-testid="stRadioOption"]:has(input:checked) p {
    color: #fff;
}
</style>
"""

st.markdown(style.replace("DIRECTION", direction), unsafe_allow_html=True)

st.markdown(
    "### 📦 " + ("نظام إدارة المخزون" if ar else "Inventory Management System")
)

# =====================================================
# 7) LOGIN
# =====================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    _, login_col, _ = st.columns([1, 1.5, 1])

    with login_col:
        st.markdown(
            f"<div class='hero'><h1>{TEXT['login']}</h1></div>",
            unsafe_allow_html=True
        )

        typed = st.text_input(TEXT["password"], type="password")

        if st.button(TEXT["login"], type="primary", use_container_width=True):
            saved_password = get_setting("password")

            if check_password(typed, saved_password):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error(TEXT["wrong_password"])

    st.stop()

# =====================================================
# 8) NAVIGATION
# =====================================================
keys = [
    "home", "dashboard", "products", "sales",
    "purchases", "devices", "inventory", "reports", "settings"
]

titles = [TEXT[key] for key in keys]

selected_title = st.radio(
    "Menu",
    titles,
    horizontal=True,
    label_visibility="collapsed"
)

page = keys[titles.index(selected_title)]

st.markdown(
    f'<div class="hero"><h1>{selected_title}</h1></div>',
    unsafe_allow_html=True
)

# =====================================================
# 9) LOAD DATA
# =====================================================
products = get_products()
sales = get_records("sales")
purchases = get_records("purchases")
devices = get_records("devices")

default_reorder = int(get_setting("default_reorder") or 3)

def product_label(p):
    return (
        f"{p['model']} | {p['storage']} | {p['color']} | ID: {p['id']}"
    )


names = [product_label(p) for p in products]
product_by_label = {
    product_label(p): p for p in products
}

low_products = [
    p for p in products
    if p["quantity"] <= p["reorder_level"]
]

# =====================================================
# 10) RESTOCK ALERT
# =====================================================
if low_products:
    alert_text = (
        f"⚠️ **{len(low_products)} {TEXT['low_message']}**"
    )

    for p in low_products[:3]:
        alert_text += (
            f"\n\n- {p['model']} | {p['color']} | "
            f"{TEXT['quantity']}: {p['quantity']}"
        )

    if len(low_products) > 3:
        alert_text += (
            "\n\n" + (
                "راجع صفحة المخزون لمعرفة الباقي"
                if ar else
                "See the Inventory page for the remaining items"
            )
        )

    st.warning(alert_text)

# =====================================================
# 11) HOME PAGE
# =====================================================
if page == "home":

    search = st.text_input(TEXT["search"])

    models = []

    for p in products:
        if (
            search.lower() in p["model"].lower()
            and p["model"] not in models
        ):
            models.append(p["model"])

    cards = ""

    for model in models:
        colors = []
        units = 0
        lowest = None

        for p in products:
            if p["model"] == model:
                units += p["quantity"]

                if p["color"] not in colors:
                    colors.append(p["color"])

                if lowest is None or p["price"] < lowest:
                    lowest = p["price"]

        safe_model = html.escape(model)
        safe_colors = html.escape(", ".join(colors))

        cards += (
            f'<div class="card">'
            f'<h3>{safe_model}</h3>'
            f'<p>{safe_colors}</p>'
            f'<p><b>{"يبدأ من" if ar else "From"} ${lowest:,.2f}</b></p>'
            f'<p>{"المتوفر" if ar else "In stock"}: {units}</p>'
            f'</div>'
        )

    if cards:
        st.markdown(
            f'<div class="grid">{cards}</div>',
            unsafe_allow_html=True
        )
    else:
        st.info(TEXT["no_products"])

# =====================================================
# 12) DASHBOARD
# =====================================================
elif page == "dashboard":

    total_products = len(products)
    total_quantity = sum(p["quantity"] for p in products)

    inventory_value = sum(
        p["price"] * p["quantity"] for p in products
    )

    sales_total = sum(s["total"] for s in sales)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(TEXT["total_products"], total_products)
    c2.metric(TEXT["total_quantity"], total_quantity)
    c3.metric(TEXT["stock_value"], f"${inventory_value:,.2f}")
    c4.metric(TEXT["low_stock"], len(low_products))

    st.divider()

    st.subheader(TEXT["low_message"])

    if low_products:
        rows = []

        for p in low_products:
            rows.append([
                p["model"],
                p["color"],
                p["quantity"],
                p["reorder_level"]
            ])

        head = [
            TEXT["model"],
            TEXT["color"],
            TEXT["quantity"],
            TEXT["reorder"]
        ]

        render_table = True
    else:
        st.success(TEXT["no_low"])
        render_table = False

    st.divider()

    st.metric(TEXT["sales_total"], f"${sales_total:,.2f}")

    if render_table:
        table = '<div class="wide"><table><tr>'

        for title in head:
            table += f"<th>{html.escape(str(title))}</th>"

        table += "</tr>"

        for row in rows:
            table += "<tr>"
            for value in row:
                table += f"<td>{html.escape(str(value))}</td>"
            table += "</tr>"

        st.markdown(
            table + "</table></div>",
            unsafe_allow_html=True
        )

# =====================================================
# 13) PRODUCTS PAGE
# =====================================================
elif page == "products":

    tab_add, tab_edit = st.tabs([
        TEXT["add_product"],
        TEXT["edit"]
    ])

    # ADD PRODUCT
    with tab_add:

        with st.form("add_product_form", clear_on_submit=True):

            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox(
                    TEXT["category"],
                    CATEGORIES
                )

                model = st.text_input(TEXT["model"])
                color = st.text_input(TEXT["color"])

            with col2:
                storage = st.text_input(TEXT["storage"])

                price = st.number_input(
                    TEXT["price"],
                    min_value=0.0,
                    step=1.0
                )

                quantity = st.number_input(
                    TEXT["quantity"],
                    min_value=0,
                    step=1
                )

                reorder = st.number_input(
                    TEXT["reorder"],
                    min_value=0,
                    value=default_reorder,
                    step=1
                )

            add_clicked = st.form_submit_button(
                TEXT["add"],
                type="primary",
                use_container_width=True
            )

            if add_clicked:

                if not model.strip() or price <= 0:
                    st.error(TEXT["required"])

                else:
                    duplicate = any(
                        p["model"].lower() == model.strip().lower()
                        and p["color"].lower() == color.strip().lower()
                        and p["storage"].lower() == storage.strip().lower()
                        for p in products
                    )

                    if duplicate:
                        st.error(TEXT["already_exists"])

                    else:
                        add_product(
                            category,
                            model.strip(),
                            color.strip(),
                            storage.strip(),
                            price,
                            quantity,
                            reorder
                        )

                        st.success(TEXT["added"])
                        st.rerun()

    # EDIT / DELETE PRODUCT
    with tab_edit:

        products = get_products()
        names = [product_label(p) for p in products]
        product_by_label = {
            product_label(p): p for p in products
        }

        if not products:
            st.info(TEXT["no_products"])

        else:
            selected = st.selectbox(
                TEXT["select"],
                names
            )

            selected_product = product_by_label[selected]
            selected_id = selected_product["id"]

            with st.form("edit_product_form"):

                col1, col2 = st.columns(2)

                current_category = selected_product["category"]

                category_index = (
                    CATEGORIES.index(current_category)
                    if current_category in CATEGORIES else 0
                )

                with col1:
                    edit_category = st.selectbox(
                        TEXT["category"],
                        CATEGORIES,
                        index=category_index
                    )

                    edit_model = st.text_input(
                        TEXT["model"],
                        value=selected_product["model"]
                    )

                    edit_color = st.text_input(
                        TEXT["color"],
                        value=selected_product["color"]
                    )

                with col2:
                    edit_storage = st.text_input(
                        TEXT["storage"],
                        value=selected_product["storage"]
                    )

                    edit_price = st.number_input(
                        TEXT["price"],
                        min_value=0.0,
                        value=float(selected_product["price"]),
                        step=1.0
                    )

                    edit_quantity = st.number_input(
                        TEXT["quantity"],
                        min_value=0,
                        value=int(selected_product["quantity"]),
                        step=1
                    )

                    edit_reorder = st.number_input(
                        TEXT["reorder"],
                        min_value=0,
                        value=int(selected_product["reorder_level"]),
                        step=1
                    )

                save_clicked = st.form_submit_button(
                    TEXT["save"],
                    type="primary",
                    use_container_width=True
                )

                if save_clicked:

                    if not edit_model.strip() or edit_price <= 0:
                        st.error(TEXT["required"])

                    else:
                        update_product(
                            selected_id,
                            edit_category,
                            edit_model.strip(),
                            edit_color.strip(),
                            edit_storage.strip(),
                            edit_price,
                            edit_quantity,
                            edit_reorder
                        )

                        st.success(TEXT["updated"])
                        st.rerun()

            st.divider()

            st.subheader(TEXT["delete"])

            confirm_delete = st.checkbox(
                "أنا متأكد من حذف هذا المنتج"
                if ar else
                "I confirm that I want to delete this product"
            )

            if st.button(
                TEXT["confirm"],
                type="primary",
                disabled=not confirm_delete
            ):
                delete_product(selected_id)
                st.success(TEXT["deleted"])
                st.rerun()

# =====================================================
# 14) SALES PAGE
# =====================================================
elif page == "sales":

    if not products:
        st.info(TEXT["no_products"])

    else:
        selected = st.selectbox(
            TEXT["select"],
            names
        )

        p = product_by_label[selected]

        st.write(
            f"{TEXT['quantity_available']}: {p['quantity']} | "
            f"${p['price']:,.2f}"
        )

        amount = st.number_input(
            TEXT["quantity"],
            min_value=1,
            value=1,
            step=1
        )

        discount = st.number_input(
            TEXT["discount"],
            min_value=0.0,
            value=0.0,
            step=1.0
        )

        total = p["price"] * amount - discount

        st.metric(TEXT["total"], f"${total:,.2f}")

        if st.button(
            TEXT["invoice"],
            type="primary",
            use_container_width=True
        ):

            if amount > p["quantity"]:
                st.error(
                    "المخزون لا يكفي"
                    if ar else
                    "Not enough stock"
                )

            elif discount > p["price"] * amount:
                st.error(
                    "الخصم أكبر من المجموع"
                    if ar else
                    "Discount is greater than the total"
                )

            else:
                invoice = f"INV-{len(sales) + 1:04d}"

                conn = connect_db()

                conn.execute(
                    "UPDATE products SET quantity = quantity - ? WHERE id = ?",
                    (amount, p["id"])
                )

                conn.execute("""
                    INSERT INTO sales (invoice, product, quantity, total)
                    VALUES (?, ?, ?, ?)
                """, (invoice, selected, amount, total))

                conn.commit()
                conn.close()

                st.success(
                    "تم إنشاء الفاتورة وتحديث المخزون"
                    if ar else
                    "Invoice created and stock updated"
                )

                st.rerun()

    st.divider()
    st.subheader(
        "سجل المبيعات" if ar else "Sales History"
    )

    sales = get_records("sales")

    if sales:
        head = (
            ["الفاتورة", "المنتج", "الكمية", "المجموع"]
            if ar else
            ["Invoice", "Product", "Quantity", "Total"]
        )

        rows = [
            [s["invoice"], s["product"], s["quantity"], f"${s['total']:,.2f}"]
            for s in sales
        ]

        table = '<div class="wide"><table><tr>'

        for title in head:
            table += f"<th>{html.escape(str(title))}</th>"

        table += "</tr>"

        for row in rows:
            table += "<tr>"
            for value in row:
                table += f"<td>{html.escape(str(value))}</td>"
            table += "</tr>"

        st.markdown(
            table + "</table></div>",
            unsafe_allow_html=True
        )

# =====================================================
# 15) PURCHASES PAGE
# =====================================================
elif page == "purchases":

    if not products:
        st.info(TEXT["no_products"])

    else:
        selected = st.selectbox(
            TEXT["select"],
            names
        )

        p = product_by_label[selected]

        amount = st.number_input(
            TEXT["quantity"],
            min_value=1,
            value=1,
            step=1
        )

        cost = st.number_input(
            TEXT["unit_cost"],
            min_value=0.0,
            step=1.0
        )

        total = amount * cost

        st.metric(TEXT["total"], f"${total:,.2f}")

        if st.button(
            TEXT["record_purchase"],
            type="primary",
            use_container_width=True
        ):

            conn = connect_db()

            conn.execute(
                "UPDATE products SET quantity = quantity + ? WHERE id = ?",
                (amount, p["id"])
            )

            conn.execute("""
                INSERT INTO purchases (product, quantity, unit_cost, total)
                VALUES (?, ?, ?, ?)
            """, (selected, amount, cost, total))

            conn.commit()
            conn.close()

            st.success(
                "تم تسجيل المشتريات وتحديث المخزون"
                if ar else
                "Purchase recorded and stock updated"
            )

            st.rerun()

    st.divider()

    st.subheader(
        "سجل المشتريات" if ar else "Purchase History"
    )

    purchases = get_records("purchases")

    if purchases:
        head = (
            ["المنتج", "الكمية", "تكلفة القطعة", "المجموع"]
            if ar else
            ["Product", "Quantity", "Unit Cost", "Total"]
        )

        rows = [
            [
                p["product"],
                p["quantity"],
                f"${p['unit_cost']:,.2f}",
                f"${p['total']:,.2f}"
            ]
            for p in purchases
        ]

        table = '<div class="wide"><table><tr>'

        for title in head:
            table += f"<th>{html.escape(str(title))}</th>"

        table += "</tr>"

        for row in rows:
            table += "<tr>"
            for value in row:
                table += f"<td>{html.escape(str(value))}</td>"
            table += "</tr>"

        st.markdown(
            table + "</table></div>",
            unsafe_allow_html=True
        )

# =====================================================
# 16) DEVICES PAGE
# =====================================================
elif page == "devices":

    if not products:
        st.info(TEXT["no_products"])

    else:
        selected = st.selectbox(
            TEXT["select"],
            names
        )

        serial = st.text_input(TEXT["serial"]).strip().upper()
        imei = st.text_input(TEXT["imei"]).strip()
        warranty = st.text_input(TEXT["warranty"])

        if st.button(
            TEXT["register"],
            type="primary",
            use_container_width=True
        ):

            devices = get_records("devices")

            repeated = any(
                (serial and serial == d["serial"])
                or (imei and imei == d["imei"])
                for d in devices
            )

            if not serial and not imei:
                st.error(
                    "أدخل الرقم التسلسلي أو IMEI"
                    if ar else
                    "Enter a serial number or IMEI"
                )

            elif imei and (
                len(imei) != 15 or not imei.isdigit()
            ):
                st.error(
                    "يجب أن يتكون IMEI من 15 رقماً"
                    if ar else
                    "IMEI must contain 15 digits"
                )

            elif repeated:
                st.error(
                    "الجهاز مسجل مسبقاً"
                    if ar else
                    "Device already registered"
                )

            else:
                conn = connect_db()

                conn.execute("""
                    INSERT INTO devices (product, serial, imei, warranty)
                    VALUES (?, ?, ?, ?)
                """, (selected, serial, imei, warranty))

                conn.commit()
                conn.close()

                st.success(
                    "تم تسجيل الجهاز"
                    if ar else
                    "Device registered"
                )

                st.rerun()

    st.divider()

    st.subheader(
        "الأجهزة المسجلة" if ar else "Registered Devices"
    )

    devices = get_records("devices")

    if devices:
        head = (
            ["المنتج", "الرقم التسلسلي", "IMEI", "الكفالة"]
            if ar else
            ["Product", "Serial Number", "IMEI", "Warranty"]
        )

        rows = [
            [d["product"], d["serial"], d["imei"], d["warranty"]]
            for d in devices
        ]

        table = '<div class="wide"><table><tr>'

        for title in head:
            table += f"<th>{html.escape(str(title))}</th>"

        table += "</tr>"

        for row in rows:
            table += "<tr>"
            for value in row:
                table += f"<td>{html.escape(str(value))}</td>"
            table += "</tr>"

        st.markdown(
            table + "</table></div>",
            unsafe_allow_html=True
        )

# =====================================================
# 17) INVENTORY PAGE
# =====================================================
elif page == "inventory":

    products = get_products()

    if not products:
        st.info(TEXT["no_products"])

    else:
        categories = [TEXT["all"]] + sorted(
            list(set(p["category"] for p in products))
        )

        col1, col2 = st.columns(2)

        with col1:
            selected_category = st.selectbox(
                TEXT["filter"],
                categories
            )

        with col2:
            only_low = st.checkbox(TEXT["low_only"])

        filtered = []

        for p in products:

            if (
                selected_category != TEXT["all"]
                and p["category"] != selected_category
            ):
                continue

            if only_low and p["quantity"] > p["reorder_level"]:
                continue

            filtered.append(p)

        head = [
            TEXT["category"],
            TEXT["model"],
            TEXT["color"],
            TEXT["storage"],
            TEXT["price"],
            TEXT["quantity"],
            TEXT["reorder"],
            TEXT["stock_value"],
            TEXT["status"] if "status" in TEXT else (
                "الحالة" if ar else "Status"
            )
        ]

        rows = []

        for p in filtered:

            if p["quantity"] == 0:
                status = TEXT["out"]
            elif p["quantity"] <= p["reorder_level"]:
                status = TEXT["low"]
            else:
                status = TEXT["available"]

            value = p["price"] * p["quantity"]

            rows.append([
                p["category"],
                p["model"],
                p["color"],
                p["storage"],
                f"${p['price']:,.2f}",
                p["quantity"],
                p["reorder_level"],
                f"${value:,.2f}",
                status
            ])

        if rows:
            table = '<div class="wide"><table><tr>'

            for title in head:
                table += f"<th>{html.escape(str(title))}</th>"

            table += "</tr>"

            for row in rows:
                table += "<tr>"
                for value in row:
                    table += f"<td>{html.escape(str(value))}</td>"
                table += "</tr>"

            st.markdown(
                table + "</table></div>",
                unsafe_allow_html=True
            )
        else:
            st.info(TEXT["no_products"])

        total_value = sum(
            p["price"] * p["quantity"] for p in filtered
        )

        st.divider()
        st.metric(TEXT["stock_value"], f"${total_value:,.2f}")

# =====================================================
# 18) REPORTS PAGE
# =====================================================
elif page == "reports":

    products = get_products()
    sales = get_records("sales")
    purchases = get_records("purchases")

    sold = sum(s["total"] for s in sales)
    bought = sum(p["total"] for p in purchases)

    inventory_value = sum(
        p["price"] * p["quantity"] for p in products
    )

    a, b, c = st.columns(3)

    a.metric(TEXT["sales_total"], f"${sold:,.2f}")
    b.metric(TEXT["purchase_total"], f"${bought:,.2f}")
    c.metric(TEXT["stock_value"], f"${inventory_value:,.2f}")

    st.divider()

    st.subheader(
        "المخزون حسب الفئة" if ar else "Inventory by Category"
    )

    categories = []

    for p in products:
        if p["category"] not in categories:
            categories.append(p["category"])

    head = (
        ["الفئة", "عدد القطع", "قيمة المخزون"]
        if ar else
        ["Category", "Units", "Inventory Value"]
    )

    rows = []

    for category in categories:
        units = sum(
            p["quantity"] for p in products
            if p["category"] == category
        )

        value = sum(
            p["price"] * p["quantity"] for p in products
            if p["category"] == category
        )

        rows.append([category, units, f"${value:,.2f}"])

    table = '<div class="wide"><table><tr>'

    for title in head:
        table += f"<th>{html.escape(str(title))}</th>"

    table += "</tr>"

    for row in rows:
        table += "<tr>"
        for value in row:
            table += f"<td>{html.escape(str(value))}</td>"
        table += "</tr>"

    st.markdown(
        table + "</table></div>",
        unsafe_allow_html=True
    )

# =====================================================
# 19) SETTINGS PAGE
# =====================================================
elif page == "settings":

    st.subheader(TEXT["change_password"])

    with st.form("change_password_form"):

        old_password = st.text_input(
            TEXT["old_password"],
            type="password"
        )

        new_password = st.text_input(
            TEXT["new_password"],
            type="password"
        )

        confirm_password = st.text_input(
            TEXT["confirm_password"],
            type="password"
        )

        change_clicked = st.form_submit_button(
            TEXT["update_password"],
            use_container_width=True
        )

        if change_clicked:

            saved_password = get_setting("password")

            if not check_password(old_password, saved_password):
                st.error(TEXT["incorrect_old"])

            elif new_password != confirm_password:
                st.error(TEXT["password_mismatch"])

            elif len(new_password) < 4:
                st.error(
                    "كلمة المرور يجب أن تكون 4 أحرف على الأقل"
                    if ar else
                    "Password must be at least 4 characters"
                )

            else:
                set_setting(
                    "password",
                    hash_password(new_password)
                )

                st.success(TEXT["password_changed"])

    st.divider()

    st.subheader(
        "إعدادات المخزون" if ar else "Inventory Settings"
    )

    new_default = st.number_input(
        TEXT["default_reorder"],
        min_value=0,
        value=int(default_reorder),
        step=1
    )

    if st.button(
        "حفظ الإعدادات" if ar else "Save Settings"
    ):
        set_setting("default_reorder", new_default)
        st.success(TEXT["saved"])
        st.rerun()

    st.divider()

    st.subheader(
        "معلومات النظام" if ar else "System Information"
    )

    st.write(
        "اسم النظام: نظام إدارة المخزون"
        if ar else
        "System Name: Inventory Management System"
    )

    st.write(
        "قاعدة البيانات: SQLite"
        if ar else
        "Database: SQLite"
    )

    st.write(
        "الحفظ التلقائي: مفعل"
        if ar else
        "Auto Save: Enabled"
    )

    st.caption(
        "كلمة المرور الأولية: 1234"
        if ar else
        "Initial password: 1234"
    )

    st.divider()

    if st.button(
        TEXT["logout"],
        use_container_width=True
    ):
        st.session_state.logged_in = False
        st.rerun()
