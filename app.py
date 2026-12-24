
import streamlit as st
import sqlite3
import json
import html

st.set_page_config(
    page_title="نظام إدارة المخزون",
    page_icon="📦",
    layout="wide"
)

DB_NAME = "inventory.db"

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

# ================= 2) DATABASE & SAVING =================
def connect_db():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def create_initial_products():
    result = []

    for item in catalog:
        for color in item[2]:
            for option in item[3]:
                quantity = 3 + len(result) % 10

                # category, model, color, storage, price, quantity, reorder
                result.append([
                    item[0], item[1], color,
                    option[0], option[1], quantity, 3
                ])

    return result


def initialize_database():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS app_data (
            id INTEGER PRIMARY KEY,
            data TEXT NOT NULL
        )
    """)

    cur.execute("SELECT data FROM app_data WHERE id = 1")
    result = cur.fetchone()

    if result is None:
        initial_data = {
            "products": create_initial_products(),
            "sales": [],
            "purchases": [],
            "devices": [],
            "customers": [],
            "suppliers": [],
            "expenses": [],
            "limit": 3
        }

        cur.execute(
            "INSERT INTO app_data (id, data) VALUES (1, ?)",
            (json.dumps(initial_data),)
        )

    conn.commit()
    conn.close()


def load_data():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT data FROM app_data WHERE id = 1")
    result = cur.fetchone()
    conn.close()

    data = json.loads(result[0])

    # Support older six-field products
    for product in data["products"]:
        if len(product) == 6:
            product.append(3)

    return data


def save_data():
    data = {
        "products": st.session_state.products,
        "sales": st.session_state.sales,
        "purchases": st.session_state.purchases,
        "devices": st.session_state.devices,
        "customers": st.session_state.customers,
        "suppliers": st.session_state.suppliers,
        "expenses": st.session_state.expenses,
        "limit": st.session_state.limit
    }

    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO app_data (id, data)
        VALUES (1, ?)
        ON CONFLICT(id) DO UPDATE SET data = excluded.data
    """, (json.dumps(data),))

    conn.commit()
    conn.close()


initialize_database()

if "products" not in st.session_state:
    saved_data = load_data()

    for key, value in saved_data.items():
        st.session_state[key] = value

    st.session_state.logged_in = False
    st.session_state.message = ""

products = st.session_state.products
sales = st.session_state.sales
purchases = st.session_state.purchases
devices = st.session_state.devices
customers = st.session_state.customers
suppliers = st.session_state.suppliers
expenses = st.session_state.expenses

# ================= 3) LANGUAGE AND DESIGN =================
if "language" not in st.session_state:
    st.session_state.language = "AR"

lang_col1, lang_col2, lang_col3 = st.columns([1, 1, 8])

with lang_col1:
    if st.button("AR", use_container_width=True):
        st.session_state.language = "AR"
        st.rerun()

with lang_col2:
    if st.button("EN", use_container_width=True):
        st.session_state.language = "EN"
        st.rerun()

ar = st.session_state.language == "AR"
direction = "rtl" if ar else "ltr"

style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&family=Inter:wght@300;400;600;700&display=swap');
html, body, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1, .stApp h3, .stApp td, .stApp th {
    font-family: 'Inter', 'IBM Plex Sans Arabic', sans-serif; }
