import hmac
import os
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from html import escape

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Apple Store", page_icon="🍎", layout="wide",
                   initial_sidebar_state="collapsed")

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


def add_demo_stock():
    """Trial quantities so the app is not empty. Runs once, never over real records."""
    with db() as con:
        if con.execute("SELECT 1 FROM meta WHERE key='demo_stock'").fetchone():
            return
        real = con.execute("SELECT (SELECT COUNT(*) FROM sales) + "
                           "(SELECT COUNT(*) FROM purchases)").fetchone()[0]
        if not real:
            con.execute("UPDATE products SET quantity=3+(id*7)%10, min_stock=2 "
                        "WHERE quantity=0")
        con.execute("INSERT INTO meta VALUES ('demo_stock','1')")


initialize()
add_demo_stock()


# ================= LANGUAGE =================

if "lang" not in st.session_state:
    st.session_state.lang = "ar"


def L(en, ar):
    return ar if st.session_state.lang == "ar" else en


AR = {
    "iPhone": "آيفون", "iPad": "آيباد", "MacBook": "ماك بوك", "iMac": "آي ماك",
    "Mac mini": "ماك ميني", "Mac Studio": "ماك ستوديو", "Apple Watch": "ساعة Apple",
    "AirPods": "إيربودز", "Apple TV": "تلفاز Apple", "Apple Accessories": "الإكسسوارات",
    "New": "جديد", "Used": "مستعمل", "Refurbished": "مجدد",
    "Cash": "نقداً", "Card": "بطاقة", "Bank Transfer": "حوالة بنكية", "Other": "أخرى",
    "Walk-in": "زبون مباشر", "In stock": "متوفر", "Sold": "مباع",
    "In Stock": "متوفر", "Low Stock": "مخزون منخفض", "Out of Stock": "نفد",
    "Sale": "بيع", "Purchase": "شراء", "Adjustment": "تعديل", "Opening stock": "رصيد افتتاحي",
}

COLUMNS = {
    "id": "الرقم", "invoice": "الفاتورة", "customer": "الزبون", "product": "المنتج",
    "quantity": "الكمية", "price": "السعر", "discount": "الخصم", "total": "المجموع",
    "currency": "العملة", "payment": "الدفع", "sale_date": "تاريخ البيع",
    "supplier": "المورد", "cost": "التكلفة", "purchase_date": "تاريخ الشراء",
    "movement": "الحركة", "movement_date": "التاريخ", "title": "الوصف",
    "amount": "المبلغ", "expense_date": "التاريخ", "name": "الاسم", "phone": "الهاتف",
    "email": "البريد", "category": "الفئة", "model": "الموديل", "storage": "السعة",
    "color": "اللون", "condition": "الحالة", "serial": "الرقم التسلسلي",
    "imei": "IMEI", "warranty": "الكفالة", "status": "الوضع", "min_stock": "الحد الأدنى",
}


def tr(value):
    return AR.get(value, value) if st.session_state.lang == "ar" else value


def col_name(key):
    if st.session_state.lang == "ar":
        return COLUMNS.get(key, key)
    return key.replace("_", " ").title()


# ================= TOP BAR =================

PAGES = {
    "store": ("Store", "المتجر"), "dashboard": ("Dashboard", "لوحة التحكم"),
    "products": ("Products", "المنتجات"), "sales": ("Sales", "المبيعات"),
    "purchases": ("Purchases", "المشتريات"), "devices": ("Devices", "الأجهزة"),
    "inventory": ("Inventory", "المخزون"), "customers": ("Customers", "الزبائن"),
    "suppliers": ("Suppliers", "الموردون"), "expenses": ("Expenses", "المصاريف"),
    "reports": ("Reports", "التقارير"), "settings": ("Settings", "الإعدادات"),
}

if "page" not in st.session_state:
    st.session_state.page = "store"
# Keep the selected page when the language changes.
st.session_state.page = st.session_state.page

direction = "rtl" if st.session_state.lang == "ar" else "ltr"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp button,
.stApp li, .stApp h1, .stApp h2, .stApp h3 {
    font-family: 'Inter', 'IBM Plex Sans Arabic', sans-serif;
}
section[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] { display: none; }
.block-container { max-width: 1100px; padding: 4rem 1.2rem 3rem; direction: __DIR__; }
.brand { font-size: 21px; font-weight: 600; }
.brand small { display: block; font-size: 12px; font-weight: 400; opacity: .6; }

