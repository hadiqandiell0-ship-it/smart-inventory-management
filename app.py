
import streamlit as st
import sqlite3
import json
import hashlib
from pathlib import Path

# ==================================================
# 1. APP CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="نظام إدارة المخزون",
    page_icon="📦",
    layout="wide"
)

DB_FILE = Path(__file__).parent / "inventory.db"

# ==================================================
# 2. DATABASE
# ==================================================

def connect_db():
    return sqlite3.connect(DB_FILE)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def initialize_database():

    with connect_db() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_data (
                id INTEGER PRIMARY KEY,
                data TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS app_settings (
                id INTEGER PRIMARY KEY,
                password_hash TEXT NOT NULL,
                stock_limit INTEGER NOT NULL
            )
        """)

        existing = conn.execute(
            "SELECT id FROM app_settings WHERE id = 1"
        ).fetchone()

        if not existing:
            conn.execute(
                """
                INSERT INTO app_settings
                (id, password_hash, stock_limit)
                VALUES (1, ?, ?)
                """,
                (hash_password("1234"), 3)
            )

        existing_data = conn.execute(
            "SELECT id FROM app_data WHERE id = 1"
        ).fetchone()

        if not existing_data:
            initial_data = {
                "products": [],
                "sales": [],
                "purchases": [],
                "devices": []
            }

            conn.execute(
                "INSERT INTO app_data (id, data) VALUES (1, ?)",
                (json.dumps(initial_data),)
            )

def load_data():

    with connect_db() as conn:
        result = conn.execute(
            "SELECT data FROM app_data WHERE id = 1"
        ).fetchone()

    return json.loads(result[0])

def save_data(data):

    with connect_db() as conn:
        conn.execute(
            "UPDATE app_data SET data = ? WHERE id = 1",
            (json.dumps(data, ensure_ascii=False),)
        )

def load_settings():

    with connect_db() as conn:
        result = conn.execute(
            """
            SELECT password_hash, stock_limit
            FROM app_settings
            WHERE id = 1
            """
        ).fetchone()

    return {
        "password_hash": result[0],
        "stock_limit": result[1]
    }

def save_stock_limit(limit):

    with connect_db() as conn:
        conn.execute(
            "UPDATE app_settings SET stock_limit = ? WHERE id = 1",
            (limit,)
        )

def change_password(new_password):

    with connect_db() as conn:
        conn.execute(
            "UPDATE app_settings SET password_hash = ? WHERE id = 1",
            (hash_password(new_password),)
        )

initialize_database()

data = load_data()
settings = load_settings()

products = data["products"]
sales = data["sales"]
purchases = data["purchases"]
devices = data["devices"]

limit = settings["stock_limit"]

# ==================================================
# 3. INITIAL PRODUCT CATALOG
# ==================================================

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

    ["Mac", "Mac mini (M6)", ["Silver"],
     [["Base", 899]]],

    ["Mac", "Mac Studio (M5 Max)", ["Silver"],
     [["Base", 2499]]],

    ["Watch", "Apple Watch Series 12",
     ["Black", "Space Gray", "Light Gold", "Dark Bronze"],
     [["42mm", 399], ["46mm", 449]]],

    ["Watch", "Apple Watch Ultra 4", ["Natural", "Black"],
     [["Standard", 799]]],

    ["AirPods", "AirPods 5", ["White"],
     [["Standard", 129]]],

    ["AirPods", "AirPods Pro 3", ["White"],
     [["Standard", 249]]],

    ["AirPods", "AirPods Max 2", ["Midnight", "Starlight", "Blue"],
     [["Standard", 549]]],

    ["Accessories", "Apple TV 4K", ["Black"],
     [["Standard", 299]]],

    ["Accessories", "HomePod mini 2", ["White"],
     [["Standard", 149]]],
]

# Add initial products only when the database is empty.
if not products:

    for item in catalog:
        for color in item[2]:
            for option in item[3]:

                quantity = 3 + len(products) % 10

                products.append([
                    item[0],
                    item[1],
                    color,
                    option[0],
                    option[1],
                    quantity
                ])

    save_data(data)

# ==================================================
# 4. LANGUAGE
# ==================================================

if "language" not in st.session_state:
    st.session_state.language = "العربية"

language = st.radio(
    "Language",
    ["العربية", "English"],
    horizontal=True,
    label_visibility="collapsed",
    key="language"
)

ar = language == "العربية"

def T(arabic, english):
    return arabic if ar else english

# ==================================================
# 5. DESIGN
# ==================================================

direction = "rtl" if ar else "ltr"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&family=Inter:wght@300;400;600;700&display=swap');

html, body, .stApp {{
    font-family: 'Inter', 'IBM Plex Sans Arabic', sans-serif;
}}

.block-container {{
    max-width: 1150px;
    direction: {direction};
    padding-top: 2rem;
}}

.hero {{
    text-align: center;
    padding: 20px 8px;
}}

.hero h1 {{
    font-size: 34px;
    font-weight: 700;
    color: #193657;
}}

.stButton button {{
    border-radius: 10px;
    font-weight: 600;
}}

button[kind="primary"] {{
    background: #193657;
    border-color: #193657;
}}

div[data-testid="stMetric"] {{
    background: rgba(128,128,140,.08);
    padding: 18px;
    border-radius: 15px;
}}

div[role="radiogroup"] {{
    flex-wrap: wrap;
    gap: 8px;
}}

[data-testid="stRadioOption"] {{
    padding: 7px 14px;
    border-radius: 10px;
    border: 1px solid rgba(128,128,128,.35);
}}

[data-testid="stRadioOption"]:has(input:checked) {{
    background: #193657;
    border-color: #193657;
}}

[data-testid="stRadioOption"]:has(input:checked) p {{
    color: white;
}}
</style>
""", unsafe_allow_html=True)

