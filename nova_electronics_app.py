import sqlite3
from datetime import datetime, date, timedelta
from contextlib import contextmanager
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="NOVA Electronics", page_icon="⚡", layout="wide", initial_sidebar_state="expanded")
DB = "nova_electronics.db"

@contextmanager
def db():
    con = sqlite3.connect(DB, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys=ON")
    try:
        yield con
        con.commit()
    finally:
        con.close()

def init_db():
    with db() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS products(
          id INTEGER PRIMARY KEY, sku TEXT UNIQUE NOT NULL, brand TEXT NOT NULL, category TEXT NOT NULL,
          model TEXT NOT NULL, variant TEXT DEFAULT '', color TEXT DEFAULT '', storage TEXT DEFAULT '',
          cost REAL NOT NULL DEFAULT 0, price REAL NOT NULL DEFAULT 0, qty INTEGER NOT NULL DEFAULT 0,
          min_qty INTEGER NOT NULL DEFAULT 2, created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS devices(
          id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL, serial TEXT UNIQUE NOT NULL,
          imei TEXT DEFAULT '', status TEXT NOT NULL DEFAULT 'In stock', warranty_months INTEGER DEFAULT 12,
          warranty_start TEXT DEFAULT '', notes TEXT DEFAULT '',
          FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS customers(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT DEFAULT '', email TEXT DEFAULT '',
          address TEXT DEFAULT '', notes TEXT DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS suppliers(
          id INTEGER PRIMARY KEY, name TEXT NOT NULL, phone TEXT DEFAULT '', email TEXT DEFAULT '',
          company TEXT DEFAULT '', notes TEXT DEFAULT '', created_at TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS purchases(
          id INTEGER PRIMARY KEY, supplier_id INTEGER, reference TEXT DEFAULT '', total REAL NOT NULL,
          currency TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Received', created_at TEXT NOT NULL,
          FOREIGN KEY(supplier_id) REFERENCES suppliers(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS purchase_items(
          id INTEGER PRIMARY KEY, purchase_id INTEGER NOT NULL, product_id INTEGER NOT NULL,
          qty INTEGER NOT NULL, unit_cost REAL NOT NULL, FOREIGN KEY(purchase_id) REFERENCES purchases(id) ON DELETE CASCADE,
          FOREIGN KEY(product_id) REFERENCES products(id));
        CREATE TABLE IF NOT EXISTS sales(
          id INTEGER PRIMARY KEY, invoice_no TEXT UNIQUE NOT NULL, customer_id INTEGER,
          subtotal REAL NOT NULL, discount REAL NOT NULL DEFAULT 0, total REAL NOT NULL,
          currency TEXT NOT NULL, payment_method TEXT NOT NULL, created_at TEXT NOT NULL,
          FOREIGN KEY(customer_id) REFERENCES customers(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS sale_items(
          id INTEGER PRIMARY KEY, sale_id INTEGER NOT NULL, product_id INTEGER,
          product_name TEXT NOT NULL, sku TEXT NOT NULL, qty INTEGER NOT NULL,
          unit_price REAL NOT NULL, unit_cost REAL NOT NULL, line_total REAL NOT NULL,
          FOREIGN KEY(sale_id) REFERENCES sales(id) ON DELETE CASCADE,
          FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS movements(
          id INTEGER PRIMARY KEY, product_id INTEGER, label TEXT NOT NULL, movement TEXT NOT NULL,
          qty INTEGER NOT NULL, reference TEXT DEFAULT '', created_at TEXT NOT NULL,
          FOREIGN KEY(product_id) REFERENCES products(id) ON DELETE SET NULL);
        CREATE TABLE IF NOT EXISTS expenses(
          id INTEGER PRIMARY KEY, title TEXT NOT NULL, amount REAL NOT NULL, currency TEXT NOT NULL,
          expense_date TEXT NOT NULL, notes TEXT DEFAULT '');
        CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        """)
init_db()

# ---- Design ----
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Cairo:wght@400;500;600;700;800&display=swap');
.stApp{background:#F3F6FA;color:#17283D;font-family:Inter,Cairo,sans-serif}
[data-testid="stSidebar"]{background:#14243A}
[data-testid="stSidebar"] *{color:#F4F7FB}
.block-container{max-width:1550px;padding-top:1.7rem;padding-bottom:3rem}
.hero{background:linear-gradient(115deg,#14243A,#315B86);padding:25px 28px;border-radius:18px;color:white;margin-bottom:20px}
.hero h2{color:white;margin:0 0 5px;font-size:26px}.hero p{color:#D5E0EC;margin:0}
.kpi{background:white;border:1px solid #E6ECF3;border-radius:15px;padding:18px;min-height:116px;box-shadow:0 4px 18px #14243A08}
.klabel{font-size:12px;color:#78889B;font-weight:700}.kvalue{font-size:24px;color:#17283D;font-weight:800;margin-top:10px}
div[data-testid="stForm"]{background:white;border:1px solid #E5EBF2;padding:18px;border-radius:14px}
.stButton>button,.stDownloadButton>button{border-radius:9px;font-weight:650;min-height:40px}
hr{border-color:#E6ECF2}
</style>
""", unsafe_allow_html=True)

# ---- Language and navigation ----
if "language" not in st.session_state: st.session_state.language = "English"
if "currency" not in st.session_state: st.session_state.currency = "JOD"
LANG = {
"English":{"Dashboard":"Dashboard","Products":"Products & Devices","Sales":"Sales / POS","Purchases":"Purchases","Customers":"Customers","Suppliers":"Suppliers","Inventory":"Inventory","Warranty":"Warranty","Expenses":"Expenses","Reports":"Reports & Analytics","Settings":"Settings"},
"العربية":{"Dashboard":"لوحة التحكم","Products":"المنتجات والأجهزة","Sales":"المبيعات ونقطة البيع","Purchases":"المشتريات","Customers":"العملاء","Suppliers":"الموردون","Inventory":"المخزون","Warranty":"الضمان","Expenses":"المصروفات","Reports":"التقارير والتحليلات","Settings":"الإعدادات"}}
def tx(x): return LANG[st.session_state.language].get(x,x)
def df(q,args=()):
    with db() as c: return pd.read_sql_query(q,c,params=args)
def money(x,cur=None): return f"{float(x):,.2f} {cur or st.session_state.currency}"
def hero(title,desc): st.markdown(f'<div class="hero"><h2>{title}</h2><p>{desc}</p></div>',unsafe_allow_html=True)
def kpi(label,value): st.markdown(f'<div class="kpi"><div class="klabel">{label}</div><div class="kvalue">{value}</div></div>',unsafe_allow_html=True)
def now(): return datetime.now().isoformat(timespec="seconds")
def products(): return df("SELECT * FROM products ORDER BY brand,model")
def options(frame,label): return frame.id.tolist(), {int(r.id):label(r) for r in frame.itertuples()}

with st.sidebar:
    st.markdown("# ⚡ NOVA")
    st.caption("ELECTRONICS STORE MANAGEMENT")
    st.divider()
    st.session_state.language=st.selectbox("Language / اللغة",["English","العربية"],index=0 if st.session_state.language=="English" else 1)
    st.session_state.currency=st.selectbox("Display currency / العملة",["JOD","USD"],index=0 if st.session_state.currency=="JOD" else 1)
    pages=["Dashboard","Products","Sales","Purchases","Customers","Suppliers","Inventory","Warranty","Expenses","Reports","Settings"]
    page=st.radio("MENU",pages,format_func=tx)
    st.divider()
    st.caption("NOVA ELECTRONICS • v3.0")

p=products()
sales=df("SELECT * FROM sales ORDER BY created_at DESC")
customers=df("SELECT * FROM customers ORDER BY name")
suppliers=df("SELECT * FROM suppliers ORDER BY name")
cur=st.session_state.currency

# ---- Dashboard ----
if page=="Dashboard":
    hero("NOVA Electronics","A unified command center for your electronics store.")
    today=date.today().isoformat()
    todays=sales[sales.created_at.str[:10]==today] if not sales.empty else sales
    revenue=float(todays[todays.currency==cur].total.sum()) if not todays.empty else 0
    stock_units=int(p.qty.sum()) if not p.empty else 0
    stock_value=float((p.cost*p.qty).sum()) if not p.empty else 0
    low=int(((p.qty<=p.min_qty)&(p.qty>0)).sum()) if not p.empty else 0
    out=int((p.qty<=0).sum()) if not p.empty else 0
    a,b,c,d,e=st.columns(5)
    for col,label,value in [(a,"Products",len(p)),(b,"Units in stock",stock_units),(c,"Stock cost value",money(stock_value)),(d,"Today's sales",money(revenue)),(e,"Low / out of stock",f"{low} / {out}")]:
        with col:kpi(label,value)
    st.write("")
    left,right=st.columns([1.4,1])
    with left:
        st.subheader("Sales performance")
        if not sales.empty:
            chart=sales.copy(); chart["day"]=pd.to_datetime(chart.created_at).dt.date.astype(str)
            chart=chart.groupby(["day","currency"],as_index=False).total.sum()
            fig=px.line(chart,x="day",y="total",color="currency",markers=True)
            fig.update_layout(height=310,margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Sales activity will appear here after your first transaction.")
    with right:
        st.subheader("Inventory health")
        if not p.empty:
            x=p.copy(); x["status"]=x.apply(lambda r:"Out" if r.qty<=0 else ("Low" if r.qty<=r.min_qty else "Healthy"),axis=1)
            fig=px.pie(x,names="status",hole=.65)
            fig.update_layout(height=310,margin=dict(l=5,r=5,t=15,b=5),paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig,use_container_width=True)
        else: st.info("Add products to see inventory health.")
    st.subheader("Reorder alerts")
    if not p.empty:
        alert=p[p.qty<=p.min_qty][["brand","model","sku","qty","min_qty"]]
        st.dataframe(alert,hide_index=True,use_container_width=True)
    st.subheader("Latest invoices")
    if not sales.empty: st.dataframe(sales.head(8)[["invoice_no","total","currency","payment_method","created_at"]],hide_index=True,use_container_width=True)
    else: st.info("No invoices yet.")

# ---- Products and devices ----
elif page=="Products":
    hero("Products & Devices","Manage models, variants, serial numbers and IMEI records.")
    with st.expander("＋ Add a product model",expanded=False):
        with st.form("new_product"):
            a,b,c=st.columns(3)
            sku=a.text_input("SKU / Product code*"); brand=b.text_input("Brand*",placeholder="Apple, Samsung, Sony...")
            category=c.selectbox("Category",["Smartphone","Tablet","Laptop","Smartwatch","Audio","Accessories","Gaming","TV & Display","Other"])
            model=a.text_input("Model*"); variant=b.text_input("Variant / Edition"); color=c.text_input("Color")
            storage=a.text_input("Storage / RAM",placeholder="256GB / 8GB RAM")
            cost=b.number_input("Purchase cost",min_value=0.0,step=1.0); price=c.number_input("Selling price",min_value=0.0,step=1.0)
            qty=a.number_input("Opening quantity",min_value=0,step=1); minimum=b.number_input("Reorder threshold",min_value=0,value=2,step=1)
            add=st.form_submit_button("Save product",type="primary",use_container_width=True)
            if add:
                if not sku.strip() or not brand.strip() or not model.strip(): st.error("SKU, brand and model are required.")
                else:
                    try:
                        with db() as con:
                            con.execute("INSERT INTO products(sku,brand,category,model,variant,color,storage,cost,price,qty,min_qty,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                            (sku.strip(),brand.strip(),category,model.strip(),variant,color,storage,cost,price,int(qty),int(minimum),now()))
                            if qty: con.execute("INSERT INTO movements(product_id,label,movement,qty,reference,created_at) VALUES(last_insert_rowid(),?,?,?,?,?)",(f"{brand} {model}","Opening balance",int(qty),"Initial product setup",now()))
                        st.success("Product created."); st.rerun()
                    except sqlite3.IntegrityError: st.error("That SKU already exists.")
    if not p.empty:
        term=st.text_input("Search by brand, model, SKU, color or storage")
        f=p.copy()
        if term: f=f[f.apply(lambda r:term.lower() in " ".join(map(str,[r.brand,r.model,r.sku,r.color,r.storage])).lower(),axis=1)]
        st.dataframe(f[["sku","brand","category","model","variant","color","storage","cost","price","qty","min_qty"]],hide_index=True,use_container_width=True)
        ids,labels=options(p,lambda r:f"{r.brand} {r.model} · {r.sku}")
        chosen=st.selectbox("Select product to edit / delete",ids,format_func=lambda x:labels[x])
        row=p[p.id==chosen].iloc[0]
        with st.form("edit_product"):
            a,b,c=st.columns(3)
            brand=a.text_input("Brand",row.brand); model=b.text_input("Model",row.model); category=c.selectbox("Category",["Smartphone","Tablet","Laptop","Smartwatch","Audio","Accessories","Gaming","TV & Display","Other"],index=["Smartphone","Tablet","Laptop","Smartwatch","Audio","Accessories","Gaming","TV & Display","Other"].index(row.category) if row.category in ["Smartphone","Tablet","Laptop","Smartwatch","Audio","Accessories","Gaming","TV & Display","Other"] else 0)
            variant=a.text_input("Variant",row.variant or ""); color=b.text_input("Color",row.color or ""); storage=c.text_input("Storage / RAM",row.storage or "")
            cost=a.number_input("Purchase cost",min_value=0.0,value=float(row.cost)); price=b.number_input("Selling price",min_value=0.0,value=float(row.price)); minimum=c.number_input("Reorder threshold",min_value=0,value=int(row.min_qty))
            if st.form_submit_button("Update product",type="primary"):
                with db() as con: con.execute("UPDATE products SET brand=?,model=?,category=?,variant=?,color=?,storage=?,cost=?,price=?,min_qty=? WHERE id=?",(brand,model,category,variant,color,storage,cost,price,minimum,chosen))
                st.success("Updated."); st.rerun()
        with st.expander("Add serial number / IMEI"):
            with st.form("device_add"):
                serial=st.text_input("Serial number*"); imei=st.text_input("IMEI (if applicable)"); warranty=st.number_input("Warranty months",min_value=0,value=12); start=st.date_input("Warranty start",value=date.today()); notes=st.text_input("Notes")
                if st.form_submit_button("Register device"):
                    if not serial.strip(): st.error("Serial number is required.")
                    else:
                        try:
                            with db() as con: con.execute("INSERT INTO devices(product_id,serial,imei,warranty_months,warranty_start,notes) VALUES(?,?,?,?,?,?)",(chosen,serial.strip(),imei,warranty,start.isoformat(),notes))
                            st.success("Device registered."); st.rerun()
                        except sqlite3.IntegrityError: st.error("Serial number already exists.")
        if st.button("Delete selected product",type="secondary"):
            with db() as con: con.execute("DELETE FROM products WHERE id=?",(chosen,))
            st.warning("Product deleted. Associated device records were removed."); st.rerun()
    else: st.info("No products yet. Add your first product model.")

# ---- Customers ----
elif page=="Customers":
    hero("Customers","Customer profiles and purchase history.")
    with st.form("customer_add"):
        a,b,c=st.columns(3); name=a.text_input("Customer name*"); phone=b.text_input("Phone"); email=c.text_input("Email")
        address=a.text_input("Address"); notes=b.text_input("Notes")
        if st.form_submit_button("Add customer",type="primary"):
            if not name.strip(): st.error("Name is required.")
            else:
                with db() as con: con.execute("INSERT INTO customers(name,phone,email,address,notes,created_at) VALUES(?,?,?,?,?,?)",(name,phone,email,address,notes,now()))
                st.success("Customer added."); st.rerun()
    if not customers.empty:
        st.dataframe(customers.drop(columns=["created_at"]),hide_index=True,use_container_width=True)
        ids,labels=options(customers,lambda r:f"{r.name} · {r.phone}")
        cid=st.selectbox("Customer purchase history",ids,format_func=lambda x:labels[x])
        hist=df("SELECT s.invoice_no,s.total,s.currency,s.created_at FROM sales s WHERE s.customer_id=? ORDER BY s.created_at DESC",(cid,))
        st.dataframe(hist,hide_index=True,use_container_width=True)

# ---- Suppliers ----
elif page=="Suppliers":
    hero("Suppliers","Maintain supplier contacts for purchasing and replenishment.")
    with st.form("supplier_add"):
        a,b,c=st.columns(3); name=a.text_input("Supplier contact / name*"); company=b.text_input("Company"); phone=c.text_input("Phone")
        email=a.text_input("Email"); notes=b.text_input("Notes")
        if st.form_submit_button("Add supplier",type="primary"):
            if not name.strip(): st.error("Supplier name is required.")
            else:
                with db() as con: con.execute("INSERT INTO suppliers(name,company,phone,email,notes,created_at) VALUES(?,?,?,?,?,?)",(name,company,phone,email,notes,now()))
                st.success("Supplier added."); st.rerun()
    if not suppliers.empty: st.dataframe(suppliers.drop(columns=["created_at"]),hide_index=True,use_container_width=True)

# ---- Sales POS ----
elif page=="Sales":
    hero("Sales / POS","Create invoices, select customers and deduct stock automatically.")
    if p.empty: st.info("Add products before creating a sale.")
    else:
        in_stock=p[p.qty>0]
        if in_stock.empty: st.warning("No products currently have stock.")
        else:
            with st.form("pos_form"):
                a,b,c=st.columns(3)
                ids,labels=options(in_stock,lambda r:f"{r.brand} {r.model} ({r.sku}) — {r.qty} available")
                pid=a.selectbox("Product",ids,format_func=lambda x:labels[x])
                prod=in_stock[in_stock.id==pid].iloc[0]
                qty=b.number_input("Quantity",min_value=1,max_value=int(prod.qty),value=1)
                unit=c.number_input("Unit price",min_value=0.0,value=float(prod.price),step=1.0)
                cust_opts=[None]+customers.id.tolist()
                cust_labels={None:"Walk-in customer",**{int(r.id):r.name for r in customers.itertuples()}}
                customer=a.selectbox("Customer",cust_opts,format_func=lambda x:cust_labels[x])
                currency=b.selectbox("Currency",["JOD","USD"]); payment=c.selectbox("Payment method",["Cash","Card","Bank transfer","Wallet"])
                discount=a.number_input("Invoice discount",min_value=0.0,value=0.0,step=1.0)
                total=max(0,float(qty)*unit-discount)
                st.caption(f"Invoice total: {money(total,currency)}")
                if st.form_submit_button("Complete sale & issue invoice",type="primary",use_container_width=True):
                    if discount>float(qty)*unit: st.error("Discount cannot exceed subtotal.")
                    else:
                        invoice="NV-"+datetime.now().strftime("%y%m%d%H%M%S%f")[-15:]
                        with db() as con:
                            con.execute("INSERT INTO sales(invoice_no,customer_id,subtotal,discount,total,currency,payment_method,created_at) VALUES(?,?,?,?,?,?,?,?)",(invoice,customer,float(qty)*unit,discount,total,currency,payment,now()))
                            sid=con.execute("SELECT last_insert_rowid()").fetchone()[0]
                            con.execute("INSERT INTO sale_items(sale_id,product_id,product_name,sku,qty,unit_price,unit_cost,line_total) VALUES(?,?,?,?,?,?,?,?)",(sid,pid,f"{prod.brand} {prod.model}",prod.sku,int(qty),unit,float(prod.cost),total))
                            con.execute("UPDATE products SET qty=qty-? WHERE id=?",(int(qty),pid))
                            con.execute("INSERT INTO movements(product_id,label,movement,qty,reference,created_at) VALUES(?,?,?,?,?,?)",(pid,f"{prod.brand} {prod.model}","Sale",-int(qty),invoice,now()))
                        st.success(f"Invoice {invoice} created."); st.rerun()
    st.subheader("Invoice register")
    if not sales.empty:
        st.dataframe(sales[["invoice_no","customer_id","subtotal","discount","total","currency","payment_method","created_at"]],hide_index=True,use_container_width=True)
        inv=st.selectbox("View invoice",sales.invoice_no.tolist())
        detail=df("SELECT si.product_name,si.sku,si.qty,si.unit_price,si.line_total FROM sale_items si JOIN sales s ON s.id=si.sale_id WHERE s.invoice_no=?",(inv,))
        st.dataframe(detail,hide_index=True,use_container_width=True)
    else: st.info("No sales recorded.")

# ---- Purchases ----
elif page=="Purchases":
    hero("Purchases","Receive stock from suppliers and update product cost and quantity.")
    if p.empty: st.info("Create products before recording purchases.")
    else:
        with st.form("purchase_form"):
            a,b,c=st.columns(3)
            sup_opts=[None]+suppliers.id.tolist()
            sup_labels={None:"Select supplier (optional)",**{int(r.id):r.name for r in suppliers.itertuples()}}
            supplier=a.selectbox("Supplier",sup_opts,format_func=lambda x:sup_labels[x])
            ids,labels=options(p,lambda r:f"{r.brand} {r.model} · {r.sku}")
            pid=b.selectbox("Product",ids,format_func=lambda x:labels[x])
            qty=c.number_input("Quantity received",min_value=1,value=1)
            cost=a.number_input("Unit purchase cost",min_value=0.0,step=1.0)
            currency=b.selectbox("Currency",["JOD","USD"]); reference=c.text_input("Supplier reference")
            if st.form_submit_button("Receive purchase",type="primary",use_container_width=True):
                total=int(qty)*cost
                with db() as con:
                    con.execute("INSERT INTO purchases(supplier_id,reference,total,currency,created_at) VALUES(?,?,?,?,?)",(supplier,reference,total,currency,now()))
                    pur_id=con.execute("SELECT last_insert_rowid()").fetchone()[0]
                    con.execute("INSERT INTO purchase_items(purchase_id,product_id,qty,unit_cost) VALUES(?,?,?,?)",(pur_id,pid,int(qty),cost))
                    con.execute("UPDATE products SET qty=qty+?,cost=? WHERE id=?",(int(qty),cost,pid))
                    pr=p[p.id==pid].iloc[0]
                    con.execute("INSERT INTO movements(product_id,label,movement,qty,reference,created_at) VALUES(?,?,?,?,?,?)",(pid,f"{pr.brand} {pr.model}","Purchase",int(qty),reference,now()))
                st.success("Purchase received and inventory updated."); st.rerun()
    pur=df("SELECT p.id,p.reference,p.total,p.currency,p.created_at,s.name supplier FROM purchases p LEFT JOIN suppliers s ON s.id=p.supplier_id ORDER BY p.created_at DESC")
    if not pur.empty: st.dataframe(pur,hide_index=True,use_container_width=True)

# ---- Inventory ----
elif page=="Inventory":
    hero("Inventory control","Stock adjustments, stock movement history and serialised devices.")
    if not p.empty:
        with st.form("stock_adjust"):
            ids,labels=options(p,lambda r:f"{r.brand} {r.model} · {r.qty} in stock")
            pid=st.selectbox("Product",ids,format_func=lambda x:labels[x])
            mode=st.selectbox("Movement",["Stock in","Stock out","Set exact quantity"])
            amount=st.number_input("Units",min_value=0,value=1); ref=st.text_input("Reason / reference")
            if st.form_submit_button("Apply stock movement",type="primary"):
                pr=p[p.id==pid].iloc[0]
                new=int(amount) if mode=="Set exact quantity" else int(pr.qty)+(int(amount) if mode=="Stock in" else -int(amount))
                if amount<=0 or new<0: st.error("Enter a valid quantity. Stock cannot become negative.")
                else:
                    delta=new-int(pr.qty)
                    with db() as con:
                        con.execute("UPDATE products SET qty=? WHERE id=?",(new,pid))
                        con.execute("INSERT INTO movements(product_id,label,movement,qty,reference,created_at) VALUES(?,?,?,?,?,?)",(pid,f"{pr.brand} {pr.model}",mode,delta,ref,now()))
                    st.success("Stock updated."); st.rerun()
    mv=df("SELECT * FROM movements ORDER BY created_at DESC LIMIT 250")
    if not mv.empty: st.subheader("Movement history"); st.dataframe(mv,hide_index=True,use_container_width=True)
    dev=df("SELECT d.serial,d.imei,d.status,d.warranty_months,d.warranty_start,p.brand,p.model,p.sku FROM devices d JOIN products p ON p.id=d.product_id ORDER BY d.id DESC")
    if not dev.empty: st.subheader("Registered serial numbers"); st.dataframe(dev,hide_index=True,use_container_width=True)

# ---- Warranty ----
elif page=="Warranty":
    hero("Warranty center","Track device serial numbers, IMEI and warranty periods.")
    devices=df("""SELECT d.*,p.brand,p.model,p.sku FROM devices d JOIN products p ON p.id=d.product_id ORDER BY d.id DESC""")
    if not devices.empty:
        devices["warranty_end"]=devices.apply(lambda r:(pd.to_datetime(r.warranty_start)+pd.DateOffset(months=int(r.warranty_months))).date().isoformat() if r.warranty_start else "",axis=1)
        st.dataframe(devices[["serial","imei","brand","model","status","warranty_start","warranty_end","notes"]],hide_index=True,use_container_width=True)
        serial=st.selectbox("Update device status",devices.serial.tolist())
        status=st.selectbox("Status",["In stock","Sold","Returned","Under repair","Claimed"])
        if st.button("Update status"):
            with db() as con: con.execute("UPDATE devices SET status=? WHERE serial=?",(status,serial))
            st.success("Device status updated."); st.rerun()
    else: st.info("Register device serial numbers from Products & Devices.")

# ---- Expenses ----
elif page=="Expenses":
    hero("Operating expenses","Record store expenses to support net-profit reporting.")
    with st.form("expense_form"):
        a,b,c=st.columns(3); title=a.text_input("Expense title*"); amount=b.number_input("Amount",min_value=0.0,step=1.0)
        currency=c.selectbox("Currency",["JOD","USD"]); exp_date=a.date_input("Expense date",value=date.today()); notes=b.text_input("Notes")
        if st.form_submit_button("Save expense",type="primary"):
            if not title.strip() or amount<=0: st.error("Enter a title and amount above zero.")
            else:
                with db() as con: con.execute("INSERT INTO expenses(title,amount,currency,expense_date,notes) VALUES(?,?,?,?,?)",(title,amount,currency,exp_date.isoformat(),notes))
                st.success("Expense saved."); st.rerun()
    ex=df("SELECT * FROM expenses ORDER BY expense_date DESC")
    if not ex.empty: st.dataframe(ex,hide_index=True,use_container_width=True)

# ---- Reports ----
elif page=="Reports":
    hero("Reports & Analytics","Analyze sales, product performance, inventory and operating expenses.")
    start=st.date_input("From",value=date.today()-timedelta(days=30)); end=st.date_input("To",value=date.today())
    if start>end: st.error("Start date must not be after end date.")
    else:
        s=df("SELECT s.*,si.product_name,si.sku,si.qty,si.unit_cost,si.unit_price FROM sales s JOIN sale_items si ON si.sale_id=s.id")
        if not s.empty:
            s["day"]=pd.to_datetime(s.created_at).dt.date
            s=s[(s.day>=start)&(s.day<=end)]
            s["gross_profit"]=s.apply(lambda r:r.qty*(r.unit_price-r.unit_cost)-r.discount,axis=1)
        exp=df("SELECT * FROM expenses WHERE expense_date BETWEEN ? AND ?",(start.isoformat(),end.isoformat()))
        for currency in ["JOD","USD"]:
            part=s[s.currency==currency] if not s.empty else s
            expense=exp[exp.currency==currency].amount.sum() if not exp.empty else 0
            rev=part.total.sum() if not part.empty else 0
            gp=part.gross_profit.sum() if not part.empty else 0
            a,b,c,d=st.columns(4)
            with a:kpi(f"{currency} revenue",money(rev,currency))
            with b:kpi(f"{currency} gross profit",money(gp,currency))
            with c:kpi(f"{currency} expenses",money(expense,currency))
            with d:kpi(f"{currency} estimated net",money(gp-expense,currency))
        if not s.empty:
            st.subheader("Sales detail")
            st.dataframe(s.drop(columns=["day","gross_profit"]),hide_index=True,use_container_width=True)
            st.download_button("Download sales CSV",s.to_csv(index=False).encode("utf-8-sig"),"nova_sales_report.csv","text/csv")
        else: st.info("No sales in the selected date range.")
        if not p.empty:
            st.subheader("Inventory valuation")
            inv=p[["brand","model","sku","qty","cost","price"]].copy()
            inv["cost_value"]=inv.qty*inv.cost; inv["retail_value"]=inv.qty*inv.price
            st.dataframe(inv,hide_index=True,use_container_width=True)
            st.download_button("Download inventory CSV",inv.to_csv(index=False).encode("utf-8-sig"),"nova_inventory.csv","text/csv")

# ---- Settings ----
elif page=="Settings":
    hero("Settings & data protection","Manage store details and create backups.")
    with st.form("store_settings"):
        store=st.text_input("Store name",value="NOVA Electronics")
        phone=st.text_input("Store phone")
        address=st.text_input("Store address")
        if st.form_submit_button("Save store profile",type="primary"):
            with db() as con:
                for key,value in [("store_name",store),("store_phone",phone),("store_address",address)]:
                    con.execute("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,value))
            st.success("Store profile saved.")
    st.subheader("Database backup")
    try:
        with open(DB,"rb") as f: backup=f.read()
        st.download_button("Download full database backup",backup,f"nova_backup_{date.today().isoformat()}.db","application/octet-stream")
    except FileNotFoundError: st.info("Database will be available after initialization.")
    st.warning("Keep regular backups. This first release uses a local SQLite database file managed by the hosting environment.")
    st.caption("NOVA Electronics • Python / Streamlit / SQLite")
