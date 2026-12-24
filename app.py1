import sqlite3
from datetime import datetime, date, timedelta
from io import BytesIO
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="NOVA | Inventory",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

DB_PATH = "smart_inventory.db"
NAVY = "#14243A"
BLUE = "#315B86"
MUTED = "#748399"

# ----------------------------- Database ---------------------------------
def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_conn() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sku TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            category TEXT DEFAULT '',
            supplier TEXT DEFAULT '',
            purchase_price REAL NOT NULL DEFAULT 0,
            selling_price REAL NOT NULL DEFAULT 0,
            quantity INTEGER NOT NULL DEFAULT 0,
            min_quantity INTEGER NOT NULL DEFAULT 5,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            sku TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            unit_cost REAL NOT NULL,
            total REAL NOT NULL,
            profit REAL NOT NULL,
            currency TEXT NOT NULL DEFAULT 'JOD',
            created_at TEXT NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            sku TEXT NOT NULL,
            movement_type TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            note TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL
        );
        """)
        # Lightweight migrations for databases created by earlier versions.
        cols = {r["name"] for r in con.execute("PRAGMA table_info(sales)").fetchall()}
        if "unit_cost" not in cols:
            con.execute("ALTER TABLE sales ADD COLUMN unit_cost REAL NOT NULL DEFAULT 0")
        if "currency" not in cols:
            con.execute("ALTER TABLE sales ADD COLUMN currency TEXT NOT NULL DEFAULT 'JOD'")
        cols = {r["name"] for r in con.execute("PRAGMA table_info(products)").fetchall()}
        for col, definition in [
            ("supplier", "TEXT DEFAULT ''"),
            ("min_quantity", "INTEGER NOT NULL DEFAULT 5"),
            ("created_at", "TEXT"),
        ]:
            if col not in cols:
                con.execute(f"ALTER TABLE products ADD COLUMN {col} {definition}")
        con.commit()

init_db()

# ----------------------------- Language ---------------------------------
if "lang" not in st.session_state:
    st.session_state.lang = "English"

T = {
    "English": {
        "dashboard":"Dashboard", "products":"Products", "inventory":"Inventory",
        "sales":"Sales", "reports":"Reports", "settings":"Settings",
        "overview":"Business overview", "total_products":"Total products",
        "units_stock":"Units in stock", "stock_value":"Stock value",
        "sales_today":"Sales today", "low_stock":"Low stock", "out_stock":"Out of stock",
        "sales_trend":"Sales trend", "stock_status":"Stock status",
        "recent_sales":"Recent sales", "product_name":"Product name", "sku":"SKU",
        "category":"Category", "supplier":"Supplier", "cost":"Purchase price",
        "price":"Selling price", "quantity":"Quantity", "minimum":"Minimum stock",
        "actions":"Actions", "add_product":"Add product", "save":"Save",
        "update":"Update", "delete":"Delete", "search":"Search products",
        "all":"All", "movement":"Stock movement", "type":"Movement type",
        "in":"Stock in", "out":"Stock out", "adjust":"Set exact quantity",
        "note":"Note", "record":"Record movement", "new_sale":"New sale",
        "product":"Product", "units":"Units", "unit_price":"Unit selling price",
        "complete_sale":"Complete sale", "date_range":"Date range",
        "revenue":"Revenue", "profit":"Gross profit", "export":"Download CSV",
        "backup":"Download database backup", "currency":"Display currency",
        "language":"Language", "no_data":"No data to display yet.",
        "saved":"Saved successfully.", "confirm_delete":"Confirm deletion",
        "cancel":"Cancel", "edit":"Edit", "status":"Status",
        "healthy":"Healthy", "low":"Low", "out":"Out of stock",
        "inventory_value":"Inventory cost value", "quick_actions":"Quick actions",
        "welcome":"Welcome back", "subtitle":"A clear view of your stock and sales.",
        "from":"From", "to":"To", "all_categories":"All categories",
        "total_revenue":"Total revenue", "total_profit":"Total gross profit",
        "transactions":"Transactions", "no_products":"No products yet. Add your first product.",
        "insufficient":"Not enough stock available.", "required":"Please complete the required fields.",
        "product_saved":"Product saved.", "sale_saved":"Sale recorded and stock updated.",
        "movement_saved":"Stock movement recorded.", "product_deleted":"Product deleted.",
        "recent_movements":"Recent stock movements", "profit_note":"Gross profit = selling price minus recorded purchase cost.",
        "currency_note":"Currencies are displayed separately. No exchange rate is assumed.",
    },
    "العربية": {
        "dashboard":"لوحة التحكم", "products":"المنتجات", "inventory":"المخزون",
        "sales":"المبيعات", "reports":"التقارير", "settings":"الإعدادات",
        "overview":"نظرة عامة على النشاط", "total_products":"عدد المنتجات",
        "units_stock":"الوحدات في المخزون", "stock_value":"قيمة المخزون",
        "sales_today":"مبيعات اليوم", "low_stock":"مخزون منخفض", "out_stock":"نفد المخزون",
        "sales_trend":"اتجاه المبيعات", "stock_status":"حالة المخزون",
        "recent_sales":"أحدث المبيعات", "product_name":"اسم المنتج", "sku":"رمز المنتج",
        "category":"التصنيف", "supplier":"المورّد", "cost":"سعر الشراء",
        "price":"سعر البيع", "quantity":"الكمية", "minimum":"حد التنبيه",
        "actions":"الإجراءات", "add_product":"إضافة منتج", "save":"حفظ",
        "update":"تحديث", "delete":"حذف", "search":"ابحث عن منتج",
        "all":"الكل", "movement":"حركة مخزون", "type":"نوع الحركة",
        "in":"إدخال مخزون", "out":"سحب مخزون", "adjust":"تحديد الكمية النهائية",
        "note":"ملاحظة", "record":"تسجيل الحركة", "new_sale":"عملية بيع جديدة",
        "product":"المنتج", "units":"الوحدات", "unit_price":"سعر بيع الوحدة",
        "complete_sale":"إتمام البيع", "date_range":"الفترة الزمنية",
        "revenue":"الإيرادات", "profit":"إجمالي الربح", "export":"تنزيل CSV",
        "backup":"تنزيل نسخة احتياطية من قاعدة البيانات", "currency":"عملة العرض",
        "language":"اللغة", "no_data":"لا توجد بيانات للعرض حالياً.",
        "saved":"تم الحفظ بنجاح.", "confirm_delete":"تأكيد الحذف",
        "cancel":"إلغاء", "edit":"تعديل", "status":"الحالة",
        "healthy":"متوفر", "low":"منخفض", "out":"نفد المخزون",
        "inventory_value":"قيمة المخزون بالتكلفة", "quick_actions":"إجراءات سريعة",
        "welcome":"أهلاً بعودتك", "subtitle":"نظرة واضحة على المخزون والمبيعات.",
        "from":"من", "to":"إلى", "all_categories":"كل التصنيفات",
        "total_revenue":"إجمالي الإيرادات", "total_profit":"إجمالي الربح",
        "transactions":"عدد العمليات", "no_products":"لا توجد منتجات بعد. أضف أول منتج.",
        "insufficient":"الكمية المتوفرة غير كافية.", "required":"يرجى تعبئة الحقول المطلوبة.",
        "product_saved":"تم حفظ المنتج.", "sale_saved":"تم تسجيل البيع وتحديث المخزون.",
        "movement_saved":"تم تسجيل حركة المخزون.", "product_deleted":"تم حذف المنتج.",
        "recent_movements":"أحدث حركات المخزون", "profit_note":"الربح الإجمالي = سعر البيع ناقص تكلفة الشراء المسجلة.",
        "currency_note":"يتم عرض العملات بشكل منفصل دون افتراض سعر صرف.",
    }
}
lang = st.session_state.lang
def tr(key):
    return T[lang].get(key, key)

# ----------------------------- Styling ----------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Cairo:wght@400;500;600;700;800&display=swap');
:root { --navy:#14243A; --blue:#315B86; --ink:#1D2B3D; --muted:#748399; }
html, body, [class*="css"] { font-family: Inter, 'Cairo', sans-serif; }
.stApp { background: #F4F6F9; color:var(--ink); }
[data-testid="stSidebar"] { background:#14243A; }
[data-testid="stSidebar"] * { color:#F4F7FB !important; }
[data-testid="stSidebar"] .stRadio label { padding:8px 10px; border-radius:9px; }
.block-container { padding-top:2rem; padding-bottom:3rem; max-width:1500px; }
h1,h2,h3 { color:#17283E; letter-spacing:-.4px; }
.hero { background:linear-gradient(115deg,#14243A,#294A6D); padding:25px 28px; border-radius:18px; color:white; margin-bottom:20px; }
.hero h2 { color:white; margin:0 0 6px 0; font-size:25px; }
.hero p { color:#D3DDEA; margin:0; }
.kpi { background:white; border:1px solid #E8EDF3; border-radius:15px; padding:18px 19px; min-height:118px; box-shadow:0 3px 14px rgba(20,36,58,.035); }
.kpi-label { color:#77869A; font-size:13px; font-weight:600; margin-bottom:10px; }
.kpi-value { color:#17283E; font-size:25px; font-weight:800; letter-spacing:-.7px; }
.kpi-foot { color:#91A0B1; font-size:11px; margin-top:5px; }
.panel { background:white; border:1px solid #E8EDF3; border-radius:15px; padding:18px; }
div[data-testid="stForm"] { background:white; border:1px solid #E7ECF2; padding:18px; border-radius:14px; }
.stButton>button, .stDownloadButton>button { border-radius:9px; font-weight:600; min-height:42px; }
.stButton>button[kind="primary"] { background:#203B5B; border-color:#203B5B; }
[data-testid="stDataFrame"] { background:white; border-radius:12px; }
hr { border-color:#E7ECF2; }
.small-muted { color:#7C8A9D; font-size:12px; }
</style>
""", unsafe_allow_html=True)

