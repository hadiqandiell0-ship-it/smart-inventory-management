
import streamlit as st
import sqlite3
import json

st.set_page_config(
    page_title="نظام إدارة المخزون",
    page_icon="📦",
    layout="wide"
)

# ================= 1) INVENTORY =================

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
    ["iPhone", "iPhone 17e", ["Black", "White", "Soft Pink"], [["256GB", 699]]],
    ["iPad", "iPad Pro 11-inch (M5)", ["Space Black", "Silver"], [["256GB", 1199]]],
    ["iPad", "iPad Air 11-inch (M4)", ["Space Gray", "Starlight", "Blue", "Purple"],
     [["128GB", 749]]],
    ["iPad", "iPad mini (A20 Pro)", ["Midnight", "Starlight"], [["128GB", 699]]],
    ["iPad", "iPad (A16)", ["Blue", "Pink", "Yellow", "Silver"], [["128GB", 449]]],
    ["Mac", "MacBook Neo", ["Silver", "Blush", "Citrus", "Indigo"],
     [["256GB", 699], ["512GB", 799]]],
    ["Mac", "MacBook Air 13-inch (M5)", ["Sky Blue", "Silver", "Starlight", "Midnight"],
     [["512GB", 1299]]],
    ["Mac", "MacBook Pro 14-inch (M6)", ["Space Black", "Silver"], [["1TB", 1999]]],
    ["Mac", "iMac 24-inch (M6)", ["Blue", "Green", "Pink", "Silver"], [["256GB", 1499]]],
    ["Mac", "Mac mini (M6)", ["Silver"], [["Base", 899]]],
    ["Mac", "Mac Studio (M5 Max)", ["Silver"], [["Base", 2499]]],
    ["Watch", "Apple Watch Series 12", ["Black", "Space Gray", "Light Gold", "Dark Bronze"],
     [["42mm", 399], ["46mm", 449]]],
    ["Watch", "Apple Watch Ultra 4", ["Natural", "Black"], [["Standard", 799]]],
    ["AirPods", "AirPods 5", ["White"], [["Standard", 129]]],
    ["AirPods", "AirPods Pro 3", ["White"], [["Standard", 249]]],
    ["AirPods", "AirPods Max 2", ["Midnight", "Starlight", "Blue"], [["Standard", 549]]],
    ["Accessories", "Apple TV 4K", ["Black"], [["Standard", 299]]],
    ["Accessories", "HomePod mini 2", ["White"], [["Standard", 149]]],
]

# ================= 2) DATABASE & DATA =================

DB_NAME = "inventory.db"

def db_connect():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def create_database():
    conn = db_connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS app_data (
            id INTEGER PRIMARY KEY,
            data TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def create_initial_data():
    products = []

    for item in catalog:
        for color in item[2]:
            for option in item[3]:
                quantity = 3 + len(products) % 10
                products.append([
                    item[0], item[1], color,
                    option[0], option[1], quantity, 3
                ])

    return {
        "products": products,
        "sales": [],
        "purchases": [],
        "devices": [],
        "customers": [],
        "suppliers": [],
        "expenses": [],
        "limit": 3,
        "password": "1234"
    }

def load_data():
    conn = db_connect()
    result = conn.execute(
        "SELECT data FROM app_data WHERE id = 1"
    ).fetchone()
    conn.close()

    if result:
        data = json.loads(result[0])

        # Support products saved in the previous six-field format
        for product in data.get("products", []):
            if len(product) == 6:
                product.append(data.get("limit", 3))

        defaults = create_initial_data()
        for key, value in defaults.items():
            if key not in data:
                data[key] = value

        return data

    data = create_initial_data()
    save_data(data)
    return data

def save_data(data=None):
    if data is None:
        data = {
            "products": st.session_state.products,
            "sales": st.session_state.sales,
            "purchases": st.session_state.purchases,
            "devices": st.session_state.devices,
            "customers": st.session_state.customers,
            "suppliers": st.session_state.suppliers,
            "expenses": st.session_state.expenses,
            "limit": st.session_state.limit,
            "password": st.session_state.password
        }

    conn = db_connect()
    conn.execute("""
        INSERT INTO app_data (id, data)
        VALUES (1, ?)
        ON CONFLICT(id) DO UPDATE SET data = excluded.data
    """, (json.dumps(data),))
    conn.commit()
    conn.close()

create_database()

if "data_loaded" not in st.session_state:
    saved = load_data()

    for key, value in saved.items():
        st.session_state[key] = value

    st.session_state.logged_in = False
    st.session_state.message = ""
    st.session_state.data_loaded = True

products = st.session_state.products
sales = st.session_state.sales
purchases = st.session_state.purchases
devices = st.session_state.devices
customers = st.session_state.customers
suppliers = st.session_state.suppliers
expenses = st.session_state.expenses

# ================= 3) LANGUAGE AND DESIGN =================

language = st.radio(
    "Language",
    ["AR", "EN"],
    horizontal=True,
    label_visibility="collapsed"
)

ar = language == "AR"
direction = "rtl" if ar else "ltr"

style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&family=Inter:wght@300;400;600;700&display=swap');

html, body, .stApp p, .stApp label, .stApp input,
.stApp button, .stApp h1, .stApp h3, .stApp td, .stApp th {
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
    border-bottom: 1px solid rgba(128,128,128,.2);
}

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
    "### 📦 " + (
        "نظام إدارة المخزون" if ar
        else "Inventory Management System"
    )
)

