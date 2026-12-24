اه import streamlit as st

st.set_page_config(page_title="نظام إدارة المخزون", page_icon="📦", layout="wide")

# ================= 1) INVENTORY =================
# Each row: [category, model, [colors], [[storage, price], ...]]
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

# ================= 2) DATA (kept while the app is open) =================
if "products" not in st.session_state:
    products = []
    # nested loops: every model x every color x every storage
    for item in catalog:
        for color in item[2]:
            for option in item[3]:
                quantity = 3 + len(products) % 10
                # [category, model, color, storage, price, quantity]
                products.append([item[0], item[1], color, option[0], option[1], quantity])
    st.session_state.products = products
    st.session_state.sales = []
    st.session_state.purchases = []
    st.session_state.devices = []
    st.session_state.customers = []
    st.session_state.suppliers = []
    st.session_state.expenses = []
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
language = st.radio("Language", ["العربية", "English"], horizontal=True,
                    label_visibility="collapsed")
ar = language == "العربية"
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
/* menu and language: small boxes side by side */
div[role="radiogroup"] { flex-wrap: wrap; gap: 8px; }
[data-testid="stRadioOption"] { margin: 0; padding: 7px 14px; border-radius: 10px;
    border: 1px solid rgba(128,128,128,.35); }
[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display: none; }
[data-testid="stRadioOption"]:has(input:checked) { background: #0071e3; border-color: #0071e3; }
[data-testid="stRadioOption"]:has(input:checked) p { color: #fff; }
</style>
"""
st.markdown(style.replace("DIRECTION", direction), unsafe_allow_html=True)
st.markdown("### 📦 " + ("نظام إدارة المخزون" if ar else "Inventory Management System"))

# ================= 4) LOGIN =================
PASSWORD = "1234"

if not st.session_state.logged_in:
    typed = st.text_input("كلمة السر" if ar else "Password", type="password")
    if st.button("دخول" if ar else "Sign in", type="primary"):
        if typed == PASSWORD:
            st.session_state.logged_in = True
            st.rerun()
        else:
            st.error("كلمة السر غير صحيحة" if ar else "Wrong password")
    st.stop()

# ================= 5) MENU =================
keys = ["store", "dashboard", "products", "sales", "purchases", "devices",
        "inventory", "customers", "suppliers", "expenses", "reports", "settings"]
english = ["Catalog", "Dashboard", "Products", "Sales", "Purchases", "Devices",
           "Inventory", "Customers", "Suppliers", "Expenses", "Reports", "Settings"]
arabic = ["الكتالوج", "لوحة التحكم", "المنتجات", "المبيعات", "المشتريات", "الأجهزة",
          "المخزون", "الزبائن", "الموردون", "المصاريف", "التقارير", "الإعدادات"]
titles = arabic if ar else english

selected_title = st.radio("القائمة" if ar else "Menu", titles, horizontal=True,
                          label_visibility="collapsed")
choice = titles.index(selected_title)
page = keys[choice]
st.markdown(f'<div class="hero"><h1>{titles[choice]}</h1></div>', unsafe_allow_html=True)

if st.session_state.message != "":
    st.success(st.session_state.message)
    st.session_state.message = ""

# Text for every product, used in the lists
names = []
for p in products:
    names.append(f"{p[1]} | {p[3]} | {p[2]}")

# ---------- Restock alert (shown on every page) ----------
if "limit" not in st.session_state:
    st.session_state.limit = 3
limit = st.session_state.limit

restock = []
for i in range(len(products)):
    if products[i][5] <= limit:
        restock.append(f"{names[i]} ({products[i][5]})")

if len(restock) > 0:
    text = (f"⚠️ **{len(restock)} منتج بحاجة إلى تجديد المخزون**" if ar
            else f"⚠️ **{len(restock)} products need restocking**")
    for item in restock[:3]:
        text += f"\n\n- {item}"
    if len(restock) > 3:
        text += "\n\n" + ("الباقي في صفحة المخزون" if ar else "See the rest in Inventory")
    st.warning(text)

# A page fills head and rows, and the table is drawn once at the end
head = []
rows = []

# ================= 6) PAGES =================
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
        cards += (f'<div class="card"><h3>{model.replace("<", "")}</h3>'
                  f'<p>{", ".join(colors).replace("<", "")}</p>'
                  f'<p><b>{"يبدأ من" if ar else "From"} ${lowest}</b></p>'
                  f'<p>{"المتوفر" if ar else "In stock"}: {units}</p></div>')
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)

elif page == "dashboard":
    units = 0
    low = 0
    for p in products:
        units += p[5]
        if p[5] <= limit:
            low += 1
    total = 0
    for s in sales:
        total += s[3]
    a, b, c = st.columns(3)
    a.metric("القطع المتوفرة" if ar else "Units in stock", units)
    b.metric("مخزون منخفض" if ar else "Low stock", low)
    c.metric("المبيعات" if ar else "Sales", f"${total}")

elif page == "products":
    selected = st.selectbox("المنتج" if ar else "Product", names)
    i = names.index(selected)
    price = st.number_input("السعر" if ar else "Price", min_value=0,
                            value=products[i][4], key=f"price{i}")
    quantity = st.number_input("الكمية" if ar else "Quantity", min_value=0,
                               value=products[i][5], key=f"quantity{i}")
    if st.button("حفظ التعديل" if ar else "Save", type="primary"):
        products[i][4] = price
        products[i][5] = quantity
        st.session_state.message = "تم الحفظ" if ar else "Saved"
        st.rerun()

    st.write("---")
    st.write("**إضافة منتج جديد**" if ar else "**Add a new product**")
    model = st.text_input("الموديل" if ar else "Model")
    color = st.text_input("اللون" if ar else "Color")
    storage = st.text_input("السعة" if ar else "Storage")
    new_price = st.number_input("سعر المنتج الجديد" if ar else "New price", min_value=0)
    if st.button("إضافة" if ar else "Add"):
        new_name = f"{model.strip()} | {storage.strip()} | {color.strip()}"
        if model.strip() == "" or new_price == 0:
            st.error("أدخل الموديل والسعر" if ar else "Enter a model and a price")
        elif new_name in names:
            st.error("المنتج موجود" if ar else "Product already exists")
        else:
            products.append(["Other", model.strip(), color.strip(), storage.strip(), new_price, 0])
            st.session_state.message = "تمت الإضافة" if ar else "Added"
            st.rerun()

elif page == "sales":
    selected = st.selectbox("المنتج" if ar else "Product", names)
    i = names.index(selected)
    st.write(f'{"المتوفر" if ar else "Available"}: {products[i][5]} | ${products[i][4]}')
    customer = st.selectbox("الزبون" if ar else "Customer",
                            ["زبون مباشر" if ar else "Walk-in"] + customers)
    amount = st.number_input("الكمية" if ar else "Quantity", min_value=1)
    discount = st.number_input("الخصم" if ar else "Discount", min_value=0)
    total = products[i][4] * amount - discount
    st.metric("المجموع" if ar else "Total", f"${total}")
    if st.button("إنشاء الفاتورة" if ar else "Create invoice", type="primary"):
        if amount > products[i][5]:
            st.error("المخزون لا يكفي" if ar else "Not enough stock")
        elif total < 0:
            st.error("الخصم أكبر من المجموع" if ar else "Discount is too big")
        else:
            products[i][5] -= amount
            sales.append([f"INV-{len(sales) + 1}", selected, amount, total, customer])
            st.session_state.message = "تم البيع" if ar else "Sold"
            st.rerun()
    head = ["الفاتورة", "المنتج", "الكمية", "المجموع", "الزبون"] if ar else ["Invoice", "Product", "Qty", "Total", "Customer"]
    rows = sales

elif page == "purchases":
    if len(suppliers) == 0:
        st.info("أضف مورداً أولاً" if ar else "Add a supplier first")
    else:
        selected = st.selectbox("المنتج" if ar else "Product", names)
        supplier = st.selectbox("المورد" if ar else "Supplier", suppliers)
        amount = st.number_input("الكمية" if ar else "Quantity", min_value=1)
        cost = st.number_input("تكلفة القطعة" if ar else "Unit cost", min_value=0)
        if st.button("تسجيل الشراء" if ar else "Record purchase", type="primary"):
            products[names.index(selected)][5] += amount
            purchases.append([supplier, selected, amount, amount * cost])
            st.session_state.message = "تم التسجيل" if ar else "Recorded"
            st.rerun()
    head = ["المورد", "المنتج", "الكمية", "المجموع"] if ar else ["Supplier", "Product", "Qty", "Total"]
    rows = purchases

elif page == "devices":
    selected = st.selectbox("المنتج" if ar else "Product", names)
    serial = st.text_input("الرقم التسلسلي" if ar else "Serial number").strip().upper()
    imei = st.text_input("IMEI").strip()
    warranty = st.text_input("انتهاء الكفالة" if ar else "Warranty expiry")
    if st.button("تسجيل الجهاز" if ar else "Register", type="primary"):
        repeated = False
        for d in devices:
            if serial != "" and serial == d[1]:
                repeated = True
            if imei != "" and imei == d[2]:
                repeated = True
        if serial == "" and imei == "":
            st.error("أدخل الرقم التسلسلي أو IMEI" if ar else "Enter serial or IMEI")
        elif imei != "" and (len(imei) != 15 or not imei.isdigit()):
            st.error("IMEI يجب أن يكون 15 رقماً" if ar else "IMEI must be 15 digits")
        elif repeated:
            st.error("الجهاز مسجل مسبقاً" if ar else "Already registered")
        else:
            devices.append([selected, serial, imei, warranty])
            st.session_state.message = "تم التسجيل" if ar else "Registered"
            st.rerun()
    head = ["المنتج", "التسلسلي", "IMEI", "الكفالة"] if ar else ["Product", "Serial", "IMEI", "Warranty"]
    rows = devices

elif page == "inventory":
    only_low = st.checkbox("المخزون المنخفض فقط" if ar else "Low stock only")
    head = ["المنتج", "الكمية", "الحالة"] if ar else ["Product", "Qty", "Status"]
    for i in range(len(products)):
        quantity = products[i][5]
        if quantity == 0:
            status = "نفد" if ar else "Out"
        elif quantity <= limit:
            status = "منخفض" if ar else "Low"
        else:
            status = "متوفر" if ar else "OK"
        if not only_low or quantity <= limit:
            rows.append([names[i], quantity, status])

elif page == "customers" or page == "suppliers":
    # the same code serves both pages
    people = customers if page == "customers" else suppliers
    name = st.text_input("الاسم" if ar else "Name", key="name_" + page)
    if st.button("إضافة" if ar else "Add", type="primary"):
        if name.strip() == "" or name.strip() in people:
            st.error("أدخل اسماً جديداً" if ar else "Enter a new name")
        else:
            people.append(name.strip())
            st.session_state.message = "تمت الإضافة" if ar else "Added"
            st.rerun()
    head = ["الاسم"] if ar else ["Name"]
    for person in people:
        rows.append([person])

elif page == "expenses":
    description = st.text_input("الوصف" if ar else "Description")
    amount = st.number_input("المبلغ" if ar else "Amount", min_value=0)
    if st.button("إضافة مصروف" if ar else "Add expense", type="primary"):
        if description.strip() == "" or amount == 0:
            st.error("أدخل الوصف والمبلغ" if ar else "Enter description and amount")
        else:
            expenses.append([description.strip(), amount])
            st.session_state.message = "تمت الإضافة" if ar else "Added"
            st.rerun()
    head = ["الوصف", "المبلغ"] if ar else ["Description", "Amount"]
    rows = expenses

elif page == "reports":
    sold = 0
    for s in sales:
        sold += s[3]
    bought = 0
    for b in purchases:
        bought += b[3]
    spent = 0
    for e in expenses:
        spent += e[1]
    a, b, c = st.columns(3)
    a.metric("المبيعات" if ar else "Sales", f"${sold}")
    b.metric("المشتريات" if ar else "Purchases", f"${bought}")
    c.metric("المصاريف" if ar else "Expenses", f"${spent}")
    categories = []
    for p in products:
        if p[0] not in categories:
            categories.append(p[0])
    head = ["الفئة", "القطع"] if ar else ["Category", "Units"]
    for category in categories:
        units = 0
        for p in products:
            if p[0] == category:
                units += p[5]
        rows.append([category, units])

else:
    new_limit = st.number_input("نبهني عندما تصبح الكمية أقل من أو تساوي" if ar
                                else "Alert me when quantity is at or below",
                                min_value=0, value=limit)
    if st.button("حفظ حد التنبيه" if ar else "Save alert level"):
        st.session_state.limit = new_limit
        st.session_state.message = "تم الحفظ" if ar else "Saved"
        st.rerun()
    if st.button("تصفير كل الكميات" if ar else "Set all quantities to zero"):
        for p in products:
            p[5] = 0
        st.session_state.message = "تم التصفير" if ar else "Done"
        st.rerun()
    if st.button("تسجيل الخروج" if ar else "Sign out"):
        st.session_state.logged_in = False
        st.rerun()

# ================= 7) DRAW THE TABLE =================
if len(rows) > 0:
    table = '<div class="wide"><table><tr>'
    for title in head:
        table += f"<th>{title}</th>"
    table += "</tr>"
    for row in rows:
        table += "<tr>"
        for value in row:
            table += f"<td>{str(value).replace('<', '')}</td>"
        table += "</tr>"
    st.markdown(table + "</table></div>", unsafe_allow_html=True)

ابعته كود مش ملف