st.markdown(
    f'<div class="hero"><h1>{T("نظام إدارة المخزون", "Inventory Management System")}</h1></div>',
    unsafe_allow_html=True
)

# ==================================================
# 6. LOGIN
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.markdown(
        f"### {T('تسجيل الدخول', 'Login')}"
    )

    username = st.text_input(
        T("اسم المستخدم", "Username"),
        value="Admin"
    )

    password = st.text_input(
        T("كلمة المرور", "Password"),
        type="password"
    )

    if st.button(
        T("دخول", "Sign In"),
        type="primary",
        use_container_width=True
    ):

        current_settings = load_settings()

        if hash_password(password) == current_settings["password_hash"]:

            st.session_state.logged_in = True
            st.rerun()

        else:
            st.error(
                T("كلمة المرور غير صحيحة", "Incorrect password")
            )

    st.stop()

# ==================================================
# 7. MENU
# ==================================================

keys = [
    "home",
    "products",
    "sales",
    "purchases",
    "devices",
    "inventory",
    "settings"
]

english = [
    "Home",
    "Products",
    "Sales",
    "Purchases",
    "Devices",
    "Inventory",
    "Settings"
]

arabic = [
    "الصفحة الرئيسية",
    "المنتجات",
    "المبيعات",
    "المشتريات",
    "الأجهزة",
    "المخزون",
    "الإعدادات"
]

titles = arabic if ar else english

selected_title = st.radio(
    T("القائمة الرئيسية", "Main Menu"),
    titles,
    horizontal=True,
    label_visibility="collapsed"
)

page = keys[titles.index(selected_title)]

st.markdown(
    f'<div class="hero"><h1>{selected_title}</h1></div>',
    unsafe_allow_html=True
)

# Refresh data from database
data = load_data()
products = data["products"]
sales = data["sales"]
purchases = data["purchases"]
devices = data["devices"]

names = [
    f"{p[1]} | {p[3]} | {p[2]}"
    for p in products
]

# ==================================================
# 8. STOCK ALERT
# ==================================================

settings = load_settings()
limit = settings["stock_limit"]

low_products = [
    p for p in products if p[5] <= limit
]

if low_products:

    st.warning(
        f"⚠️ {len(low_products)} "
        + T(
            "منتج بحاجة إلى تجديد المخزون",
            "products need restocking"
        )
    )

# ==================================================
# 9. HOME
# ==================================================