# ================= 4) LOGIN =================

PASSWORD = st.session_state.password

if not st.session_state.logged_in:
    typed = st.text_input(
        "كلمة السر" if ar else "Password",
        type="password"
    )

    if st.button(
        "دخول" if ar else "Sign in",
        type="primary"
    ):
        if typed == PASSWORD:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error(
                "كلمة السر غير صحيحة" if ar
                else "Wrong password"
            )

    st.stop()

# ================= 5) MENU =================

keys = [
    "store", "dashboard", "products", "sales", "purchases",
    "devices", "inventory", "customers", "suppliers",
    "expenses", "reports", "settings"
]

english = [
    "Home", "Dashboard", "Products", "Sales", "Purchases",
    "Devices", "Inventory", "Customers", "Suppliers",
    "Expenses", "Reports", "Settings"
]

arabic = [
    "الرئيسية", "لوحة التحكم", "المنتجات", "المبيعات",
    "المشتريات", "الأجهزة", "المخزون", "الزبائن",
    "الموردون", "المصاريف", "التقارير", "الإعدادات"
]

titles = arabic if ar else english

selected_title = st.radio(
    "القائمة" if ar else "Menu",
    titles,
    horizontal=True,
    label_visibility="collapsed"
)

choice = titles.index(selected_title)
page = keys[choice]

st.markdown(
    f'<div class="hero"><h1>{titles[choice]}</h1></div>',
    unsafe_allow_html=True
)

if st.session_state.message:
    st.success(st.session_state.message)
    st.session_state.message = ""

# Product names
def get_product_name(p):
    return f"{p[1]} | {p[3]} | {p[2]}"

names = [get_product_name(p) for p in products]

# ================= 6) RESTOCK ALERT =================

limit = st.session_state.limit

restock = []

for i, p in enumerate(products):
    reorder_level = p[6] if len(p) > 6 else limit

    if p[5] <= reorder_level:
        restock.append(
            f"{names[i]} ({p[5]})"
        )

if restock:
    alert_text = (
        f"⚠️ **{len(restock)} منتج بحاجة إلى تجديد المخزون**"
        if ar else
        f"⚠️ **{len(restock)} products need restocking**"
    )

    for item in restock[:3]:
        alert_text += f"\n\n- {item}"

    if len(restock) > 3:
        alert_text += (
            "\n\nالباقي في صفحة المخزون"
            if ar else
            "\n\nSee the rest in Inventory"
        )

    st.warning(alert_text)

head = []
rows = []

# ================= 7) PAGES =================

# ---------- HOME / CATALOG ----------
if page == "store":

    search = st.text_input(
        "بحث" if ar else "Search"
    )

    models = []

    for p in products:
        if search.lower() in p[1].lower() and p[1] not in models:
            models.append(p[1])

    cards = ""

    for model in models:
        colors = []
        units = 0
        lowest = 0

        for p in products:
            if p[1] == model:
                units += p[5]

                if p[2] not in colors:
                    colors.append(p[2])

                if lowest == 0 or p[4] < lowest:
                    lowest = p[4]

        cards += (
            f'<div class="card"><h3>{model.replace("<", "")}</h3>'
            f'<p>{", ".join(colors).replace("<", "")}</p>'
            f'<p><b>{"يبدأ من" if ar else "From"} ${lowest}</b></p>'
            f'<p>{"المتوفر" if ar else "In stock"}: {units}</p></div>'
        )

    st.markdown(
        f'<div class="grid">{cards}</div>',
        unsafe_allow_html=True
    )