# ----------------------------- Helpers ----------------------------------
def money(value, currency):
    return f"{value:,.2f} {currency}"

def read_df(query, params=()):
    with get_conn() as con:
        return pd.read_sql_query(query, con, params=params)

def get_products():
    return read_df("SELECT * FROM products ORDER BY name COLLATE NOCASE")

def metric(label, value, foot=""):
    st.markdown(
        f'<div class="kpi"><div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div><div class="kpi-foot">{foot}</div></div>',
        unsafe_allow_html=True
    )

def hero(title, subtitle):
    st.markdown(f'<div class="hero"><h2>{title}</h2><p>{subtitle}</p></div>', unsafe_allow_html=True)

def fmt_time(s):
    try:
        return datetime.fromisoformat(s).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return s

# ----------------------------- Sidebar ----------------------------------
with st.sidebar:
    st.markdown("## ◈ NOVA")
    st.caption("INVENTORY MANAGEMENT")
    st.divider()
    st.session_state.lang = st.selectbox(
        tr("language"), ["English", "العربية"],
        index=0 if st.session_state.lang == "English" else 1
    )
    lang = st.session_state.lang
    page_options = ["dashboard","products","inventory","sales","reports","settings"]
    page = st.radio(
        "NAVIGATION" if lang == "English" else "القائمة الرئيسية",
        page_options,
        format_func=lambda x: tr(x),
        label_visibility="visible"
    )
    st.divider()
    st.caption("LOCAL DATABASE • VERSION 2.0")
    st.caption("NOVA Inventory")

