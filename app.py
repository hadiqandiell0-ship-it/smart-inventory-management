
import streamlit as st
import sqlite3
import hashlib
import secrets
import pandas as pd

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================
st.set_page_config(
    page_title="Inventory Management System",
    page_icon="📦",
    layout="wide"
)

DB_NAME = "inventory.db"

# =====================================================
# 2. DATABASE
# =====================================================
def connect_db():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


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

    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    cur.execute(
        "SELECT value FROM settings WHERE key = 'password'"
    )
    result = cur.fetchone()

    if result is None:
        cur.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?)",
            ("password", hash_password("1234"))
        )

    conn.commit()
    conn.close()


def get_setting(key):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("SELECT value FROM settings WHERE key = ?", (key,))
    result = cur.fetchone()
    conn.close()
    return result[0] if result else None


def set_setting(key, value):
    conn = connect_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO settings (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value = excluded.value
    """, (key, str(value)))
    conn.commit()
    conn.close()


def get_products():
    conn = connect_db()
    df = pd.read_sql_query("SELECT * FROM products ORDER BY id DESC", conn)
    conn.close()
    return df


def add_product(category, model, color, storage, price, quantity, reorder):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO products
        (category, model, color, storage, price, quantity, reorder_level)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (category, model, color, storage, price, quantity, reorder))

    conn.commit()
    conn.close()


def update_product(product_id, category, model, color, storage,
                   price, quantity, reorder):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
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
    cur = conn.cursor()
    cur.execute("DELETE FROM products WHERE id=?", (product_id,))
    conn.commit()
    conn.close()


initialize_database()

# =====================================================
# 3. LANGUAGE
# =====================================================
if "language" not in st.session_state:
    st.session_state.language = "AR"

lang_col1, lang_col2, lang_col3 = st.columns([1, 1, 8])

with lang_col1:
    if st.button("AR", use_container_width=True):
        st.session_state.language = "AR"

with lang_col2:
    if st.button("EN", use_container_width=True):
        st.session_state.language = "EN"

AR = st.session_state.language == "AR"

T = {
    "title": "نظام إدارة المخزون" if AR else "Inventory Management System",
    "login": "تسجيل الدخول" if AR else "Login",
    "username": "اسم المستخدم" if AR else "Username",
    "password": "كلمة المرور" if AR else "Password",
    "login_btn": "دخول" if AR else "Sign In",
    "wrong_login": "اسم المستخدم أو كلمة المرور غير صحيحة" if AR else "Incorrect username or password",
    "home": "الرئيسية" if AR else "Home",
    "products": "المنتجات" if AR else "Products",
    "inventory": "المخزون" if AR else "Inventory",
    "settings": "الإعدادات" if AR else "Settings",
    "logout": "تسجيل الخروج" if AR else "Logout",
    "total_products": "عدد الأصناف" if AR else "Total Products",
    "total_quantity": "إجمالي الكمية" if AR else "Total Quantity",
    "stock_value": "قيمة المخزون" if AR else "Inventory Value",
    "low_stock": "أصناف تحتاج إعادة طلب" if AR else "Items to Reorder",
    "low_list": "قائمة الأصناف التي وصلت لحد إعادة الطلب" if AR else "Products at or below reorder level",
    "add_product": "إضافة منتج جديد" if AR else "Add New Product",
    "edit_product": "تعديل منتج" if AR else "Edit Product",
    "delete_product": "حذف المنتج" if AR else "Delete Product",
    "category": "الفئة" if AR else "Category",
    "model": "اسم المنتج / الموديل" if AR else "Product / Model",
    "color": "اللون" if AR else "Color",
    "storage": "السعة" if AR else "Storage",
    "price": "السعر" if AR else "Price",
    "quantity": "الكمية" if AR else "Quantity",
    "reorder": "حد إعادة الطلب" if AR else "Reorder Level",
    "save": "حفظ التغييرات" if AR else "Save Changes",
    "add": "إضافة المنتج" if AR else "Add Product",
    "select": "اختر المنتج" if AR else "Select Product",
    "confirm_delete": "أنا متأكد من حذف هذا المنتج" if AR else "I confirm deleting this product",
    "delete": "تأكيد الحذف" if AR else "Confirm Delete",
    "no_products": "لا توجد منتجات حتى الآن." if AR else "No products added yet.",
    "all_products": "جميع المنتجات" if AR else "All Products",
    "filter": "تصفية حسب الفئة" if AR else "Filter by Category",
    "all": "الكل" if AR else "All",
    "low_only": "عرض الأصناف التي تحتاج إعادة طلب فقط" if AR else "Show reorder items only",
    "change_password": "تغيير كلمة المرور" if AR else "Change Password",
    "old_password": "كلمة المرور الحالية" if AR else "Current Password",
    "new_password": "كلمة المرور الجديدة" if AR else "New Password",
    "confirm_password": "تأكيد كلمة المرور الجديدة" if AR else "Confirm New Password",
    "update_password": "تحديث كلمة المرور" if AR else "Update Password",
    "password_changed": "تم تغيير كلمة المرور بنجاح" if AR else "Password changed successfully",
    "incorrect_old": "كلمة المرور الحالية غير صحيحة" if AR else "Current password is incorrect",
    "password_mismatch": "كلمتا المرور غير متطابقتين" if AR else "Passwords do not match",
    "required": "يرجى تعبئة جميع الحقول المطلوبة" if AR else "Please fill in all required fields",
    "added": "تمت إضافة المنتج بنجاح" if AR else "Product added successfully",
    "updated": "تم تحديث المنتج بنجاح" if AR else "Product updated successfully",
    "deleted": "تم حذف المنتج بنجاح" if AR else "Product deleted successfully",
    "status": "الحالة" if AR else "Status",
    "available": "متوفر" if AR else "Available",
    "reorder_status": "يحتاج إعادة طلب" if AR else "Reorder Required",
    "value": "قيمة المخزون" if AR else "Stock Value",
    "no_low": "لا توجد أصناف تحتاج إلى إعادة طلب حالياً." if AR else "No products need reordering right now.",
    "choose_category": "اختر الفئة" if AR else "Select Category",
    "dashboard_note": "ملخص حالة المخزون" if AR else "Inventory Overview",
}

# =====================================================
# 4. STYLE
# =====================================================
st.markdown("""
<style>
    .stApp {
        background-color: #f5f7fb;
    }

    h1, h2, h3 {
        color: #10233f;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #e5eaf1;
        padding: 18px;
        border-radius: 12px;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    section[data-testid="stSidebar"] {
        background-color: #10233f;
    }

    section[data-testid="stSidebar"] * {
        color: white;
    }

    .main-title {
        color: #10233f;
        font-size: 30px;
        font-weight: 800;
    }

    .subtitle {
        color: #738096;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)

# =====================================================
# 5. LOGIN
# =====================================================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.markdown(
        f"<h1 style='text-align:center'>{T['title']}</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"<p style='text-align:center;color:gray'>📦 {T['login']}</p>",
        unsafe_allow_html=True
    )

    st.write("")

    _, login_col, _ = st.columns([1, 1.5, 1])

    with login_col:
        with st.form("login_form"):
            username = st.text_input(T["username"])
            password = st.text_input(T["password"], type="password")
            submitted = st.form_submit_button(
                T["login_btn"],
                use_container_width=True
            )

        if submitted:
            saved_password = get_setting("password")

            if username.strip().lower() == "admin" and check_password(
                password, saved_password
            ):
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error(T["wrong_login"])

    st.stop()

# =====================================================
# 6. SIDEBAR NAVIGATION
# =====================================================
with st.sidebar:
    st.markdown(f"## 📦 {T['title']}")
    st.divider()

    page = st.radio(
        "Navigation",
        [
            T["home"],
            T["products"],
            T["inventory"],
            T["settings"]
        ],
        label_visibility="collapsed"
    )

    st.divider()

    if st.button(T["logout"], use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

# =====================================================
# 7. LOAD DATA
# =====================================================
products = get_products()

# =====================================================
# 8. HOME PAGE
# =====================================================
if page == T["home"]:

    st.markdown(
        f"<div class='main-title'>{T['home']}</div>",
        unsafe_allow_html=True
    )
    st.caption(T["dashboard_note"])

    products = get_products()

    if len(products) > 0:
        total_products = len(products)
        total_quantity = int(products["quantity"].sum())
        inventory_value = float(
            (products["price"] * products["quantity"]).sum()
        )

        low_products = products[
            products["quantity"] <= products["reorder_level"]
        ]

        low_count = len(low_products)
    else:
        total_products = 0
        total_quantity = 0
        inventory_value = 0
        low_products = pd.DataFrame()
        low_count = 0

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(T["total_products"], total_products)
    c2.metric(T["total_quantity"], total_quantity)
    c3.metric(T["stock_value"], f"${inventory_value:,.2f}")
    c4.metric(T["low_stock"], low_count)

    st.divider()

    st.subheader(T["low_list"])

    if len(low_products) > 0:
        display = low_products[
            ["category", "model", "color", "quantity", "reorder_level"]
        ].copy()

        display.columns = [
            T["category"],
            T["model"],
            T["color"],
            T["quantity"],
            T["reorder"]
        ]

        st.dataframe(display, use_container_width=True, hide_index=True)
    else:
        st.success(T["no_low"])

    st.divider()
    st.subheader(T["all_products"])

    if len(products) > 0:
        summary = products[
            ["category", "model", "quantity", "price"]
        ].copy()

        summary[T["value"]] = (
            summary["quantity"] * summary["price"]
        )

        summary.columns = [
            T["category"],
            T["model"],
            T["quantity"],
            T["price"],
            T["value"]
        ]

        st.dataframe(summary, use_container_width=True, hide_index=True)
    else:
        st.info(T["no_products"])

# =====================================================
# 9. PRODUCTS PAGE
# =====================================================
elif page == T["products"]:

    st.markdown(
        f"<div class='main-title'>{T['products']}</div>",
        unsafe_allow_html=True
    )

    products = get_products()

    tab_add, tab_edit = st.tabs([
        T["add_product"],
        T["edit_product"]
    ])

    # ---------------- ADD PRODUCT ----------------
    with tab_add:

        with st.form("add_product_form", clear_on_submit=True):

            st.subheader(T["add_product"])

            col1, col2 = st.columns(2)

            with col1:
                category = st.selectbox(
                    T["category"],
                    [
                        "iPhone",
                        "iPad",
                        "Mac",
                        "Apple Watch",
                        "AirPods",
                        "Accessories",
                        "Other"
                    ]
                )

                model = st.text_input(T["model"])
                color = st.text_input(T["color"])

            with col2:
                storage = st.text_input(T["storage"])
                price = st.number_input(
                    T["price"],
                    min_value=0.0,
                    step=1.0
                )
                quantity = st.number_input(
                    T["quantity"],
                    min_value=0,
                    step=1
                )

                reorder = st.number_input(
                    T["reorder"],
                    min_value=0,
                    value=3,
                    step=1
                )

            add_clicked = st.form_submit_button(
                T["add"],
                use_container_width=True
            )

            if add_clicked:
                if not model.strip():
                    st.error(T["required"])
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
                    st.success(T["added"])
                    st.rerun()

    # ---------------- EDIT / DELETE PRODUCT ----------------
    with tab_edit:

        if len(products) == 0:
            st.info(T["no_products"])

        else:
            product_options = {
                f"{row['model']} | {row['category']} | ID: {row['id']}":
                int(row["id"])
                for _, row in products.iterrows()
            }

            selected_label = st.selectbox(
                T["select"],
                list(product_options.keys())
            )

            selected_id = product_options[selected_label]

            selected_product = products[
                products["id"] == selected_id
            ].iloc[0]

            with st.form("edit_product_form"):

                st.subheader(T["edit_product"])

                col1, col2 = st.columns(2)

                categories = [
                    "iPhone",
                    "iPad",
                    "Mac",
                    "Apple Watch",
                    "AirPods",
                    "Accessories",
                    "Other"
                ]

                current_category = selected_product["category"]
                category_index = (
                    categories.index(current_category)
                    if current_category in categories else 0
                )

                with col1:
                    edit_category = st.selectbox(
                        T["category"],
                        categories,
                        index=category_index
                    )

                    edit_model = st.text_input(
                        T["model"],
                        value=str(selected_product["model"])
                    )

                    edit_color = st.text_input(
                        T["color"],
                        value=str(selected_product["color"])
                    )

                    edit_storage = st.text_input(
                        T["storage"],
                        value=str(selected_product["storage"])
                    )

                with col2:
                    edit_price = st.number_input(
                        T["price"],
                        min_value=0.0,
                        value=float(selected_product["price"]),
                        step=1.0
                    )

                    edit_quantity = st.number_input(
                        T["quantity"],
                        min_value=0,
                        value=int(selected_product["quantity"]),
                        step=1
                    )

                    edit_reorder = st.number_input(
                        T["reorder"],
                        min_value=0,
                        value=int(selected_product["reorder_level"]),
                        step=1
                    )

                save_clicked = st.form_submit_button(
                    T["save"],
                    use_container_width=True
                )

                if save_clicked:
                    if not edit_model.strip():
                        st.error(T["required"])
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
                        st.success(T["updated"])
                        st.rerun()

            st.divider()

            st.subheader(T["delete_product"])

            confirm = st.checkbox(T["confirm_delete"])

            if st.button(
                T["delete"],
                type="primary",
                disabled=not confirm
            ):
                delete_product(selected_id)
                st.success(T["deleted"])
                st.rerun()

# =====================================================
# 10. INVENTORY PAGE
# =====================================================
elif page == T["inventory"]:

    st.markdown(
        f"<div class='main-title'>{T['inventory']}</div>",
        unsafe_allow_html=True
    )

    products = get_products()

    if len(products) == 0:
        st.info(T["no_products"])

    else:
        categories = [T["all"]] + sorted(
            products["category"].dropna().unique().tolist()
        )

        col1, col2 = st.columns(2)

        with col1:
            selected_category = st.selectbox(
                T["filter"],
                categories
            )

        with col2:
            only_low = st.checkbox(T["low_only"])

        filtered = products.copy()

        if selected_category != T["all"]:
            filtered = filtered[
                filtered["category"] == selected_category
            ]

        if only_low:
            filtered = filtered[
                filtered["quantity"] <= filtered["reorder_level"]
            ]

        filtered["stock_value"] = (
            filtered["price"] * filtered["quantity"]
        )

        filtered["status"] = filtered.apply(
            lambda row: T["reorder_status"]
            if row["quantity"] <= row["reorder_level"]
            else T["available"],
            axis=1
        )

        display = filtered[
            [
                "category",
                "model",
                "color",
                "storage",
                "price",
                "quantity",
                "reorder_level",
                "stock_value",
                "status"
            ]
        ].copy()

        display.columns = [
            T["category"],
            T["model"],
            T["color"],
            T["storage"],
            T["price"],
            T["quantity"],
            T["reorder"],
            T["value"],
            T["status"]
        ]

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

        total_value = (
            filtered["price"] * filtered["quantity"]
        ).sum()

        st.metric(
            T["stock_value"],
            f"${total_value:,.2f}"
        )

# =====================================================
# 11. SETTINGS PAGE
# =====================================================
elif page == T["settings"]:

    st.markdown(
        f"<div class='main-title'>{T['settings']}</div>",
        unsafe_allow_html=True
    )

    st.subheader(T["change_password"])

    with st.form("change_password_form"):

        old_password = st.text_input(
            T["old_password"],
            type="password"
        )

        new_password = st.text_input(
            T["new_password"],
            type="password"
        )

        confirm_password = st.text_input(
            T["confirm_password"],
            type="password"
        )

        change_clicked = st.form_submit_button(
            T["update_password"],
            use_container_width=True
        )

        if change_clicked:

            saved_password = get_setting("password")

            if not check_password(old_password, saved_password):
                st.error(T["incorrect_old"])

            elif new_password != confirm_password:
                st.error(T["password_mismatch"])

            elif len(new_password) < 4:
                st.error(
                    "يجب أن تكون كلمة المرور 4 أحرف على الأقل"
                    if AR else
                    "Password must be at least 4 characters"
                )

            else:
                set_setting("password", hash_password(new_password))
                st.success(T["password_changed"])

    st.divider()

    st.subheader(
        "معلومات النظام" if AR else "System Information"
    )

    st.write(
        "اسم النظام: نظام إدارة المخزون"
        if AR else
        "System Name: Inventory Management System"
    )

    st.write(
        "قاعدة البيانات: SQLite"
        if AR else
        "Database: SQLite"
    )

    st.write(
        "الحفظ التلقائي: مفعل"
        if AR else
        "Auto Save: Enabled"
    )

    st.caption(
        "اسم المستخدم الافتراضي: Admin | كلمة المرور الأولية: 1234"
        if AR else
        "Default username: Admin | Initial password: 1234"
    )