# ---------- DASHBOARD ----------
elif page == "dashboard":

    units = sum(p[5] for p in products)

    low = sum(
        1 for p in products
        if p[5] <= p[6]
    )

    total_sales = sum(s[3] for s in sales)

    inventory_value = sum(
        p[4] * p[5] for p in products
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "القطع المتوفرة" if ar else "Units in stock",
        units
    )

    b.metric(
        "مخزون منخفض" if ar else "Low stock",
        low
    )

    c.metric(
        "المبيعات" if ar else "Sales",
        f"${total_sales:,.2f}"
    )

    d.metric(
        "قيمة المخزون" if ar else "Inventory Value",
        f"${inventory_value:,.2f}"
    )

    st.write("---")

    st.subheader(
        "الأصناف التي تحتاج إعادة طلب"
        if ar else
        "Products Requiring Restock"
    )

    low_products = [
        p for p in products if p[5] <= p[6]
    ]

    if low_products:
        for p in low_products:
            st.warning(
                f"{p[1]} | {p[3]} | {p[2]} — "
                f"{'الكمية' if ar else 'Quantity'}: {p[5]} "
                f"| {'حد الطلب' if ar else 'Reorder level'}: {p[6]}"
            )
    else:
        st.success(
            "جميع الأصناف متوفرة"
            if ar else
            "All products are sufficiently stocked"
        )

# ---------- PRODUCTS ----------
elif page == "products":

    selected = st.selectbox(
        "المنتج" if ar else "Product",
        names
    )

    i = names.index(selected)
    product = products[i]

    categories = [
        "iPhone", "iPad", "Mac", "Watch",
        "AirPods", "Accessories", "Other"
    ]

    st.subheader(
        "تعديل بيانات المنتج" if ar
        else "Edit Product Details"
    )

    category_index = (
        categories.index(product[0])
        if product[0] in categories else 0
    )

    col1, col2 = st.columns(2)

    with col1:
        edit_category = st.selectbox(
            "الفئة" if ar else "Category",
            categories,
            index=category_index,
            key=f"category_{i}"
        )

        edit_model = st.text_input(
            "الموديل" if ar else "Model",
            value=product[1],
            key=f"model_{i}"
        )

        edit_color = st.text_input(
            "اللون" if ar else "Color",
            value=product[2],
            key=f"color_{i}"
        )

        edit_storage = st.text_input(
            "السعة" if ar else "Storage",
            value=product[3],
            key=f"storage_{i}"
        )

    with col2:
        edit_price = st.number_input(
            "السعر" if ar else "Price",
            min_value=0.0,
            value=float(product[4]),
            key=f"price_{i}"
        )

        edit_quantity = st.number_input(
            "الكمية" if ar else "Quantity",
            min_value=0,
            value=int(product[5]),
            key=f"quantity_{i}"
        )

        edit_reorder = st.number_input(
            "حد إعادة الطلب" if ar else "Reorder Level",
            min_value=0,
            value=int(product[6]),
            key=f"reorder_{i}"
        )

    if st.button(
        "حفظ التعديل" if ar else "Save Changes",
        type="primary"
    ):
        if not edit_model.strip():
            st.error(
                "أدخل اسم الموديل" if ar
                else "Enter the product model"
            )
        else:
            products[i] = [
                edit_category,
                edit_model.strip(),
                edit_color.strip(),
                edit_storage.strip(),
                edit_price,
                edit_quantity,
                edit_reorder
            ]

            save_data()

            st.session_state.message = (
                "تم تحديث المنتج بنجاح" if ar
                else "Product updated successfully"
            )
            st.rerun()

    st.write("---")

    st.subheader(
        "حذف المنتج" if ar else "Delete Product"
    )

    confirm_delete = st.checkbox(
        "أنا متأكد من حذف هذا المنتج"
        if ar else
        "I confirm that I want to delete this product"
    )

    if st.button(
        "حذف المنتج" if ar else "Delete Product",
        disabled=not confirm_delete
    ):
        products.pop(i)
        save_data()

        st.session_state.message = (
            "تم حذف المنتج" if ar
            else "Product deleted"
        )
        st.rerun()

    st.write("---")

    st.subheader(
        "إضافة منتج جديد" if ar
        else "Add a New Product"
    )

    col1, col2 = st.columns(2)

    with col1:
        new_category = st.selectbox(
            "الفئة" if ar else "Category",
            categories,
            key="new_category"
        )

        new_model = st.text_input(
            "الموديل" if ar else "Model",
            key="new_model"
        )

        new_color = st.text_input(
            "اللون" if ar else "Color",
            key="new_color"
        )

    with col2:
        new_storage = st.text_input(
            "السعة" if ar else "Storage",
            key="new_storage"
        )

        new_price = st.number_input(
            "السعر" if ar else "Price",
            min_value=0.0,
            key="new_price"
        )

        new_quantity = st.number_input(
            "الكمية" if ar else "Quantity",
            min_value=0,
            key="new_quantity"
        )

        new_reorder = st.number_input(
            "حد إعادة الطلب" if ar else "Reorder Level",
            min_value=0,
            value=3,
            key="new_reorder"
        )

    if st.button(
        "إضافة المنتج" if ar else "Add Product",
        type="primary"
    ):
        if not new_model.strip():
            st.error(
                "أدخل اسم الموديل" if ar
                else "Enter a product model"
            )
        elif new_price <= 0:
            st.error(
                "أدخل سعراً صحيحاً" if ar
                else "Enter a valid price"
            )
        else:
            new_product = [
                new_category,
                new_model.strip(),
                new_color.strip(),
                new_storage.strip(),
                new_price,
                new_quantity,
                new_reorder
            ]

            products.append(new_product)
            save_data()

            st.session_state.message = (
                "تمت إضافة المنتج بنجاح" if ar
                else "Product added successfully"
            )
            st.rerun()

