
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3
from datetime import datetime, date

# إعداد الصفحة
st.set_page_config(
    page_title="Smart Inventory",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# قاعدة البيانات
conn = sqlite3.connect("smart_inventory.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    purchase_price REAL DEFAULT 0,
    selling_price REAL DEFAULT 0,
    quantity INTEGER DEFAULT 0,
    min_quantity INTEGER DEFAULT 5,
    supplier TEXT,
    created_at TEXT
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    total REAL,
    cost_total REAL,
    created_at TEXT
)
""")

conn.execute("""
CREATE TABLE IF NOT EXISTS movements (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER,
    movement_type TEXT,
    quantity INTEGER,
    note TEXT,
    created_at TEXT
)
""")

conn.commit()

# إعداد اللغة
if "language" not in st.session_state:
    st.session_state.language = "ar"

# الهوية البصرية
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
}

.stApp {
    background-color: #f4f6fa;
}

[data-testid="stSidebar"] {
    background-color: #10233f;
}

[data-testid="stSidebar"] * {
    color: white !important;
}

h1, h2, h3 {
    color: #10233f;
    font-weight: 800;
}

div.stButton > button {
    background: #10233f;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 700;
}

div.stButton > button:hover {
    background: #31577f;
    color: white;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 13px;
    border: 1px solid #e7ecf2;
    box-shadow: 0 5px 18px rgba(16,35,63,.04);
}

.metric-label {
    color: #718096;
    font-size: 13px;
}

.metric-value {
    color: #10233f;
    font-size: 27px;
    font-weight: 800;
}

.hero {
    background: linear-gradient(120deg,#10233f,#31577f);
    padding: 25px;
    border-radius: 15px;
    color: white;
    margin-bottom: 25px;
}

.hero h1 {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)

# أسماء الأقسام
if st.session_state.language == "ar":
    pages = [
        "لوحة التحكم",
        "المنتجات",
        "المخزون",
        "المبيعات",
        "التقارير",
        "الإعدادات"
    ]
else:
    pages = [
        "Dashboard",
        "Products",
        "Inventory",
        "Sales",
        "Reports",
        "Settings"
    ]

# القائمة الجانبية
with st.sidebar:
    st.markdown("## ◈ SMART")
    st.markdown("### INVENTORY")
    st.caption("MANAGEMENT SYSTEM")
    st.divider()

    page = st.radio("WORKSPACE", pages)

    st.divider()

    if st.button("العربية / English"):
        st.session_state.language = (
            "en" if st.session_state.language == "ar" else "ar"
        )
        st.rerun()

    st.caption("● DATABASE CONNECTED")
    st.caption("VERSION 1.0")

# عنوان النظام
st.markdown("""
<div class="hero">
    <h1>SMART INVENTORY MANAGEMENT SYSTEM</h1>
    <p>نظام ذكي لإدارة المنتجات والمخزون والمبيعات</p>
</div>
""", unsafe_allow_html=True)

# قراءة البيانات
products = pd.read_sql_query(
    "SELECT * FROM products", conn
)

sales = pd.read_sql_query(
    "SELECT * FROM sales", conn
)

# لوحة التحكم
if page in ["لوحة التحكم", "Dashboard"]:

    st.subheader("نظرة عامة | Overview")

    total_products = len(products)

    total_units = (
        products["quantity"].sum()
        if not products.empty else 0
    )

    low_stock = (
        len(products[
            (products["quantity"] > 0) &
            (products["quantity"] <= products["min_quantity"])
        ])
        if not products.empty else 0
    )

    out_stock = (
        len(products[products["quantity"] == 0])
        if not products.empty else 0
    )

    total_sales = (
        sales["total"].sum()
        if not sales.empty else 0
    )

    total_profit = (
        (sales["total"] - sales["cost_total"]).sum()
        if not sales.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("إجمالي المنتجات", total_products),
        ("إجمالي الوحدات", total_units),
        ("مخزون منخفض", low_stock),
        ("نفد المخزون", out_stock)
    ]

    for col, (label, value) in zip(
        [c1, c2, c3, c4], metrics
    ):
        with col:
            st.markdown(
                f"""
                <div class="metric-card">
                    <div class="metric-label">{label}</div>
                    <div class="metric-value">{value:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.write("")

    c1, c2 = st.columns(2)

    with c1:
        st.markdown("### إجمالي المبيعات")
        st.metric("Sales", f"{total_sales:,.2f} JOD")

    with c2:
        st.markdown("### إجمالي الأرباح")
        st.metric("Profit", f"{total_profit:,.2f} JOD")

    if not products.empty:
        st.markdown("### توزيع المخزون حسب التصنيف")

        category_data = products.groupby(
            "category"
        )["quantity"].sum().reset_index()

        fig = px.pie(
            category_data,
            names="category",
            values="quantity",
            hole=0.55
        )

        st.plotly_chart(fig, use_container_width=True)

# المنتجات
elif page in ["المنتجات", "Products"]:

    st.subheader("إدارة المنتجات | Products")

    with st.expander("➕ إضافة منتج جديد"):

        with st.form("add_product"):

            c1, c2 = st.columns(2)

            sku = c1.text_input("SKU / رمز المنتج")
            name = c2.text_input("اسم المنتج")

            category = c1.text_input("التصنيف")
            supplier = c2.text_input("المورد")

            purchase = c1.number_input(
                "سعر الشراء JOD", min_value=0.0
            )

            selling = c2.number_input(
                "سعر البيع JOD", min_value=0.0
            )

            quantity = c1.number_input(
                "الكمية", min_value=0, step=1
            )

            minimum = c2.number_input(
                "حد التنبيه", min_value=0, value=5
            )

            submitted = st.form_submit_button(
                "حفظ المنتج"
            )

            if submitted:

                if not sku.strip() or not name.strip():
                    st.error("يرجى إدخال رمز المنتج والاسم.")

                else:
                    try:
                        conn.execute("""
                            INSERT INTO products
                            (sku,name,category,purchase_price,
                            selling_price,quantity,min_quantity,
                            supplier,created_at)
                            VALUES (?,?,?,?,?,?,?,?,?)
                        """, (
                            sku, name, category, purchase,
                            selling, quantity, minimum,
                            supplier, datetime.now().isoformat()
                        ))

                        conn.commit()

                        st.success("تمت إضافة المنتج بنجاح.")
                        st.rerun()

                    except sqlite3.IntegrityError:
                        st.error("رمز المنتج موجود مسبقاً.")

    st.markdown("### قائمة المنتجات")

    search = st.text_input("بحث عن منتج")

    if search:
        products = products[
            products["name"].str.contains(
                search, case=False, na=False
            ) |
            products["sku"].str.contains(
                search, case=False, na=False
            )
        ]

    st.dataframe(
        products,
        use_container_width=True,
        hide_index=True
    )

# المخزون
elif page in ["المخزون", "Inventory"]:

    st.subheader("إدارة المخزون | Inventory")

    if products.empty:
        st.info("أضف منتجات أولاً.")

    else:
        with st.form("stock_form"):

            product_id = st.selectbox(
                "المنتج",
                products["id"].tolist(),
                format_func=lambda x: products.loc[
                    products["id"] == x, "name"
                ].iloc[0]
            )

            movement_type = st.selectbox(
                "نوع الحركة",
                ["إضافة مخزون", "سحب مخزون"]
            )

            quantity = st.number_input(
                "الكمية", min_value=1, step=1
            )

            note = st.text_input("ملاحظات")

            submitted = st.form_submit_button(
                "تسجيل الحركة"
            )

            if submitted:

                current = int(
                    products.loc[
                        products["id"] == product_id,
                        "quantity"
                    ].iloc[0]
                )

                change = (
                    quantity if movement_type == "إضافة مخزون"
                    else -quantity
                )

                if current + change < 0:
                    st.error("الكمية غير كافية.")

                else:
                    conn.execute(
                        "UPDATE products SET quantity=? WHERE id=?",
                        (current + change, product_id)
                    )

                    conn.execute("""
                        INSERT INTO movements
                        (product_id,movement_type,quantity,note,created_at)
                        VALUES (?,?,?,?,?)
                    """, (
                        product_id, movement_type, quantity,
                        note, datetime.now().isoformat()
                    ))

                    conn.commit()
                    st.success("تم تسجيل حركة المخزون.")
                    st.rerun()

    movements = pd.read_sql_query("""
        SELECT movements.id, products.name,
        movements.movement_type, movements.quantity,
        movements.note, movements.created_at
        FROM movements
        JOIN products ON products.id = movements.product_id
        ORDER BY movements.id DESC
    """, conn)

    st.markdown("### سجل الحركات")
    st.dataframe(
        movements,
        use_container_width=True,
        hide_index=True
    )

# المبيعات
elif page in ["المبيعات", "Sales"]:

    st.subheader("إدارة المبيعات | Sales")

    available = products[products["quantity"] > 0]

    if available.empty:
        st.info("لا توجد منتجات متوفرة للبيع.")

    else:
        with st.form("sale_form"):

            product_id = st.selectbox(
                "المنتج",
                available["id"].tolist(),
                format_func=lambda x: available.loc[
                    available["id"] == x, "name"
                ].iloc[0]
            )

            product = available[
                available["id"] == product_id
            ].iloc[0]

            quantity = st.number_input(
                "الكمية المباعة",
                min_value=1,
                max_value=int(product["quantity"]),
                step=1
            )

            unit_price = st.number_input(
                "سعر البيع للوحدة",
                min_value=0.0,
                value=float(product["selling_price"]),
                step=0.5
            )

            submitted = st.form_submit_button(
                "تأكيد البيع"
            )

            if submitted:

                total = quantity * unit_price

                cost_total = (
                    quantity * float(product["purchase_price"])
                )

                conn.execute("""
                    UPDATE products
                    SET quantity = quantity - ?
                    WHERE id = ?
                """, (quantity, product_id))

                conn.execute("""
                    INSERT INTO sales
                    (product_id,quantity,unit_price,total,
                    cost_total,created_at)
                    VALUES (?,?,?,?,?,?)
                """, (
                    product_id, quantity, unit_price,
                    total, cost_total, datetime.now().isoformat()
                ))

                conn.execute("""
                    INSERT INTO movements
                    (product_id,movement_type,quantity,note,created_at)
                    VALUES (?,?,?,?,?)
                """, (
                    product_id, "بيع", quantity,
                    f"إجمالي البيع: {total}",
                    datetime.now().isoformat()
                ))

                conn.commit()

                st.success(
                    f"تم تسجيل البيع بنجاح. الإجمالي: {total:,.2f} JOD"
                )

                st.rerun()

    sales = pd.read_sql_query("""
        SELECT sales.id, products.name,
        sales.quantity, sales.unit_price,
        sales.total,
        (sales.total-sales.cost_total) AS profit,
        sales.created_at
        FROM sales
        JOIN products ON products.id=sales.product_id
        ORDER BY sales.id DESC
    """, conn)

    st.markdown("### سجل المبيعات")

    st.dataframe(
        sales,
        use_container_width=True,
        hide_index=True
    )

# التقارير
elif page in ["التقارير", "Reports"]:

    st.subheader("التقارير والتحليلات | Reports")

    if sales.empty:
        st.info("لا توجد مبيعات حتى الآن.")

    else:
        sales["created_at"] = pd.to_datetime(
            sales["created_at"]
        )

        sales["profit"] = (
            sales["total"] - sales["cost_total"]
        )

        st.metric(
            "إجمالي المبيعات",
            f"{sales['total'].sum():,.2f} JOD"
        )

        st.metric(
            "إجمالي الأرباح",
            f"{sales['profit'].sum():,.2f} JOD"
        )

        daily = sales.groupby(
            sales["created_at"].dt.date
        )["total"].sum().reset_index()

        daily.columns = ["التاريخ", "المبيعات"]

        fig = px.line(
            daily,
            x="التاريخ",
            y="المبيعات",
            markers=True,
            title="المبيعات اليومية"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.download_button(
            "تنزيل تقرير المبيعات CSV",
            data=sales.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="sales_report.csv",
            mime="text/csv"
        )

# الإعدادات
elif page in ["الإعدادات", "Settings"]:

    st.subheader("إعدادات النظام | Settings")

    st.info(
        "Smart Inventory Management System — Python Edition"
    )

    st.write("قاعدة البيانات: smart_inventory.db")
    st.write("العملة الأساسية: JOD")

    st.warning(
        "احتفظ بنسخة احتياطية من قاعدة البيانات بشكل دوري."
    )

    st.download_button(
        "تنزيل نسخة احتياطية من قاعدة البيانات",
        data=open("smart_inventory.db", "rb").read(),
        file_name="smart_inventory_backup.db",
        mime="application/octet-stream"
    )

conn.close()