/* navigation: one scrollable line of text links */
.st-key-page div[role="radiogroup"] {
    flex-wrap: nowrap; overflow-x: auto; gap: 22px; scrollbar-width: none;
    border-bottom: 1px solid rgba(128,128,128,.25); padding-bottom: 8px;
}
.st-key-page label { flex: 0 0 auto; margin: 0; }
.st-key-page [data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display: none; }
.st-key-page label p { font-size: 14px; opacity: .65; white-space: nowrap; }
.st-key-page label:has(input:checked) p { opacity: 1; font-weight: 700; color: #0071e3; }

.hero { text-align: center; padding: 46px 8px 34px; }
.stApp .hero h1 { font-size: clamp(32px, 7vw, 54px); font-weight: 700; margin: 0; padding: 0; }
.stApp .hero p { font-size: 19px; opacity: .6; margin-top: 10px; font-weight: 300; }

.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; }
.card { background: rgba(128,128,140,.09); border-radius: 22px; padding: 30px 20px; text-align: center; }
.card h3 { font-size: 22px; font-weight: 600; margin: 0 0 12px; padding: 0; }
.dot { display: inline-block; width: 16px; height: 16px; border-radius: 50%;
       margin: 0 3px; border: 1px solid rgba(128,128,128,.5); }
.card .price { margin: 14px 0 2px; font-size: 15px; }
.card .stock { font-size: 13px; opacity: .6; margin: 0; }

.stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button {
    border-radius: 999px; padding-inline: 24px;
}
button[kind="primary"] { background: #0071e3; border-color: #0071e3; color: #fff; }
div[data-testid="stMetric"] { background: rgba(128,128,140,.09); border-radius: 18px; padding: 18px; }
[data-testid="stForm"] { border-radius: 20px; }
[data-testid="stDataFrame"], [data-testid="stDataEditor"] { direction: ltr; }
</style>
""".replace("__DIR__", direction), unsafe_allow_html=True)

brand, switch = st.columns([3, 2], vertical_alignment="center")
brand.markdown(f'<div class="brand">Apple Store<small>{L("Smart inventory management", "إدارة المخزون الذكي")}</small></div>',
               unsafe_allow_html=True)
switch.radio("Language", ["ar", "en"], key="lang", horizontal=True,
             format_func={"ar": "العربية", "en": "English"}.get,
             label_visibility="collapsed")

# ================= LOGIN =================

def saved_password():
    """Read the password from Streamlit Secrets, never from the code."""
    try:
        return str(st.secrets["password"])
    except (KeyError, FileNotFoundError):
        return ""


if not st.session_state.get("logged_in"):
    if not saved_password():
        st.error(L("No password is set. Add it in Streamlit Secrets.",
                   "لم يتم تعيين كلمة سر. أضفها في Streamlit Secrets."))
        st.stop()
    with st.form("login_form"):
        typed = st.text_input(L("Password", "كلمة السر"), type="password")
        if st.form_submit_button(L("Sign in", "دخول"), type="primary", width="stretch"):
            if hmac.compare_digest(typed.encode(), saved_password().encode()):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error(L("Wrong password.", "كلمة السر غير صحيحة."))
    st.stop()

page = st.radio("Menu", list(PAGES), key="page", horizontal=True,
                format_func=lambda k: L(*PAGES[k]), label_visibility="collapsed")


# ================= HELPERS =================

def header(title, subtitle):
    st.markdown(f'<div class="hero"><h1>{title}</h1><p>{subtitle}</p></div>',
                unsafe_allow_html=True)


def done(message):
    st.session_state["flash"] = message
    st.rerun()


def products():
    return read("SELECT * FROM products ORDER BY id")


def label(r):
    parts = [r.model, r.storage, r.color, tr(r.condition)]
    return " · ".join(str(x) for x in parts if x and x != "Default")


def labels(df):
    return {int(r.id): label(r) for r in df.itertuples()}


def table(df, empty=None):
    if df.empty:
        st.info(empty or L("Nothing to show yet.", "لا يوجد بيانات بعد."))
        return
    df = df.copy()
    for c in ["category", "condition", "payment", "customer", "status", "movement"]:
        if c in df:
            df[c] = df[c].map(tr)
    st.dataframe(df.rename(columns=col_name), width="stretch", hide_index=True)


def low_stock_mask(df):
    return (df.min_stock > 0) & (df.quantity <= df.min_stock)


SWATCH = {
    "burgundy": "#6e1f36", "glacier": "#bcd7e8", "silver": "#d9dadd", "black": "#1d1d1f",
    "star white": "#f4f2ee", "night sky": "#1f2a44", "sky blue": "#bcd4e6",
    "light gold": "#ead9b8", "cloud white": "#f5f5f2", "space black": "#2b2a2c",
    "white": "#f7f7f5", "mist blue": "#a9bed3", "sage": "#a9b89a", "lavender": "#cfc3e0",
    "soft pink": "#f3d3d8", "pink": "#eeb2c4", "teal": "#7fb8b5", "ultramarine": "#7585d8",
    "space gray": "#6e6e73", "starlight": "#f0e8da", "blue": "#5d86b8", "purple": "#a79ac4",
    "midnight": "#222b3a", "yellow": "#f2d96b", "blush": "#eec4c0", "citrus": "#d9e26a",
    "indigo": "#4b5599", "green": "#8fbf9f", "orange": "#e8894a",
    "dark bronze": "#5e4636", "natural": "#bdb4a6",
}

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


# ================= STORE =================

if page == "store":
    p = products()
    header(L("Our lineup.", "تشكيلتنا."),
           L("Every product, its colors and availability.", "كل المنتجات بألوانها وتوفرها."))
    a, b = st.columns([1, 2])
    category = a.selectbox(L("Category", "الفئة"), CATEGORIES, format_func=tr)
    search = b.text_input(L("Search", "بحث"), placeholder="iPhone 18 Pro")
    if search.strip():
        shown = p[p.model.str.contains(search.strip(), case=False, regex=False, na=False)]
    else:
        shown = p[p.category == category]

    cards = []
    for model, g in shown.groupby("model", sort=False):
        colors = [c for c in g.color.fillna("").unique() if c.lower() in SWATCH]
        dots = "".join(f'<span class="dot" title="{escape(c)}" style="background:{SWATCH[c.lower()]}"></span>'
                       for c in colors)
        priced = g[g.price > 0]
        if priced.empty:
            price = L("Price not set", "السعر غير محدد")
        else:
            low = priced.loc[priced.price.idxmin()]
            price = f'{L("From", "يبدأ من")} {low.price:,.0f} {escape(str(low.currency))}'
        units = int(g.quantity.sum())
        stock = f'{units} {L("in stock", "قطعة متوفرة")}' if units else L("Out of stock", "نفد من المخزون")
        cards.append(f'<div class="card"><h3 dir="ltr">{escape(str(model))}</h3><div>{dots}</div>'
                     f'<p class="price">{price}</p><p class="stock">{stock}</p></div>')
    if cards:
        st.markdown(f'<div class="grid">{"".join(cards)}</div>', unsafe_allow_html=True)
    else:
        st.info(L("No matching products.", "لا يوجد منتجات مطابقة."))


# ================= DASHBOARD =================

elif page == "dashboard":
    header(L("Dashboard", "لوحة التحكم"), L("Your store at a glance.", "نظرة سريعة على متجرك."))
    p = products()
    today = read("SELECT total,currency FROM sales WHERE sale_date=?", (str(date.today()),))
    a, b, c, d = st.columns(4)
    a.metric(L("Models", "الموديلات"), p.model.nunique())
    b.metric(L("Units in stock", "القطع المتوفرة"), int(p.quantity.sum()))
    c.metric(L("Low stock", "مخزون منخفض"), int(low_stock_mask(p).sum()))
    d.metric(L("Registered devices", "أجهزة مسجلة"),
             int(read("SELECT COUNT(*) n FROM devices WHERE status='In stock'").n[0]))
    for col, curr in zip(st.columns(2), CURRENCIES):
        col.metric(L("Today's sales", "مبيعات اليوم") + f" · {curr}",
                   f"{today[today.currency == curr].total.sum():,.2f}")
    st.subheader(L("Stock by category", "المخزون حسب الفئة"))
    st.bar_chart(p.assign(category=p.category.map(tr)).groupby("category").quantity.sum(),
                 color="#0071e3")
    st.subheader(L("Recent sales", "آخر المبيعات"))
    table(read("SELECT * FROM sales ORDER BY id DESC LIMIT 10"),
          L("No sales yet.", "لا يوجد مبيعات بعد."))


# ================= PRODUCTS =================

elif page == "products":
    header(L("Products", "المنتجات"), L("Prices and quantities.", "الأسعار والكميات."))

    with st.expander(L("＋ Add a product", "＋ إضافة منتج")):
        with st.form("product_form", clear_on_submit=True):
            category = st.selectbox(L("Category", "الفئة"), CATEGORIES, format_func=tr)
            model = st.text_input(L("Model", "الموديل"), placeholder="iPhone 18 Pro")
            a, b, c = st.columns(3)
            color = a.text_input(L("Color", "اللون"), placeholder="Burgundy")
            storage = b.text_input(L("Storage / Size", "السعة / الحجم"), placeholder="256GB")
            condition = c.selectbox(L("Condition", "الحالة"), CONDITIONS, format_func=tr)
            a, b, c = st.columns(3)
            cost = a.number_input(L("Cost", "التكلفة"), min_value=0.0)
            price = b.number_input(L("Selling price", "سعر البيع"), min_value=0.0)
            currency = c.selectbox(L("Currency", "العملة"), CURRENCIES)
            a, b = st.columns(2)
            quantity = a.number_input(L("Quantity", "الكمية"), min_value=0, step=1)
            minimum = b.number_input(L("Minimum stock", "الحد الأدنى"), min_value=0, value=1)
            if st.form_submit_button(L("Save", "حفظ"), type="primary", width="stretch"):
                if not model.strip():
                    st.error(L("Please enter a model.", "أدخل اسم الموديل."))
                else:
                    with db() as con:
                        con.execute(
                            """INSERT INTO products (category,model,variant,color,storage,
                               condition,cost,price,currency,quantity,min_stock,created_at)
                               VALUES (?,?,'',?,?,?,?,?,?,?,?,?)""",
                            (category, model.strip(), color.strip(), storage.strip(), condition,
                             cost, price, currency, quantity, minimum, str(date.today())))
                        if quantity:
                            con.execute(
                                """INSERT INTO movements (product,movement,quantity,movement_date)
                                   VALUES (?,'Opening stock',?,?)""",
                                (model.strip(), quantity, str(date.today())))
                    done(L("Product added.", "تمت إضافة المنتج."))

    data = products()
    a, b = st.columns([2, 1])
    search = a.text_input(L("Search", "بحث"), placeholder="18 pro burgundy")
    category = b.selectbox(L("Category", "الفئة"), ["All"] + CATEGORIES,
                           format_func=lambda x: L("All", "الكل") if x == "All" else tr(x))
    if category != "All":
        data = data[data.category == category]
    for word in search.lower().split():
        text = [" ".join(str(v) for v in row).lower() for row in
                data[["model", "color", "storage"]].itertuples(index=False)]
        data = data[[word in t for t in text]]

    st.caption(L(f"{len(data)} products. Edit price or quantity, then save.",
                 f"{len(data)} منتج. عدل السعر أو الكمية ثم احفظ."))
    if data.empty:
        st.info(L("No matching products.", "لا يوجد منتجات مطابقة."))
    else:
        editable = ["quantity", "price", "cost", "currency", "min_stock"]
        view = data.set_index("id")[["model", "storage", "color"] + editable]
        config = {c: st.column_config.Column(col_name(c)) for c in ["model", "storage", "color"]}
        for c in ["price", "cost"]:
            config[c] = st.column_config.NumberColumn(col_name(c), min_value=0.0, format="%.2f", required=True)
        for c in ["quantity", "min_stock"]:
            config[c] = st.column_config.NumberColumn(col_name(c), min_value=0, step=1, required=True)
        config["currency"] = st.column_config.SelectboxColumn(col_name("currency"), options=CURRENCIES, required=True)
        edited = st.data_editor(view, width="stretch", hide_index=True, column_config=config,
                                disabled=["model", "storage", "color"],
                                key=f"ed_{category}_{search}_{st.session_state.lang}")
        if st.button(L("Save changes", "حفظ التعديلات"), type="primary", width="stretch"):
            count = 0
            with db() as con:
                for pid in view.index:
                    old, new = view.loc[pid], edited.loc[pid]
                    if old[editable].equals(new[editable]):
                        continue
                    con.execute(
                        """UPDATE products SET price=?,cost=?,currency=?,quantity=?,
                           min_stock=? WHERE id=?""",
                        (float(new.price), float(new.cost), new.currency,
                         int(new.quantity), int(new.min_stock), int(pid)))
                    diff = int(new.quantity) - int(old.quantity)
                    if diff:
                        con.execute(
                            """INSERT INTO movements (product,movement,quantity,movement_date)
                               VALUES (?,'Adjustment',?,?)""",
                            (f"{old.model} {old.storage} {old.color}", diff, str(date.today())))
                    count += 1
            done(L(f"{count} product(s) updated.", f"تم تحديث {count} منتج."))


# ================= SALES =================

elif page == "sales":
    header(L("Point of sale", "نقطة البيع"), L("Create an invoice.", "إنشاء فاتورة."))
    p = products()
    p = p[p.quantity > 0]
    if p.empty:
        st.info(L("No stock available.", "لا يوجد مخزون متوفر."))
    else:
        names = labels(p)
        pid = st.selectbox(L("Product", "المنتج"), list(names), format_func=names.get)
        row = p[p.id == pid].iloc[0]
        stock, currency = int(row.quantity), row.currency
        st.caption(L(f"Available: {stock}", f"المتوفر: {stock}"))
        customers = read("SELECT name FROM customers ORDER BY name").name.tolist()
        customer = st.selectbox(L("Customer", "الزبون"), ["Walk-in"] + customers, format_func=tr)
        a, b, c = st.columns(3)
        qty = a.number_input(L("Quantity", "الكمية"), min_value=1, max_value=stock, key=f"q{pid}")
        price = b.number_input(L("Unit price", "سعر القطعة") + f" ({currency})",
                               min_value=0.0, value=float(row.price), key=f"p{pid}")
        discount = c.number_input(L("Discount", "الخصم"), min_value=0.0, key=f"d{pid}")
        devices = read("""SELECT id, COALESCE(serial, imei) code FROM devices
                          WHERE product_id=? AND status='In stock'""", (pid,))
        codes = dict(zip(devices.id.tolist(), devices.code))
        picked = st.multiselect(L("Devices sold (serial / IMEI)", "الأجهزة المباعة (Serial / IMEI)"),
                                list(codes), format_func=codes.get, key=f"s{pid}")
        payment = st.selectbox(L("Payment", "طريقة الدفع"), PAYMENTS, format_func=tr)
        total = qty * price - discount
        st.metric(L("Total", "المجموع"), f"{max(total, 0):,.2f} {currency}")
        if st.button(L("Create invoice", "إنشاء الفاتورة"), type="primary", width="stretch", key="sell"):
            if price <= 0:
                st.error(L("Set a unit price first.", "حدد سعر القطعة أولاً."))
            elif total < 0:
                st.error(L("Discount exceeds the subtotal.", "الخصم أكبر من المجموع."))
            elif len(picked) > qty:
                st.error(L("More devices selected than quantity.", "الأجهزة المختارة أكثر من الكمية."))
            else:
                invoice = "INV-" + datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]
                with db() as con:
                    updated = con.execute(
                        "UPDATE products SET quantity=quantity-? WHERE id=? AND quantity>=?",
                        (qty, pid, qty)).rowcount
                    if updated:
                        con.execute(
                            """INSERT INTO sales (invoice,customer,product,quantity,price,
                               discount,total,currency,payment,sale_date)
                               VALUES (?,?,?,?,?,?,?,?,?,?)""",
                            (invoice, customer, names[pid], qty, price, discount, total,
                             currency, payment, str(date.today())))
                        con.execute(
                            """INSERT INTO movements (product,movement,quantity,movement_date)
                               VALUES (?,'Sale',?,?)""", (names[pid], -qty, str(date.today())))
                        for device_id in picked:
                            con.execute("UPDATE devices SET status='Sold' WHERE id=?", (device_id,))
                if updated:
                    done(f"{invoice} · {total:,.2f} {currency}")
                else:
                    st.error(L("Insufficient stock.", "المخزون غير كاف."))
    st.subheader(L("Invoices", "الفواتير"))
    table(read("SELECT * FROM sales ORDER BY id DESC"))


# ================= PURCHASES =================

elif page == "purchases":
    header(L("Purchases", "المشتريات"), L("Add stock from suppliers.", "إضافة مخزون من الموردين."))
    p = products()
    suppliers = read("SELECT * FROM suppliers ORDER BY name")
    if suppliers.empty:
        st.info(L("Add a supplier first.", "أضف مورداً أولاً."))
    else:
        names = labels(p)
        sup = dict(zip(suppliers.id.tolist(), suppliers.name))
        pid = st.selectbox(L("Product", "المنتج"), list(names), format_func=names.get)
        currency = p[p.id == pid].iloc[0].currency
        with st.form("purchase_form", clear_on_submit=True):
            sid = st.selectbox(L("Supplier", "المورد"), list(sup), format_func=sup.get)
            a, b = st.columns(2)
            qty = a.number_input(L("Quantity", "الكمية"), min_value=1, step=1)
            cost = b.number_input(L("Unit cost", "تكلفة القطعة") + f" ({currency})", min_value=0.0)
            if st.form_submit_button(L("Record purchase", "تسجيل الشراء"), type="primary", width="stretch"):
                today = str(date.today())
                with db() as con:
                    con.execute(
                        """INSERT INTO purchases (supplier,product,quantity,cost,total,
                           currency,purchase_date) VALUES (?,?,?,?,?,?,?)""",
                        (sup[sid], names[pid], qty, cost, qty * cost, currency, today))
                    con.execute("UPDATE products SET quantity=quantity+?, cost=? WHERE id=?",
                                (qty, cost, pid))
                    con.execute(
                        """INSERT INTO movements (product,movement,quantity,movement_date)
                           VALUES (?,'Purchase',?,?)""", (names[pid], qty, today))
                done(L("Purchase recorded.", "تم تسجيل الشراء."))
    table(read("SELECT * FROM purchases ORDER BY id DESC"))


# ================= DEVICES =================

elif page == "devices":
    header(L("Devices", "الأجهزة"), L("Serial, IMEI and warranty.", "الرقم التسلسلي و IMEI والكفالة."))
    names = labels(products())
    with st.form("device_form", clear_on_submit=True):
        pid = st.selectbox(L("Product", "المنتج"), list(names), format_func=names.get)
        serial = st.text_input(L("Serial number", "الرقم التسلسلي"))
        imei = st.text_input("IMEI")
        warranty = st.date_input(L("Warranty expiry", "انتهاء الكفالة"),
                                 value=date.today() + timedelta(days=365))
        if st.form_submit_button(L("Register", "تسجيل الجهاز"), type="primary", width="stretch"):
            serial, imei = serial.strip().upper(), imei.strip()
            if not serial and not imei:
                st.error(L("Enter a serial number or IMEI.", "أدخل الرقم التسلسلي أو IMEI."))
            elif imei and not (imei.isdigit() and len(imei) == 15):
                st.error(L("IMEI must be 15 digits.", "يجب أن يكون IMEI من 15 رقماً."))
            else:
                try:
                    write("INSERT INTO devices (product_id,serial,imei,warranty) VALUES (?,?,?,?)",
                          (pid, serial or None, imei or None, str(warranty)))
                    done(L("Device registered.", "تم تسجيل الجهاز."))
                except sqlite3.IntegrityError:
                    st.error(L("Serial or IMEI already exists.", "الرقم مسجل مسبقاً."))
    table(read("""SELECT devices.id, category, model, storage, color, serial, imei,
                  warranty, status FROM devices JOIN products
                  ON products.id=devices.product_id ORDER BY devices.id DESC"""))


# ================= INVENTORY =================

elif page == "inventory":
    header(L("Inventory", "المخزون"), L("Stock status and movements.", "حالة المخزون وحركاته."))
    p = products()
    p["status"] = "In Stock"
    p.loc[low_stock_mask(p), "status"] = "Low Stock"
    p.loc[p.quantity == 0, "status"] = "Out of Stock"
    table(p[["category", "model", "storage", "color", "quantity", "min_stock", "status"]])
    st.subheader(L("Stock movements", "حركات المخزون"))
    table(read("SELECT * FROM movements ORDER BY id DESC"))


# ================= CUSTOMERS & SUPPLIERS =================

elif page == "customers":
    header(L("Customers", "الزبائن"), L("Your customer list.", "قائمة زبائنك."))
    with st.form("customer_form", clear_on_submit=True):
        name = st.text_input(L("Name", "الاسم"))
        phone = st.text_input(L("Phone", "الهاتف"))
        email = st.text_input(L("Email", "البريد الإلكتروني"))
        if st.form_submit_button(L("Add customer", "إضافة زبون"), type="primary", width="stretch"):
            if name.strip():
                write("INSERT INTO customers (name,phone,email) VALUES (?,?,?)",
                      (name.strip(), phone.strip(), email.strip()))
                done(L("Customer added.", "تمت إضافة الزبون."))
            else:
                st.error(L("Enter a name.", "أدخل الاسم."))
    table(read("SELECT * FROM customers ORDER BY id DESC"))

elif page == "suppliers":
    header(L("Suppliers", "الموردون"), L("Your suppliers.", "قائمة الموردين."))
    with st.form("supplier_form", clear_on_submit=True):
        name = st.text_input(L("Name", "الاسم"))
        phone = st.text_input(L("Phone", "الهاتف"))
        if st.form_submit_button(L("Add supplier", "إضافة مورد"), type="primary", width="stretch"):
            if name.strip():
                write("INSERT INTO suppliers (name,phone) VALUES (?,?)", (name.strip(), phone.strip()))
                done(L("Supplier added.", "تمت إضافة المورد."))
            else:
                st.error(L("Enter a name.", "أدخل الاسم."))
    table(read("SELECT * FROM suppliers ORDER BY id DESC"))


# ================= EXPENSES =================

elif page == "expenses":
    header(L("Expenses", "المصاريف"), L("Operating expenses.", "مصاريف التشغيل."))
    with st.form("expense_form", clear_on_submit=True):
        title = st.text_input(L("Description", "الوصف"))
        a, b = st.columns(2)
        amount = a.number_input(L("Amount", "المبلغ"), min_value=0.0)
        currency = b.selectbox(L("Currency", "العملة"), CURRENCIES)
        if st.form_submit_button(L("Add expense", "إضافة مصروف"), type="primary", width="stretch"):
            if title.strip() and amount > 0:
                write("INSERT INTO expenses (title,amount,currency,expense_date) VALUES (?,?,?,?)",
                      (title.strip(), amount, currency, str(date.today())))
                done(L("Expense recorded.", "تم تسجيل المصروف."))
            else:
                st.error(L("Enter a description and amount.", "أدخل الوصف والمبلغ."))
    table(read("SELECT * FROM expenses ORDER BY id DESC"))


# ================= REPORTS =================

elif page == "reports":
    header(L("Reports", "التقارير"), L("Business performance.", "أداء المتجر."))
    sales = read("SELECT * FROM sales")
    purchases = read("SELECT * FROM purchases")
    expenses = read("SELECT * FROM expenses")
    for curr in CURRENCIES:
        st.subheader(curr)
        a, b, c = st.columns(3)
        a.metric(L("Sales", "المبيعات"), f"{sales[sales.currency == curr].total.sum():,.2f}")
        b.metric(L("Purchases", "المشتريات"), f"{purchases[purchases.currency == curr].total.sum():,.2f}")
        c.metric(L("Expenses", "المصاريف"), f"{expenses[expenses.currency == curr].amount.sum():,.2f}")
    if not sales.empty:
        st.subheader(L("Daily sales", "المبيعات اليومية"))
        st.bar_chart(sales.pivot_table(index="sale_date", columns="currency",
                                       values="total", aggfunc="sum"))


# ================= SETTINGS =================

elif page == "settings":
    header(L("Settings", "الإعدادات"), L("Data and backup.", "البيانات والنسخ الاحتياطي."))
    if st.button(L("Sign out", "تسجيل الخروج"), width="stretch"):
        st.session_state.logged_in = False
        st.rerun()
    if st.button(L("Restore missing catalog products", "استرجاع المنتجات الناقصة"), width="stretch"):
        with db() as con:
            added = load_catalog(con)
        done(L(f"{added} product(s) added.", f"تمت إضافة {added} منتج."))

    st.markdown("---")
    sure = st.checkbox(L("I want to set every quantity to zero (to enter real stock)",
                         "أريد تصفير كل الكميات (لإدخال المخزون الحقيقي)"))
    if st.button(L("Reset quantities", "تصفير الكميات"), disabled=not sure, width="stretch"):
        write("UPDATE products SET quantity=0")
        done(L("All quantities are now zero.", "تم تصفير كل الكميات."))

    st.markdown("---")
    with open(DB, "rb") as file:
        st.download_button(L("Download backup", "تنزيل نسخة احتياطية"), data=file.read(),
                           file_name=f"apple_store_backup_{date.today()}.db",
                           mime="application/octet-stream", width="stretch")