# ---------- SALES ----------
elif page == "sales":

    if not products:
        st.info("لا توجد منتجات" if ar else "No products available")
    else:
        selected = st.selectbox(
            "المنتج" if ar else "Product",
            names
        )

        i = names.index(selected)

        st.write(
            f'{"المتوفر" if ar else "Available"}: {products[i][5]} '
            f'| ${products[i][4]}'
        )

        customer = st.selectbox(
            "الزبون" if ar else "Customer",
            ["زبون مباشر" if ar else "Walk-in"] + customers
        )

        amount = st.number_input(
            "الكمية" if ar else "Quantity",
            min_value=1
        )

        discount = st.number_input(
            "الخصم" if ar else "Discount",
            min_value=0.0
        )

        total = products[i][4] * amount - discount

        st.metric(
            "المجموع" if ar else "Total",
            f"${total:,.2f}"
        )

        if st.button(
            "إنشاء الفاتورة" if ar else "Create Invoice",
            type="primary"
        ):
            if amount > products[i][5]:
                st.error(
                    "المخزون لا يكفي" if ar
                    else "Not enough stock"
                )
            elif total < 0:
                st.error(
                    "الخصم أكبر من المجموع" if ar
                    else "Discount is too big"
                )
            else:
                products[i][5] -= amount

                sales.append([
                    f"INV-{len(sales) + 1}",
                    selected,
                    amount,
                    total,
                    customer
                ])

                save_data()

                st.session_state.message = (
                    "تم البيع" if ar else "Sale completed"
                )
                st.rerun()

    head = (
        ["الفاتورة", "المنتج", "الكمية", "المجموع", "الزبون"]
        if ar else
        ["Invoice", "Product", "Qty", "Total", "Customer"]
    )

    rows = sales