# Refresh language references after selector
lang = st.session_state.lang
products = get_products()
sales = read_df("SELECT * FROM sales ORDER BY created_at DESC")
movements = read_df("SELECT * FROM movements ORDER BY created_at DESC")

# ----------------------------- Dashboard --------------------------------
if page == "dashboard":
    hero(tr("welcome"), tr("subtitle"))
    total_products = len(products)
    units = int(products["quantity"].sum()) if not products.empty else 0
    cost_value = float((products["purchase_price"] * products["quantity"]).sum()) if not products.empty else 0
    low_count = int(((products["quantity"] <= products["min_quantity"]) & (products["quantity"] > 0)).sum()) if not products.empty else 0
    out_count = int((products["quantity"] <= 0).sum()) if not products.empty else 0
    today = date.today().isoformat()
    today_sales = sales[sales["created_at"].str[:10] == today] if not sales.empty else sales
    jod_today = float(today_sales.loc[today_sales["currency"]=="JOD","total"].sum()) if not today_sales.empty else 0
    usd_today = float(today_sales.loc[today_sales["currency"]=="USD","total"].sum()) if not today_sales.empty else 0

    c1,c2,c3,c4 = st.columns(4)
    with c1: metric(tr("total_products"), f"{total_products:,}", "SKUs")
    with c2: metric(tr("units_stock"), f"{units:,}", "Units available")
    with c3: metric(tr("stock_value"), money(cost_value,"JOD"), tr("inventory_value"))
    with c4: metric(tr("sales_today"), f"{money(jod_today,'JOD')}<br>{money(usd_today,'USD')}", "Today")

    st.write("")
    a,b = st.columns([1.25, .75])
    with a:
        st.subheader(tr("sales_trend"))
        if not sales.empty:
            trend = sales.copy()
            trend["day"] = pd.to_datetime(trend["created_at"]).dt.date.astype(str)
            trend = trend.groupby(["day","currency"], as_index=False)["total"].sum()
            fig = px.line(trend, x="day", y="total", color="currency", markers=True,
                          labels={"day":"Date","total":"Sales","currency":"Currency"})
            fig.update_layout(height=300, margin=dict(l=10,r=10,t=20,b=10),
                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                              legend_title_text="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(tr("no_data"))
    with b:
        st.subheader(tr("stock_status"))
        if not products.empty:
            status = products.copy()
            status["status"] = status.apply(
                lambda r: tr("out") if r.quantity <= 0 else (tr("low") if r.quantity <= r.min_quantity else tr("healthy")), axis=1)
            counts = status["status"].value_counts().reset_index()
            counts.columns = ["status","count"]
            fig = px.pie(counts, names="status", values="count", hole=.68)
            fig.update_layout(height=300, margin=dict(l=0,r=0,t=15,b=5),
                              paper_bgcolor="rgba(0,0,0,0)", showlegend=True)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(tr("no_data"))
    c1,c2 = st.columns(2)
    with c1:
        st.subheader(tr("low_stock"))
        if not products.empty:
            low = products[products["quantity"] <= products["min_quantity"]][["sku","name","quantity","min_quantity"]]
            st.dataframe(low, hide_index=True, use_container_width=True)
        else: st.info(tr("no_products"))
    with c2:
        st.subheader(tr("recent_sales"))
        if not sales.empty:
            view = sales.head(7)[["product_name","quantity","total","currency","created_at"]].copy()
            view["created_at"] = view["created_at"].map(fmt_time)
            st.dataframe(view, hide_index=True, use_container_width=True)
        else: st.info(tr("no_data"))

# ----------------------------- Products ---------------------------------
elif page == "products":
    hero(tr("products"), "Manage your catalog, pricing and reorder thresholds.")
    with st.expander("＋ " + tr("add_product"), expanded=False):
        with st.form("add_product_form", clear_on_submit=True):
            c1,c2 = st.columns(2)
            sku = c1.text_input(tr("sku"))
            name = c2.text_input(tr("product_name"))
            category = c1.text_input(tr("category"))
            supplier = c2.text_input(tr("supplier"))
            cost = c1.number_input(tr("cost"), min_value=0.0, step=0.5, format="%.2f")
            price = c2.number_input(tr("price"), min_value=0.0, step=0.5, format="%.2f")
            qty = c1.number_input(tr("quantity"), min_value=0, step=1)
            minimum = c2.number_input(tr("minimum"), min_value=0, step=1, value=5)
            submitted = st.form_submit_button(tr("save"), type="primary", use_container_width=True)
            if submitted:
                if not sku.strip() or not name.strip():
                    st.error(tr("required"))
                else:
                    try:
                        with get_conn() as con:
                            con.execute("""INSERT INTO products
                            (sku,name,category,supplier,purchase_price,selling_price,quantity,min_quantity,created_at)
                            VALUES (?,?,?,?,?,?,?,?,?)""",
                            (sku.strip(),name.strip(),category.strip(),supplier.strip(),cost,price,int(qty),int(minimum),datetime.now().isoformat(timespec="seconds")))
                            con.commit()
                        st.success(tr("product_saved")); st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("SKU already exists. Use a unique SKU.")
    if not products.empty:
        search = st.text_input("⌕ " + tr("search"))
        cats = sorted([x for x in products["category"].dropna().unique().tolist() if x])
        selected_cat = st.selectbox(tr("category"), [tr("all")] + cats)
        filtered = products.copy()
        if search:
            filtered = filtered[filtered.apply(lambda r: search.lower() in f"{r['name']} {r['sku']} {r['supplier']}".lower(), axis=1)]
        if selected_cat != tr("all"):
            filtered = filtered[filtered["category"] == selected_cat]
        show = filtered[["sku","name","category","supplier","purchase_price","selling_price","quantity","min_quantity"]].copy()
        show.columns = [tr("sku"),tr("product_name"),tr("category"),tr("supplier"),tr("cost"),tr("price"),tr("quantity"),tr("minimum")]
        st.dataframe(show, hide_index=True, use_container_width=True)
        st.caption(f"{len(filtered)} products")
        st.subheader(tr("edit") + " / " + tr("delete"))
        chosen = st.selectbox(tr("product"), products["id"].tolist(),
                              format_func=lambda x: f"{products.loc[products.id==x,'name'].iloc[0]} · {products.loc[products.id==x,'sku'].iloc[0]}")
        row = products[products["id"]==chosen].iloc[0]
        with st.form("edit_product_form"):
            c1,c2 = st.columns(2)
            e_sku = c1.text_input(tr("sku"), str(row.sku))
            e_name = c2.text_input(tr("product_name"), str(row["name"]))
            e_cat = c1.text_input(tr("category"), str(row.category or ""))
            e_supplier = c2.text_input(tr("supplier"), str(row.supplier or ""))
            e_cost = c1.number_input(tr("cost"), min_value=0.0, value=float(row.purchase_price), step=0.5)
            e_price = c2.number_input(tr("price"), min_value=0.0, value=float(row.selling_price), step=0.5)
            e_min = c1.number_input(tr("minimum"), min_value=0, value=int(row.min_quantity), step=1)
            save_edit = st.form_submit_button(tr("update"), type="primary")
            if save_edit:
                try:
                    with get_conn() as con:
                        con.execute("""UPDATE products SET sku=?,name=?,category=?,supplier=?,
                        purchase_price=?,selling_price=?,min_quantity=? WHERE id=?""",
                        (e_sku.strip(),e_name.strip(),e_cat.strip(),e_supplier.strip(),e_cost,e_price,e_min,chosen))
                        con.commit()
                    st.success(tr("saved")); st.rerun()
                except sqlite3.IntegrityError:
                    st.error("SKU already exists.")
        with st.expander("⚠️ " + tr("confirm_delete")):
            st.warning("Deleting a product does not erase its historical sales records.")
            if st.button(tr("delete"), type="secondary"):
                with get_conn() as con:
                    con.execute("DELETE FROM products WHERE id=?", (chosen,))
                    con.commit()
                st.success(tr("product_deleted")); st.rerun()
    else:
        st.info(tr("no_products"))

# ----------------------------- Inventory --------------------------------
elif page == "inventory":
    hero(tr("inventory"), "Track every stock-in, stock-out and quantity adjustment.")
    if products.empty:
        st.info(tr("no_products"))
    else:
        with st.form("movement_form"):
            selected = st.selectbox(tr("product"), products["id"].tolist(),
                                    format_func=lambda x: f"{products.loc[products.id==x,'name'].iloc[0]} ({products.loc[products.id==x,'quantity'].iloc[0]} available)")
            mtype = st.selectbox(tr("type"), ["in","out","adjust"], format_func=lambda x: tr(x))
            amount = st.number_input(tr("quantity"), min_value=0, step=1, value=1)
            note = st.text_input(tr("note"))
            submit_move = st.form_submit_button(tr("record"), type="primary", use_container_width=True)
            if submit_move:
                p = products[products.id==selected].iloc[0]
                new_qty = int(amount) if mtype == "adjust" else (int(p.quantity)+int(amount) if mtype=="in" else int(p.quantity)-int(amount))
                if amount <= 0:
                    st.error("Quantity must be greater than zero.")
                elif new_qty < 0:
                    st.error(tr("insufficient"))
                else:
                    delta = new_qty-int(p.quantity)
                    with get_conn() as con:
                        con.execute("UPDATE products SET quantity=? WHERE id=?", (new_qty,selected))
                        con.execute("""INSERT INTO movements(product_id,product_name,sku,movement_type,quantity,note,created_at)
                        VALUES(?,?,?,?,?,?,?)""",
                        (selected,p["name"],p.sku,tr(mtype),delta,note,datetime.now().isoformat(timespec="seconds")))
                        con.commit()
                    st.success(tr("movement_saved")); st.rerun()
    st.subheader(tr("recent_movements"))
    if not movements.empty:
        mv = movements.head(100).copy()
        mv["created_at"] = mv["created_at"].map(fmt_time)
        st.dataframe(mv[["created_at","product_name","sku","movement_type","quantity","note"]],
                     hide_index=True,use_container_width=True)
    else: st.info(tr("no_data"))

# ----------------------------- Sales ------------------------------------
elif page == "sales":
    hero(tr("sales"), "Record sales with automatic stock deduction and gross-profit tracking.")
    available = products[products["quantity"] > 0] if not products.empty else products
    if available.empty:
        st.info(tr("no_products") if products.empty else "No products currently have available stock.")
    else:
        with st.form("sale_form"):
            pid = st.selectbox(tr("product"), available["id"].tolist(),
                               format_func=lambda x: f"{available.loc[available.id==x,'name'].iloc[0]} · {available.loc[available.id==x,'quantity'].iloc[0]} available")
            p = available[available.id==pid].iloc[0]
            c1,c2 = st.columns(2)
            q = c1.number_input(tr("units"), min_value=1, max_value=int(p.quantity), value=1, step=1)
            unit_price = c2.number_input(tr("unit_price"), min_value=0.0, value=float(p.selling_price), step=0.5, format="%.2f")
            currency = st.selectbox(tr("currency"), ["JOD","USD"])
            submitted = st.form_submit_button(tr("complete_sale"), type="primary", use_container_width=True)
            if submitted:
                total = float(q)*float(unit_price)
                profit = float(q)*(float(unit_price)-float(p.purchase_price))
                now = datetime.now().isoformat(timespec="seconds")
                with get_conn() as con:
                    con.execute("UPDATE products SET quantity=quantity-? WHERE id=?", (int(q),pid))
                    con.execute("""INSERT INTO sales(product_id,product_name,sku,quantity,unit_price,unit_cost,total,profit,currency,created_at)
                    VALUES(?,?,?,?,?,?,?,?,?,?)""",
                    (pid,p["name"],p.sku,int(q),float(unit_price),float(p.purchase_price),total,profit,currency,now))
                    con.execute("""INSERT INTO movements(product_id,product_name,sku,movement_type,quantity,note,created_at)
                    VALUES(?,?,?,?,?,?,?)""",
                    (pid,p["name"],p.sku,"Sale",-int(q),"Automatic deduction from sale",now))
                    con.commit()
                st.success(tr("sale_saved")); st.rerun()
    st.subheader(tr("recent_sales"))
    if not sales.empty:
        s = sales.copy()
        s["created_at"] = s["created_at"].map(fmt_time)
        st.dataframe(s[["created_at","product_name","sku","quantity","unit_price","total","profit","currency"]],
                     hide_index=True,use_container_width=True)
    else: st.info(tr("no_data"))

# ----------------------------- Reports ----------------------------------
elif page == "reports":
    hero(tr("reports"), "Review revenue, gross profit and sales activity.")
    start_default = date.today() - timedelta(days=30)
    c1,c2 = st.columns(2)
    start = c1.date_input(tr("from"), value=start_default)
    end = c2.date_input(tr("to"), value=date.today())
    if start > end:
        st.error("Start date must be before end date.")
    else:
        filtered = sales.copy()
        if not filtered.empty:
            filtered["sale_date"] = pd.to_datetime(filtered["created_at"]).dt.date
            filtered = filtered[(filtered.sale_date >= start) & (filtered.sale_date <= end)]
        jod = filtered[filtered.currency=="JOD"] if not filtered.empty else filtered
        usd = filtered[filtered.currency=="USD"] if not filtered.empty else filtered
        a,b,c = st.columns(3)
        with a: metric(tr("total_revenue"), money(float(jod.total.sum()) if not jod.empty else 0,"JOD"))
        with b: metric(tr("total_profit"), money(float(jod.profit.sum()) if not jod.empty else 0,"JOD"))
        with c: metric(tr("transactions"), f"{len(filtered):,}")
        a,b = st.columns(2)
        with a:
            metric("USD revenue", money(float(usd.total.sum()) if not usd.empty else 0,"USD"))
        with b:
            metric("USD gross profit", money(float(usd.profit.sum()) if not usd.empty else 0,"USD"))
        st.caption(tr("profit_note"))
        if not filtered.empty:
            st.dataframe(filtered.drop(columns=["sale_date"]),hide_index=True,use_container_width=True)
            csv = filtered.to_csv(index=False).encode("utf-8-sig")
            st.download_button(tr("export"),csv,"sales_report.csv","text/csv")
        else:
            st.info(tr("no_data"))

# ----------------------------- Settings ---------------------------------
elif page == "settings":
    hero(tr("settings"), "Manage display preferences and protect your local data.")
    st.subheader(tr("language"))
    st.selectbox(tr("language"), ["English","العربية"],
                 index=0 if st.session_state.lang=="English" else 1,
                 key="settings_language",
                 on_change=lambda: setattr(st.session_state,"lang",st.session_state.settings_language))
    st.subheader(tr("backup"))
    st.write("Create a copy of your SQLite database for safekeeping.")
    try:
        with open(DB_PATH,"rb") as f:
            db_bytes = f.read()
        st.download_button(tr("backup"),db_bytes,
                           f"smart_inventory_backup_{date.today().isoformat()}.db",
                           "application/octet-stream",type="primary")
    except FileNotFoundError:
        st.warning("Database file is not available yet.")
    st.info(tr("currency_note"))
    st.caption("NOVA Inventory Management • Version 2.0")