.block-container { max-width: 1100px; direction: DIRECTION; }
.hero { text-align: center; padding: 30px 8px; }
.stApp .hero h1 { font-size: 40px; font-weight: 700; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); gap: 14px; }
.card { background: rgba(128,128,140,.09); border-radius: 22px; padding: 24px; text-align: center; }
.stButton button { border-radius: 999px; }
button[kind="primary"] { background: #0071e3; border-color: #0071e3; }
.wide { overflow-x: auto; }
.wide table { width: 100%; }
div[role="radiogroup"] { flex-wrap: wrap; gap: 8px; }
[data-testid="stRadioOption"] { margin: 0; padding: 7px 14px; border-radius: 10px;
    border: 1px solid rgba(128,128,128,.35); }
[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display: none; }
[data-testid="stRadioOption"]:has(input:checked) { background: #0071e3; border-color: #0071e3; }
[data-testid="stRadioOption"]:has(input:checked) p { color: #fff; }
</style>
"""

st.markdown(style.replace("DIRECTION", direction), unsafe_allow_html=True)

st.markdown(
    "### 📦 " + ("نظام إدارة المخزون" if ar else "Inventory Management System")
)

# ================= 4) TRANSLATIONS =================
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
    "الرئيسية", "لوحة التحكم", "المنتجات", "المبيعات", "المشتريات",
    "الأجهزة", "المخزون", "الزبائن", "الموردون",
    "المصاريف", "التقارير", "الإعدادات"
]

titles = arabic if ar else english

# ================= 5) LOGIN =================
PASSWORD = "1234"

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:
    st.markdown(
        f'<div class="hero"><h1>{"نظام إدارة المخزون" if ar else "Inventory Management System"}</h1></div>',
        unsafe_allow_html=True
    )

    _, login_col, _ = st.columns([1, 1.5, 1])

    with login_col:
        typed = st.text_input(
            "كلمة السر" if ar else "Password",
            type="password"
        )

        if st.button(
            "دخول" if ar else "Sign in",
            type="primary",
            use_container_width=True
        ):
            if typed == PASSWORD:
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("كلمة السر غير صحيحة" if ar else "Wrong password")

    st.stop()

# ================= 6) MENU =================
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

# ================= 7) HELPERS =================
def product_name(p):
    return f"{p[1]} | {p[3]} | {p[2]}"


def get_product_names():
    return [product_name(p) for p in products]


def draw_table(head, rows):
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

        st.markdown(table + "</table></div>", unsafe_allow_html=True)


names = get_product_names()
limit = st.session_state.limit

# ================= 8) RESTOCK ALERT =================
restock = [
    f"{product_name(p)} ({p[5]})"
    for p in products
    if p[5] <= p[6]
]

if restock:
    text = (
        f"⚠️ **{len(restock)} منتج بحاجة إلى تجديد المخزون**"
        if ar else
        f"⚠️ **{len(restock)} products need restocking**"
    )

    for item in restock[:3]:
        text += f"\n\n- {item}"

    if len(restock) > 3:
        text += "\n\n" + (
            "الباقي في صفحة المخزون" if ar
            else "See the rest in Inventory"
        )

    st.warning(text)

head = []
rows = []

# ================= 9) HOME / CATALOG =================
if page == "store":
    search = st.text_input("بحث" if ar else "Search")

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
            f'<div class="card"><h3>{html.escape(model)}</h3>'
            f'<p>{html.escape(", ".join(colors))}</p>'
            f'<p><b>{"يبدأ من" if ar else "From"} ${lowest}</b></p>'
            f'<p>{"المتوفر" if ar else "In stock"}: {units}</p></div>'
        )

    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)

# ================= 10) DASHBOARD =================
elif page == "dashboard":
    units = sum(p[5] for p in products)
    low = sum(1 for p in products if p[5] <= p[6])
    total_sales = sum(s[3] for s in sales)
    stock_value = sum(p[4] * p[5] for p in products)

    a, b, c, d = st.columns(4)

    a.metric("القطع المتوفرة" if ar else "Units in stock", units)
    b.metric("مخزون منخفض" if ar else "Low stock", low)
    c.metric("المبيعات" if ar else "Sales", f"${total_sales:,.2f}")
    d.metric("قيمة المخزون" if ar else "Inventory Value", f"${stock_value:,.2f}")

    st.divider()

    st.subheader("الأصناف التي تحتاج إعادة طلب" if ar else "Items to Reorder")

    low_products = [p for p in products if p[5] <= p[6]]

    rows = [
        [product_name(p), p[5], p[6], f"${p[4] * p[5]:,.2f}"]
        for p in low_products
    ]

    head = (
        ["المنتج", "الكمية", "حد إعادة الطلب", "قيمة المخزون"]
        if ar else
        ["Product", "Quantity", "Reorder Level", "Stock Value"]
    )

    draw_table(head, rows)

# ================= 11) PRODUCTS =================
elif page == "products":
    tab_add, tab_edit = st.tabs([
        "إضافة منتج" if ar else "Add Product",
        "تعديل / حذف منتج" if ar else "Edit / Delete Product"
    ])

    # ADD PRODUCT
    with tab_add:
        st.subheader("إضافة منتج جديد" if ar else "Add New Product")

        categories = [
            "iPhone", "iPad", "Mac", "Watch",
            "AirPods", "Accessories", "Other"
        ]

        col1, col2 = st.columns(2)

        with col1:
            category = st.selectbox(
                "الفئة" if ar else "Category",
                categories
            )

            model = st.text_input("الموديل" if ar else "Model")
            color = st.text_input("اللون" if ar else "Color")

        with col2:
            storage = st.text_input("السعة" if ar else "Storage")

            price = st.number_input(
                "السعر" if ar else "Price",
                min_value=0.0,
                step=1.0
            )

            quantity = st.number_input(
                "الكمية" if ar else "Quantity",
                min_value=0,
                step=1
            )

            reorder = st.number_input(
                "حد إعادة الطلب" if ar else "Reorder Level",
                min_value=0,
                value=3,
                step=1
            )

        if st.button(
            "إضافة المنتج" if ar else "Add Product",
            type="primary"
        ):
            new_name = f"{model.strip()} | {storage.strip()} | {color.strip()}"

            if not model.strip():
                st.error("أدخل اسم المنتج" if ar else "Enter product name")

            elif new_name in names:
                st.error("هذا المنتج موجود مسبقاً" if ar else "Product already exists")

            else:
                products.append([
                    category,
                    model.strip(),
                    color.strip(),
                    storage.strip(),
                    price,
                    quantity,
                    reorder
                ])

                save_data()

                st.session_state.message = (
                    "تمت إضافة المنتج بنجاح" if ar
                    else "Product added successfully"
                )
                st.rerun()

    # EDIT / DELETE PRODUCT
    with tab_edit:
        if not products:
            st.info("لا توجد منتجات" if ar else "No products available")

        else:
            selected_index = st.selectbox(
                "اختر المنتج" if ar else "Select Product",
                range(len(products)),
                format_func=lambda i: f"{product_name(products[i])} | ID: {i + 1}"
            )

            selected = products[selected_index]

            categories = [
                "iPhone", "iPad", "Mac", "Watch",
                "AirPods", "Accessories", "Other"
            ]

            col1, col2 = st.columns(2)

            with col1:
                current_category = (
                    categories.index(selected[0])
                    if selected[0] in categories else 0
                )

                edit_category = st.selectbox(
                    "الفئة" if ar else "Category",
                    categories,
                    index=current_category,
                    key="edit_category"
                )

                edit_model = st.text_input(
                    "الموديل" if ar else "Model",
                    value=selected[1],
                    key="edit_model"
                )

                edit_color = st.text_input(
                    "اللون" if ar else "Color",
                    value=selected[2],
                    key="edit_color"
                )

                edit_storage = st.text_input(
                    "السعة" if ar else "Storage",
                    value=selected[3],
                    key="edit_storage"
                )

            with col2:
                edit_price = st.number_input(
                    "السعر" if ar else "Price",
                    min_value=0.0,
                    value=float(selected[4]),
                    step=1.0,
                    key="edit_price"
                )

                edit_quantity = st.number_input(
                    "الكمية" if ar else "Quantity",
                    min_value=0,
                    value=int(selected[5]),
                    step=1,
                    key="edit_quantity"
                )

                edit_reorder = st.number_input(
                    "حد إعادة الطلب" if ar else "Reorder Level",
                    min_value=0,
                    value=int(selected[6]),
                    step=1,
                    key="edit_reorder"
                )

            if st.button(
                "حفظ التعديلات" if ar else "Save Changes",
                type="primary"
            ):
                if not edit_model.strip():
                    st.error("أدخل اسم المنتج" if ar else "Enter product name")
                else:
                    products[selected_index] = [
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

            st.divider()

            st.subheader("حذف المنتج" if ar else "Delete Product")

            confirm_delete = st.checkbox(
                "أنا متأكد من حذف هذا المنتج" if ar
                else "I confirm deleting this product"
            )

            if st.button(
                "تأكيد الحذف" if ar else "Confirm Delete",
                disabled=not confirm_delete
            ):
                products.pop(selected_index)
                save_data()

                st.session_state.message = (
                    "تم حذف المنتج" if ar
                    else "Product deleted"
                )
                st.rerun()

# ================= 12) SALES =================
elif page == "sales":
    if not products:
        st.info("لا توجد منتجات" if ar else "No products available")

    else:
        names = get_product_names()

        selected = st.selectbox(
            "المنتج" if ar else "Product",
            range(len(products)),
            format_func=lambda i: names[i]
        )

        p = products[selected]

        st.write(
            f'{"المتوفر" if ar else "Available"}: {p[5]} | ${p[4]}'
        )

        customer = st.selectbox(
            "الزبون" if ar else "Customer",
            ["زبون مباشر" if ar else "Walk-in"] + customers
        )

        amount = st.number_input(
            "الكمية" if ar else "Quantity",
            min_value=1,
            step=1
        )

        discount = st.number_input(
            "الخصم" if ar else "Discount",
            min_value=0.0
        )

        total = p[4] * amount - discount

        st.metric("المجموع" if ar else "Total", f"${total:,.2f}")

        if st.button(
            "إنشاء الفاتورة" if ar else "Create Invoice",
            type="primary"
        ):
            if amount > p[5]:
                st.error("المخزون لا يكفي" if ar else "Not enough stock")

            elif total < 0:
                st.error("الخصم أكبر من المجموع" if ar else "Discount is too big")

            else:
                p[5] -= amount

                sales.append([
                    f"INV-{len(sales) + 1}",
                    names[selected],
                    amount,
                    total,
                    customer
                ])

                save_data()

                st.session_state.message = (
                    "تم البيع بنجاح" if ar else "Sale completed"
                )
                st.rerun()

    head = (
        ["الفاتورة", "المنتج", "الكمية", "المجموع", "الزبون"]
        if ar else
        ["Invoice", "Product", "Quantity", "Total", "Customer"]
    )

    rows = sales

# ================= 13) PURCHASES =================
elif page == "purchases":
    if not suppliers:
        st.info("أضف مورداً أولاً" if ar else "Add a supplier first")

    elif not products:
        st.info("لا توجد منتجات" if ar else "No products available")

    else:
        names = get_product_names()

        selected = st.selectbox(
            "المنتج" if ar else "Product",
            range(len(products)),
            format_func=lambda i: names[i]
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
            products[selected][5] += amount

            purchases.append([
                supplier,
                names[selected],
                amount,
                amount * cost
            ])

            save_data()

            st.session_state.message = (
                "تم تسجيل الشراء" if ar else "Purchase recorded"
            )
            st.rerun()

    head = (
        ["المورد", "المنتج", "الكمية", "المجموع"]
        if ar else
        ["Supplier", "Product", "Quantity", "Total"]
    )

    rows = purchases

# ================= 14) DEVICES =================
elif page == "devices":
    if products:
        names = get_product_names()

        selected = st.selectbox(
            "المنتج" if ar else "Product",
            range(len(products)),
            format_func=lambda i: names[i]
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

            if not serial and not imei:
                st.error("أدخل الرقم التسلسلي أو IMEI" if ar else "Enter serial or IMEI")

            elif imei and (len(imei) != 15 or not imei.isdigit()):
                st.error("IMEI يجب أن يكون 15 رقماً" if ar else "IMEI must be 15 digits")

            elif repeated:
                st.error("الجهاز مسجل مسبقاً" if ar else "Device already registered")

            else:
                devices.append([
                    names[selected],
                    serial,
                    imei,
                    warranty
                ])

                save_data()

                st.session_state.message = (
                    "تم تسجيل الجهاز" if ar else "Device registered"
                )
                st.rerun()

    head = (
        ["المنتج", "التسلسلي", "IMEI", "الكفالة"]
        if ar else
        ["Product", "Serial", "IMEI", "Warranty"]
    )

    rows = devices

# ================= 15) INVENTORY =================
elif page == "inventory":
    only_low = st.checkbox(
        "المخزون المنخفض فقط" if ar else "Low Stock Only"
    )

    category_options = ["All"] + sorted(set(p[0] for p in products))

    selected_category = st.selectbox(
        "الفئة" if ar else "Category",
        ["الكل"] + category_options[1:] if ar else category_options
    )

    head = (
        ["المنتج", "السعر", "الكمية", "حد إعادة الطلب", "قيمة المخزون", "الحالة"]
        if ar else
        ["Product", "Price", "Quantity", "Reorder Level", "Stock Value", "Status"]
    )

    for p in products:
        if ar:
            category_match = selected_category == "الكل" or p[0] == selected_category
        else:
            category_match = selected_category == "All" or p[0] == selected_category

        if not category_match:
            continue

        if only_low and p[5] > p[6]:
            continue

        if p[5] == 0:
            status = "نفد" if ar else "Out of Stock"
        elif p[5] <= p[6]:
            status = "يحتاج إعادة طلب" if ar else "Reorder Required"
        else:
            status = "متوفر" if ar else "Available"

        stock_value = p[4] * p[5]

        rows.append([
            product_name(p),
            f"${p[4]:,.2f}",
            p[5],
            p[6],
            f"${stock_value:,.2f}",
            status
        ])

    draw_table(head, rows)

    filtered_value = sum(
        p[4] * p[5]
        for p in products
        if (selected_category == ("الكل" if ar else "All") or p[0] == selected_category)
    )

    st.metric(
        "قيمة المخزون" if ar else "Inventory Value",
        f"${filtered_value:,.2f}"
    )

# ================= 16) CUSTOMERS & SUPPLIERS =================
elif page in ["customers", "suppliers"]:
    people = customers if page == "customers" else suppliers

    name = st.text_input(
        "الاسم" if ar else "Name",
        key="name_" + page
    )

    if st.button("إضافة" if ar else "Add", type="primary"):
        if not name.strip() or name.strip() in people:
            st.error("أدخل اسماً جديداً" if ar else "Enter a new name")

        else:
            people.append(name.strip())
            save_data()

            st.session_state.message = (
                "تمت الإضافة" if ar else "Added successfully"
            )
            st.rerun()

    head = ["الاسم"] if ar else ["Name"]
    rows = [[person] for person in people]

# ================= 17) EXPENSES =================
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
        if not description.strip() or amount <= 0:
            st.error("أدخل الوصف والمبلغ" if ar else "Enter description and amount")

        else:
            expenses.append([description.strip(), amount])
            save_data()

            st.session_state.message = (
                "تمت إضافة المصروف" if ar else "Expense added"
            )
            st.rerun()

    head = (
        ["الوصف", "المبلغ"] if ar
        else ["Description", "Amount"]
    )

    rows = expenses

# ================= 18) REPORTS =================
elif page == "reports":
    sold = sum(s[3] for s in sales)
    bought = sum(b[3] for b in purchases)
    spent = sum(e[1] for e in expenses)
    stock_value = sum(p[4] * p[5] for p in products)

    a, b, c, d = st.columns(4)

    a.metric("المبيعات" if ar else "Sales", f"${sold:,.2f}")
    b.metric("المشتريات" if ar else "Purchases", f"${bought:,.2f}")
    c.metric("المصاريف" if ar else "Expenses", f"${spent:,.2f}")
    d.metric("قيمة المخزون" if ar else "Inventory Value", f"${stock_value:,.2f}")

    categories = sorted(set(p[0] for p in products))

    head = (
        ["الفئة", "عدد القطع", "قيمة المخزون"]
        if ar else
        ["Category", "Units", "Stock Value"]
    )

    for category in categories:
        category_products = [p for p in products if p[0] == category]

        units = sum(p[5] for p in category_products)
        value = sum(p[4] * p[5] for p in category_products)

        rows.append([category, units, f"${value:,.2f}"])

# ================= 19) SETTINGS =================
elif page == "settings":
    st.subheader("إعدادات المخزون" if ar else "Inventory Settings")

    new_limit = st.number_input(
        "حد التنبيه الافتراضي" if ar else "Default Alert Level",
        min_value=0,
        value=int(limit)
    )

    if st.button("حفظ حد التنبيه" if ar else "Save Alert Level"):
        st.session_state.limit = new_limit
        save_data()

        st.session_state.message = (
            "تم حفظ الإعدادات" if ar else "Settings saved"
        )
        st.rerun()

    st.divider()

    if st.button(
        "تصفير كل الكميات" if ar else "Set All Quantities to Zero"
    ):
        for p in products:
            p[5] = 0

        save_data()

        st.session_state.message = (
            "تم تصفير الكميات" if ar else "All quantities set to zero"
        )
        st.rerun()

    st.divider()

    st.subheader("معلومات النظام" if ar else "System Information")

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

    if st.button("تسجيل الخروج" if ar else "Sign Out"):
        st.session_state.logged_in = False
        st.rerun()

# ================= 20) DRAW TABLE =================
draw_table(head, rows)