# ---------- PURCHASES ----------
elif page == "purchases":

    if len(suppliers) == 0:
        st.info(
            "أضف مورداً أولاً" if ar
            else "Add a supplier first"
        )

    elif not products:
        st.info("لا توجد منتجات" if ar else "No products available")

    else:
        selected = st.selectbox(
            "المنتج" if ar else "Product",
            names
        )

        supplier = st.selectbox(
            "المورد" if ar else "Supplier",
            suppliers
        )

        amount = st.number_input(
            "الكمية" if ar else "Quantity",
            min_value=1
        )

        cost = st.number_input(
            "تكلفة القطعة" if ar else "Unit Cost",
            min_value=0.0
        )

        if st.button(
            "تسجيل الشراء" if ar else "Record Purchase",
            type="primary"
        ):
            products[names.index(selected)][5] += amount

            purchases.append([
                supplier,
                selected,
                amount,
                amount * cost
            ])

            save_data()

            st.session_state.message = (
                "تم التسجيل" if ar else "Purchase recorded"
            )
            st.rerun()

    head = (
        ["المورد", "المنتج", "الكمية", "المجموع"]
        if ar else
        ["Supplier", "Product", "Qty", "Total"]
    )

    rows = purchases

# ---------- DEVICES ----------
elif page == "devices":

    if not products:
        st.info("لا توجد منتجات" if ar else "No products available")
    else:
        selected = st.selectbox(
            "المنتج" if ar else "Product",
            names
        )

        serial = st.text_input(
            "الرقم التسلسلي" if ar else "Serial Number"
        ).strip().upper()

        imei = st.text_input("IMEI").strip()

        warranty = st.text_input(
            "انتهاء الكفالة" if ar else "Warranty Expiry"
        )

        if st.button(
            "تسجيل الجهاز" if ar else "Register Device",
            type="primary"
        ):
            repeated = any(
                (serial and serial == d[1]) or
                (imei and imei == d[2])
                for d in devices
            )

            if serial == "" and imei == "":
                st.error(
                    "أدخل الرقم التسلسلي أو IMEI" if ar
                    else "Enter serial number or IMEI"
                )

            elif imei and (len(imei) != 15 or not imei.isdigit()):
                st.error(
                    "IMEI يجب أن يكون 15 رقماً" if ar
                    else "IMEI must be 15 digits"
                )

            elif repeated:
                st.error(
                    "الجهاز مسجل مسبقاً" if ar
                    else "Device already registered"
                )

            else:
                devices.append([
                    selected, serial, imei, warranty
                ])

                save_data()

                st.session_state.message = (
                    "تم التسجيل" if ar else "Device registered"
                )
                st.rerun()

    head = (
        ["المنتج", "التسلسلي", "IMEI", "الكفالة"]
        if ar else
        ["Product", "Serial", "IMEI", "Warranty"]
    )

    rows = devices

# ---------- INVENTORY ----------
elif page == "inventory":

    only_low = st.checkbox(
        "المخزون المنخفض فقط" if ar
        else "Low Stock Only"
    )

    head = (
        ["المنتج", "السعر", "الكمية", "حد إعادة الطلب", "قيمة المخزون", "الحالة"]
        if ar else
        ["Product", "Price", "Qty", "Reorder Level", "Stock Value", "Status"]
    )

    total_inventory_value = 0

    for i, p in enumerate(products):

        quantity = p[5]
        reorder_level = p[6]
        value = p[4] * quantity

        total_inventory_value += value

        if quantity == 0:
            status = "نفد" if ar else "Out"
        elif quantity <= reorder_level:
            status = "منخفض" if ar else "Low"
        else:
            status = "متوفر" if ar else "OK"

        if not only_low or quantity <= reorder_level:
            rows.append([
                names[i],
                f"${p[4]:,.2f}",
                quantity,
                reorder_level,
                f"${value:,.2f}",
                status
            ])

    st.metric(
        "إجمالي قيمة المخزون" if ar else "Total Inventory Value",
        f"${total_inventory_value:,.2f}"
    )

# ---------- CUSTOMERS & SUPPLIERS ----------
elif page == "customers" or page == "suppliers":

    people = customers if page == "customers" else suppliers

    name = st.text_input(
        "الاسم" if ar else "Name",
        key="name_" + page
    )

    if st.button(
        "إضافة" if ar else "Add",
        type="primary"
    ):
        if name.strip() == "" or name.strip() in people:
            st.error(
                "أدخل اسماً جديداً" if ar
                else "Enter a new name"
            )
        else:
            people.append(name.strip())
            save_data()

            st.session_state.message = (
                "تمت الإضافة" if ar else "Added"
            )
            st.rerun()

    head = ["الاسم"] if ar else ["Name"]

    for person in people:
        rows.append([person])