if page == "home":

    total_units = sum(p[5] for p in products)
    low_count = sum(1 for p in products if p[5] <= limit)
    total_sales = sum(s[3] for s in sales)

    a, b, c = st.columns(3)

    a.metric(
        T("إجمالي القطع", "Total Units"),
        total_units
    )

    b.metric(
        T("مخزون منخفض", "Low Stock"),
        low_count
    )

    c.metric(
        T("إجمالي المبيعات", "Total Sales"),
        f"${total_sales:,.2f}"
    )

    st.divider()

    st.subheader(
        T("ملخص المخزون", "Inventory Summary")
    )

    category_units = {}

    for p in products:
        category_units[p[0]] = (
            category_units.get(p[0], 0) + p[5]
        )

    for category, quantity in category_units.items():

        st.write(f"**{category}**")
        st.progress(
            min(quantity / max(total_units, 1), 1.0)
        )
        st.caption(
            f"{quantity} " + T("قطعة", "units")
        )

    st.divider()

    st.subheader(
        T("آخر المبيعات", "Recent Sales")
    )

    if sales:

        st.dataframe(
            [
                {
                    T("الفاتورة", "Invoice"): s[0],
                    T("المنتج", "Product"): s[1],
                    T("الكمية", "Quantity"): s[2],
                    T("المجموع", "Total"): f"${s[3]:,.2f}",
                    T("الزبون", "Customer"): s[4]
                }
                for s in sales[-5:][::-1]
            ],
            use_container_width=True
        )

    else:
        st.info(
            T("لا توجد مبيعات حتى الآن", "No sales yet")
        )

# ==================================================
# 10. PRODUCTS
# ==================================================

elif page == "products":

    st.subheader(
        T("تعديل منتج", "Edit Product")
    )

    if names:

        selected = st.selectbox(
            T("المنتج", "Product"),
            names
        )

        i = names.index(selected)

        price = st.number_input(
            T("السعر", "Price"),
            min_value=0.0,
            value=float(products[i][4]),
            key="edit_price"
        )

        quantity = st.number_input(
            T("الكمية", "Quantity"),
            min_value=0,
            value=int(products[i][5]),
            key="edit_quantity"
        )

        if st.button(
            T("حفظ التعديل", "Save Changes"),
            type="primary"
        ):

            products[i][4] = price
            products[i][5] = quantity

            save_data(data)

            st.success(
                T("تم حفظ التعديلات", "Changes saved")
            )
            st.rerun()

    st.divider()

    st.subheader(
        T("إضافة منتج جديد", "Add New Product")
    )

    categories = [
        "iPhone", "iPad", "Mac",
        "Watch", "AirPods", "Accessories"
    ]

    category = st.selectbox(
        T("الفئة", "Category"),
        categories
    )

    model = st.text_input(
        T("الموديل", "Model")
    )

    color = st.text_input(
        T("اللون", "Color")
    )

    storage = st.text_input(
        T("السعة أو المقاس", "Storage / Size")
    )

    new_price = st.number_input(
        T("السعر", "Price"),
        min_value=0.0,
        value=0.0
    )

    new_quantity = st.number_input(
        T("الكمية الأولية", "Initial Quantity"),
        min_value=0,
        value=0
    )

    if st.button(
        T("إضافة المنتج", "Add Product"),
        type="primary"
    ):

        new_name = f"{model.strip()} | {storage.strip()} | {color.strip()}"

        if not model.strip() or not color.strip() or not storage.strip() or new_price <= 0:

            st.error(
                T("أكمل جميع البيانات", "Complete all fields")
            )

        elif new_name in names:

            st.error(
                T("المنتج موجود مسبقاً", "Product already exists")
            )

        else:

            products.append([
                category,
                model.strip(),
                color.strip(),
                storage.strip(),
                new_price,
                new_quantity
            ])

            save_data(data)

            st.success(
                T("تمت إضافة المنتج", "Product added")
            )
            st.rerun()

# ==================================================
# 11. SALES
# ==================================================