# ---------- EXPENSES ----------
elif page == "expenses":

    description = st.text_input(
        "الوصف" if ar else "Description"
    )

    amount = st.number_input(
        "المبلغ" if ar else "Amount",
        min_value=0.0
    )

    if st.button(
        "إضافة مصروف" if ar else "Add Expense",
        type="primary"
    ):
        if description.strip() == "" or amount == 0:
            st.error(
                "أدخل الوصف والمبلغ" if ar
                else "Enter description and amount"
            )
        else:
            expenses.append([
                description.strip(), amount
            ])

            save_data()

            st.session_state.message = (
                "تمت الإضافة" if ar else "Expense added"
            )
            st.rerun()

    head = (
        ["الوصف", "المبلغ"]
        if ar else
        ["Description", "Amount"]
    )

    rows = expenses

# ---------- REPORTS ----------
elif page == "reports":

    sold = sum(s[3] for s in sales)
    bought = sum(b[3] for b in purchases)
    spent = sum(e[1] for e in expenses)

    inventory_value = sum(
        p[4] * p[5] for p in products
    )

    a, b, c, d = st.columns(4)

    a.metric(
        "المبيعات" if ar else "Sales",
        f"${sold:,.2f}"
    )

    b.metric(
        "المشتريات" if ar else "Purchases",
        f"${bought:,.2f}"
    )

    c.metric(
        "المصاريف" if ar else "Expenses",
        f"${spent:,.2f}"
    )

    d.metric(
        "قيمة المخزون" if ar else "Inventory Value",
        f"${inventory_value:,.2f}"
    )

    categories = []

    for p in products:
        if p[0] not in categories:
            categories.append(p[0])

    head = (
        ["الفئة", "القطع", "قيمة المخزون"]
        if ar else
        ["Category", "Units", "Stock Value"]
    )

    for category in categories:
        units = 0
        value = 0

        for p in products:
            if p[0] == category:
                units += p[5]
                value += p[4] * p[5]

        rows.append([
            category,
            units,
            f"${value:,.2f}"
        ])

# ---------- SETTINGS ----------
elif page == "settings":

    new_limit = st.number_input(
        "حد إعادة الطلب الافتراضي للأصناف الجديدة"
        if ar else
        "Default reorder level for new products",
        min_value=0,
        value=int(st.session_state.limit)
    )

    if st.button(
        "حفظ الإعدادات" if ar else "Save Settings"
    ):
        st.session_state.limit = new_limit
        save_data()

        st.session_state.message = (
            "تم الحفظ" if ar else "Settings saved"
        )
        st.rerun()

    st.write("---")

    st.subheader(
        "تغيير كلمة المرور" if ar else "Change Password"
    )

    old_password = st.text_input(
        "كلمة المرور الحالية" if ar else "Current Password",
        type="password"
    )

    new_password = st.text_input(
        "كلمة المرور الجديدة" if ar else "New Password",
        type="password"
    )

    confirm_password = st.text_input(
        "تأكيد كلمة المرور الجديدة" if ar else "Confirm New Password",
        type="password"
    )

    if st.button(
        "تحديث كلمة المرور" if ar else "Update Password"
    ):
        if old_password != st.session_state.password:
            st.error(
                "كلمة المرور الحالية غير صحيحة" if ar
                else "Current password is incorrect"
            )

        elif len(new_password) < 4:
            st.error(
                "كلمة المرور قصيرة جداً" if ar
                else "Password is too short"
            )

        elif new_password != confirm_password:
            st.error(
                "كلمتا المرور غير متطابقتين" if ar
                else "Passwords do not match"
            )

        else:
            st.session_state.password = new_password
            save_data()

            st.success(
                "تم تغيير كلمة المرور" if ar
                else "Password updated successfully"
            )

    st.write("---")

    st.subheader(
        "إدارة النظام" if ar else "System Management"
    )

    if st.button(
        "تسجيل الخروج" if ar else "Sign Out"
    ):
        st.session_state.logged_in = False
        st.rerun()

# ================= 8) DRAW THE TABLE =================

if len(rows) > 0:

    table = '<div class="wide"><table><tr>'

    for title in head:
        table += f"<th>{title}</th>"

    table += "</tr>"

    for row in rows:
        table += "<tr>"

        for value in row:
            table += (
                f"<td>{str(value).replace('<', '')}</td>"
            )

        table += "</tr>"

    st.markdown(
        table + "</table></div>",
        unsafe_allow_html=True
    )