elif page == "sales":

    st.subheader(
        T("تسجيل عملية بيع", "Record a Sale")
    )

    if names:

        selected = st.selectbox(
            T("المنتج", "Product"),
            names
        )

        i = names.index(selected)

        st.info(
            f'{T("المتوفر", "Available")}: {products[i][5]} '
            f'| {T("السعر", "Price")}: ${products[i][4]:,.2f}'
        )

        customer = st.text_input(
            T("اسم الزبون", "Customer Name")
        )

        amount = st.number_input(
            T("الكمية", "Quantity"),
            min_value=1,
            value=1
        )

        discount = st.number_input(
            T("الخصم", "Discount"),
            min_value=0.0,
            value=0.0
        )

        total = products[i][4] * amount - discount

        st.metric(
            T("المجموع النهائي", "Final Total"),
            f"${total:,.2f}"
        )

        if st.button(
            T("إنشاء فاتورة", "Create Invoice"),
            type="primary"
        ):

            if amount > products[i][5]:

                st.error(
                    T("المخزون لا يكفي", "Not enough stock")
                )

            elif discount > products[i][4] * amount:

                st.error(
                    T("الخصم أكبر من قيمة البيع", "Discount is too high")
                )

            else:

                products[i][5] -= amount

                sales.append([
                    f"INV-{len(sales) + 1}",
                    selected,
                    amount,
                    total,
                    customer.strip() or T("زبون مباشر", "Walk-in")
                ])

                save_data(data)

                st.success(
                    T("تم تسجيل عملية البيع", "Sale recorded")
                )
                st.rerun()

    st.divider()

    st.subheader(
        T("سجل المبيعات", "Sales History")
    )

    if sales:

        st.dataframe(
            [
                {
                    T("الفاتورة", "Invoice"): s[0],
                    T("المنتج", "Product"): s[1],
                    T("الكمية", "Quantity"): s[2],
                    T("المجموع", "Total"): f"${s[3]:,.2f}",
                    T("الزبون", "Customer"): s[4]
                }
                for s in sales
            ],
            use_container_width=True
        )

# ==================================================
# 12. PURCHASES
# ==================================================

elif page == "purchases":

    st.subheader(
        T("تسجيل مشتريات", "Record Purchases")
    )

    if names:

        selected = st.selectbox(
            T("المنتج", "Product"),
            names
        )

        supplier = st.text_input(
            T("اسم المورد", "Supplier Name")
        )

        amount = st.number_input(
            T("الكمية", "Quantity"),
            min_value=1,
            value=1
        )

        cost = st.number_input(
            T("تكلفة القطعة", "Unit Cost"),
            min_value=0.0,
            value=0.0
        )

        total_cost = amount * cost

        st.metric(
            T("إجمالي التكلفة", "Total Cost"),
            f"${total_cost:,.2f}"
        )

        if st.button(
            T("تسجيل الشراء", "Record Purchase"),
            type="primary"
        ):

            if not supplier.strip():

                st.error(
                    T("أدخل اسم المورد", "Enter supplier name")
                )

            elif cost <= 0:

                st.error(
                    T("أدخل تكلفة صحيحة", "Enter a valid cost")
                )

            else:

                products[names.index(selected)][5] += amount

                purchases.append([
                    supplier.strip(),
                    selected,
                    amount,
                    total_cost
                ])

                save_data(data)

                st.success(
                    T("تم تسجيل المشتريات", "Purchase recorded")
                )
                st.rerun()

    st.divider()

    st.subheader(
        T("سجل المشتريات", "Purchase History")
    )

    if purchases:

        st.dataframe(
            [
                {
                    T("المورد", "Supplier"): p[0],
                    T("المنتج", "Product"): p[1],
                    T("الكمية", "Quantity"): p[2],
                    T("التكلفة", "Cost"): f"${p[3]:,.2f}"
                }
                for p in purchases
            ],
            use_container_width=True
        )

# ==================================================
# 13. DEVICES
# ==================================================

elif page == "devices":

    st.subheader(
        T("تسجيل جهاز", "Register Device")
    )

    if names:

        selected = st.selectbox(
            T("المنتج", "Product"),
            names
        )

        serial = st.text_input(
            T("الرقم التسلسلي", "Serial Number")
        ).strip().upper()

        imei = st.text_input(
            "IMEI"
        ).strip()

        warranty = st.text_input(
            T("انتهاء الكفالة", "Warranty Expiry")
        )

        if st.button(
            T("تسجيل الجهاز", "Register Device"),
            type="primary"
        ):

            repeated = any(
                (serial and serial == d[1]) or
                (imei and imei == d[2])
                for d in devices
            )

            if not serial and not imei:

                st.error(
                    T("أدخل الرقم التسلسلي أو IMEI", "Enter Serial or IMEI")
                )

            elif imei and (len(imei) != 15 or not imei.isdigit()):

                st.error(
                    T("IMEI يجب أن يكون 15 رقماً", "IMEI must be 15 digits")
                )

            elif repeated:

                st.error(
                    T("الجهاز مسجل مسبقاً", "Device already registered")
                )

            else:

                devices.append([
                    selected,
                    serial,
                    imei,
                    warranty
                ])

                save_data(data)

                st.success(
                    T("تم تسجيل الجهاز", "Device registered")
                )
                st.rerun()

    st.divider()

    st.subheader(
        T("الأجهزة المسجلة", "Registered Devices")
    )

    if devices:

        st.dataframe(
            [
                {
                    T("المنتج", "Product"): d[0],
                    T("الرقم التسلسلي", "Serial"): d[1],
                    "IMEI": d[2],
                    T("الكفالة", "Warranty"): d[3]
                }
                for d in devices
            ],
            use_container_width=True
        )

# ==================================================
# 14. INVENTORY
# ==================================================

elif page == "inventory":

    st.subheader(
        T("حالة المخزون", "Inventory Status")
    )

    only_low = st.checkbox(
        T("عرض المنتجات منخفضة المخزون فقط", "Show low stock only")
    )

    categories = [
        "iPhone", "iPad", "Mac",
        "Watch", "AirPods", "Accessories"
    ]

    category_filter = st.selectbox(
        T("الفئة", "Category"),
        [T("الكل", "All")] + categories
    )

    inventory_rows = []

    for p in products:

        quantity = p[5]

        if quantity == 0:
            status = T("نفد", "Out of Stock")

        elif quantity <= limit:
            status = T("منخفض", "Low Stock")

        else:
            status = T("متوفر", "Available")

        if only_low and quantity > limit:
            continue

        if category_filter != T("الكل", "All") and p[0] != category_filter:
            continue

        inventory_rows.append({
            T("الفئة", "Category"): p[0],
            T("الموديل", "Model"): p[1],
            T("اللون", "Color"): p[2],
            T("السعة", "Storage"): p[3],
            T("السعر", "Price"): f"${p[4]:,.2f}",
            T("الكمية", "Quantity"): quantity,
            T("الحالة", "Status"): status
        })

    st.dataframe(
        inventory_rows,
        use_container_width=True,
        hide_index=True
    )

# ==================================================
# 15. SETTINGS
# ==================================================

elif page == "settings":

    st.subheader(
        T("إعدادات النظام", "System Settings")
    )

    st.markdown(
        f"#### {T('تنبيه المخزون', 'Stock Alert')}"
    )

    new_limit = st.number_input(
        T(
            "أرسل تنبيهاً عندما تصل الكمية إلى أو أقل من",
            "Alert me when quantity reaches or falls below"
        ),
        min_value=0,
        value=int(limit)
    )

    if st.button(
        T("حفظ إعدادات المخزون", "Save Stock Settings")
    ):

        save_stock_limit(new_limit)

        st.success(
            T("تم حفظ الإعدادات", "Settings saved")
        )
        st.rerun()

    st.divider()

    st.markdown(
        f"#### {T('تغيير كلمة المرور', 'Change Password')}"
    )

    old_password = st.text_input(
        T("كلمة المرور الحالية", "Current Password"),
        type="password",
        key="old_password"
    )

    new_password = st.text_input(
        T("كلمة المرور الجديدة", "New Password"),
        type="password",
        key="new_password"
    )

    confirm_password = st.text_input(
        T("تأكيد كلمة المرور", "Confirm Password"),
        type="password",
        key="confirm_password"
    )

    if st.button(
        T("تغيير كلمة المرور", "Update Password"),
        type="primary"
    ):

        current_settings = load_settings()

        if hash_password(old_password) != current_settings["password_hash"]:

            st.error(
                T("كلمة المرور الحالية غير صحيحة", "Current password is incorrect")
            )

        elif len(new_password) < 6:

            st.error(
                T("كلمة المرور يجب أن تكون 6 أحرف على الأقل", "Password must be at least 6 characters")
            )

        elif new_password != confirm_password:

            st.error(
                T("كلمتا المرور غير متطابقتين", "Passwords do not match")
            )

        else:

            change_password(new_password)

            st.success(
                T("تم تغيير كلمة المرور بنجاح", "Password changed successfully")
            )

    st.divider()

    st.markdown(
        f"#### {T('إدارة النظام', 'System Management')}"
    )

    if st.button(
        T("تسجيل الخروج", "Sign Out")
    ):

        st.session_state.logged_in = False
        st.rerun()

    st.caption(
        T(
            "يتم حفظ البيانات تلقائياً في قاعدة بيانات النظام.",
            "Changes are automatically saved to the system database."
        )
    )

# ==================================================
# 16. FOOTER
# ==================================================

st.divider()

st.caption(
    T(
        "نظام إدارة المخزون | الإصدار 2.0",
        "Inventory Management System | Version 2.0"
    )
)
