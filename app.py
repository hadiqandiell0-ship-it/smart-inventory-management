import streamlit as st
import json
import os

st.set_page_config(page_title="نظام إدارة المخزون", page_icon="📦", layout="wide")

DATA_FILE = "data.json"


def money(usd):
    return f"${usd:,}"


# ================= 1) CATALOG =================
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


# ================= 2) DATA (saved to file) =================
def save_data():
    data = {
        "products": st.session_state.products,
        "sales": st.session_state.sales,
        "devices": st.session_state.devices,
        "limit": st.session_state.limit,
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


if "products" not in st.session_state:
    saved = load_data()
    if saved:
        st.session_state.products = saved["products"]
        st.session_state.sales = saved["sales"]
        st.session_state.devices = saved["devices"]
        st.session_state.limit = saved["limit"]
    else:
        products = []
        for item in catalog:
            for color in item[2]:
                for option in item[3]:
                    quantity = 3 + len(products) % 10
                    # [category, model, color, storage, price, quantity]
                    products.append([item[0], item[1], color, option[0], option[1], quantity])
        st.session_state.products = products
        st.session_state.sales = []
        st.session_state.devices = []
        st.session_state.limit = 3
        save_data()
    st.session_state.logged_in = False
    st.session_state.message = ""
    st.session_state.lang = "AR"

products = st.session_state.products
sales = st.session_state.sales
devices = st.session_state.devices

# ================= 3) LANGUAGE AND DESIGN =================
language = st.radio("Language", ["AR", "EN"], horizontal=True,
                    label_visibility="collapsed", key="lang")
ar = language == "AR"
direction = "rtl" if ar else "ltr"

style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@300;400;600;700&family=Inter:wght@300;400;600;700&display=swap');
html, body, .stApp p, .stApp label, .stApp input, .stApp button, .stApp h1, .stApp h3, .stApp td, .stApp th {
    font-family: 'Inter', 'IBM Plex Sans Arabic', sans-serif; }
.block-container { max-width: 1100px; direction: DIRECTION; }
.hero { text-align: center; padding: 24px 8px; }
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
/* main menu: one scrollable row */
.st-key-menu div[role="radiogroup"] { flex-wrap: nowrap; overflow-x: auto; padding-bottom: 6px; }
.st-key-menu [data-testid="stRadioOption"] { white-space: nowrap; flex-shrink: 0; }
/* welcome */
.welcome { padding: 6px 4px 2px 4px; }
.welcome .hi { font-size: 26px; font-weight: 700; }
.welcome .sub { opacity: .65; font-size: 15px; }
/* login */
.login-box { text-align: center; padding: 40px 10px 10px 10px; }
.login-icon { font-size: 72px; }
.login-title { font-size: 32px; font-weight: 700; margin: 6px 0; }
.login-sub { opacity: .65; margin-bottom: 18px; }
@media (max-width: 640px) {
    .stApp .hero h1 { font-size: 28px; }
    .hero { padding: 12px 8px; }
}
</style>
"""
st.markdown(style.replace("DIRECTION", direction), unsafe_allow_html=True)

# ================= 4) LOGIN =================
PASSWORD = "1234"

if not st.session_state.logged_in:
    left, middle, right = st.columns([1, 1.2, 1])
    with middle:
        st.markdown(
            '<div class="login-box"><div class="login-icon">📦</div>'
            f'<div class="login-title">{"نظام إدارة المخزون" if ar else "Inventory Management System"}</div>'
            f'<div class="login-sub">{"سجّل الدخول للمتابعة" if ar else "Sign in to continue"}</div></div>',
            unsafe_allow_html=True)
        with st.form("login_form"):
            typed = st.text_input("كلمة السر" if ar else "Password", type="password",
                                  placeholder="••••")
            submitted = st.form_submit_button("دخول" if ar else "Sign in",
                                              type="primary", use_container_width=True)
        if submitted:
            if typed == PASSWORD:
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("كلمة السر غير صحيحة" if ar else "Wrong password")
    st.stop()

# welcome header
st.markdown(
    f'<div class="welcome"><div class="hi">{"مرحباً 👋" if ar else "Hello 👋"}</div>'
    f'<div class="sub">📦 {"نظام إدارة المخزون" if ar else "Inventory Management System"}</div></div>',
    unsafe_allow_html=True)

# ================= 5) MENU =================
keys = ["store", "dashboard", "products", "sales", "devices",
        "inventory", "reports", "settings"]
english = ["Home", "Dashboard", "Products", "Sales", "Devices",
           "Inventory", "Reports", "Settings"]
arabic = ["الصفحة الرئيسية", "لوحة التحكم", "المنتجات", "المبيعات", "الأجهزة",
          "المخزون", "التقارير", "الإعدادات"]
titles = arabic if ar else english
titles_map = dict(zip(keys, titles))

page = st.radio("القائمة" if ar else "Menu", keys, horizontal=True, key="menu",
                format_func=lambda k: titles_map[k], label_visibility="collapsed")
st.markdown(f'<div class="hero"><h1>{titles_map[page]}</h1></div>', unsafe_allow_html=True)

if st.session_state.message != "":
    st.success(st.session_state.message)
    st.session_state.message = ""

names = []
for p in products:
    names.append(f"{p[1]} | {p[3]} | {p[2]}")

limit = st.session_state.limit

# ---------- Restock alert (every page) ----------
restock = []
for i in range(len(products)):
    if products[i][5] <= limit:
        restock.append(f"{names[i]} ({products[i][5]})")

if len(restock) > 0:
    text = (f"⚠️ **{len(restock)} منتج وصل إلى حد إعادة الطلب**" if ar
            else f"⚠️ **{len(restock)} products reached the reorder level**")
    for item in restock[:1]:
        text += f"\n\n- {item}"
    if len(restock) > 1:
        text += "\n\n" + ("الباقي في صفحة المخزون" if ar else "See the rest in Inventory")
    st.warning(text)

# pages that need at least one product
if len(products) == 0 and page in ["sales", "devices", "inventory"]:
    st.info("أضف منتجاً أولاً من صفحة المنتجات" if ar else "Add a product first from Products")
    st.stop()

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
                  f'<p><b>{"يبدأ من" if ar else "From"} {money(lowest)}</b></p>'
                  f'<p>{"المتوفر" if ar else "In stock"}: {units}</p></div>')
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)

elif page == "dashboard":
    units = 0
    low = 0
    value = 0
    for p in products:
        units += p[5]
        value += p[4] * p[5]
        if p[5] <= limit:
            low += 1
    total = 0
    for s in sales:
        total += s[3]
    a, b, c, d = st.columns(4)
    a.metric("القطع المتوفرة" if ar else "Units in stock", units)
    b.metric("قيمة المخزون" if ar else "Inventory value", money(value))
    c.metric("مخزون منخفض" if ar else "Low stock", low)
    d.metric("المبيعات" if ar else "Sales", money(total))

elif page == "products":
    if len(products) == 0:
        st.info("لا توجد منتجات" if ar else "No products")
    else:
        selected = st.selectbox("المنتج" if ar else "Product", names)
        i = names.index(selected)
        price = st.number_input("السعر" if ar else "Price", min_value=0,
                                value=products[i][4], key=f"price{i}_{products[i][4]}")
        quantity = st.number_input("الكمية" if ar else "Quantity", min_value=0,
                                   value=products[i][5], key=f"quantity{i}_{products[i][5]}")
        c1, c2 = st.columns(2)
        if c1.button("حفظ التعديل" if ar else "Save", type="primary"):
            products[i][4] = price
            products[i][5] = quantity
            save_data()
            st.session_state.message = "تم الحفظ" if ar else "Saved"
            st.rerun()
        if c2.button("حذف المنتج" if ar else "Delete product"):
            products.pop(i)
            save_data()
            st.session_state.message = "تم الحذف" if ar else "Deleted"
            st.rerun()

    st.write("---")
    st.write("**إضافة منتج جديد**" if ar else "**Add a new product**")
    category = st.selectbox("الفئة" if ar else "Category",
                            ["iPhone", "iPad", "Mac", "Watch", "AirPods", "Accessories", "Other"])
    model = st.text_input("الموديل" if ar else "Model")
    color = st.text_input("اللون" if ar else "Color")
    storage = st.text_input("السعة" if ar else "Storage")
    new_price = st.number_input("سعر المنتج الجديد" if ar else "New price", min_value=0)
    new_qty = st.number_input("الكمية الابتدائية" if ar else "Initial quantity", min_value=0)
    if st.button("إضافة" if ar else "Add"):
        new_name = f"{model.strip()} | {storage.strip()} | {color.strip()}"
        if model.strip() == "" or new_price == 0:
            st.error("أدخل الموديل والسعر" if ar else "Enter a model and a price")
        elif new_name in names:
            st.error("المنتج موجود" if ar else "Product already exists")
        else:
            products.append([category, model.strip(), color.strip(), storage.strip(),
                             new_price, new_qty])
            save_data()
            st.session_state.message = "تمت الإضافة" if ar else "Added"
            st.rerun()

elif page == "sales":
    selected = st.selectbox("المنتج" if ar else "Product", names)
    i = names.index(selected)
    st.write(f'{"المتوفر" if ar else "Available"}: {products[i][5]} | {money(products[i][4])}')
    customer = st.text_input("اسم الزبون" if ar else "Customer name")
    amount = st.number_input("الكمية" if ar else "Quantity", min_value=1)
    discount = st.number_input("الخصم" if ar else "Discount", min_value=0)
    total = products[i][4] * amount - discount
    st.metric("المجموع" if ar else "Total", money(total))
    if st.button("إنشاء الفاتورة" if ar else "Create invoice", type="primary"):
        if amount > products[i][5]:
            st.error("المخزون لا يكفي" if ar else "Not enough stock")
        elif total < 0:
            st.error("الخصم أكبر من المجموع" if ar else "Discount is too big")
        else:
            products[i][5] -= amount
            name = customer.strip() or ("زبون مباشر" if ar else "Walk-in")
            sales.append([f"INV-{len(sales) + 1}", selected, amount, total, name])
            save_data()
            st.session_state.message = "تم البيع" if ar else "Sold"
            st.rerun()
    head = ["الفاتورة", "المنتج", "الكمية", "المجموع", "الزبون"] if ar else ["Invoice", "Product", "Qty", "Total", "Customer"]
    rows = sales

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
            save_data()
            st.session_state.message = "تم التسجيل" if ar else "Registered"
            st.rerun()
    head = ["المنتج", "التسلسلي", "IMEI", "الكفالة"] if ar else ["Product", "Serial", "IMEI", "Warranty"]
    rows = devices

elif page == "inventory":
    st.write("**إضافة كمية للمخزون**" if ar else "**Add stock**")
    stock_item = st.selectbox("المنتج" if ar else "Product", names, key="stock_item")
    stock_qty = st.number_input("الكمية المضافة" if ar else "Quantity to add",
                                min_value=1, key="stock_qty")
    if st.button("إضافة للمخزون" if ar else "Add to stock", type="primary"):
        products[names.index(stock_item)][5] += stock_qty
        save_data()
        st.session_state.message = "تمت إضافة الكمية" if ar else "Stock added"
        st.rerun()
    st.write("---")

    only_low = st.checkbox("المخزون المنخفض فقط" if ar else "Low stock only")
    head = ["المنتج", "الكمية", "السعر", "القيمة", "الحالة"] if ar else ["Product", "Qty", "Price", "Value", "Status"]
    for i in range(len(products)):
        quantity = products[i][5]
        if quantity == 0:
            status = "نفد" if ar else "Out"
        elif quantity <= limit:
            status = "منخفض" if ar else "Low"
        else:
            status = "متوفر" if ar else "OK"
        if not only_low or quantity <= limit:
            rows.append([names[i], quantity, money(products[i][4]),
                         money(products[i][4] * quantity), status])
    total_value = 0
    for p in products:
        total_value += p[4] * p[5]
    st.metric("إجمالي قيمة المخزون" if ar else "Total inventory value", money(total_value))

elif page == "reports":
    sold = 0
    for s in sales:
        sold += s[3]
    value = 0
    for p in products:
        value += p[4] * p[5]
    a, b = st.columns(2)
    a.metric("المبيعات" if ar else "Sales", money(sold))
    b.metric("قيمة المخزون" if ar else "Inventory value", money(value))
    categories = []
    for p in products:
        if p[0] not in categories:
            categories.append(p[0])
    head = ["الفئة", "القطع", "القيمة"] if ar else ["Category", "Units", "Value"]
    for category in categories:
        units = 0
        cat_value = 0
        for p in products:
            if p[0] == category:
                units += p[5]
                cat_value += p[4] * p[5]
        rows.append([category, units, money(cat_value)])

else:
    new_limit = st.number_input("حد إعادة الطلب: نبهني عندما تصبح الكمية أقل من أو تساوي" if ar
                                else "Reorder level: alert when quantity is at or below",
                                min_value=0, value=limit)
    if st.button("حفظ حد التنبيه" if ar else "Save reorder level"):
        st.session_state.limit = new_limit
        save_data()
        st.session_state.message = "تم الحفظ" if ar else "Saved"
        st.rerun()

    confirm_zero = st.checkbox("أؤكد تصفير كل الكميات" if ar else "I confirm zeroing all quantities",
                               key="confirm_zero")
    if st.button("تصفير كل الكميات" if ar else "Set all quantities to zero"):
        if confirm_zero:
            for p in products:
                p[5] = 0
            save_data()
            st.session_state.message = "تم التصفير" if ar else "Done"
            st.rerun()
        else:
            st.error("فعّل التأكيد أولاً" if ar else "Tick the confirmation first")

    if st.button("تسجيل الخروج" if ar else "Sign out"):
        st.session_state.logged_in = False
        st.rerun()

    st.write("---")
    with st.expander("ℹ️ " + ("عن التطبيق" if ar else "About the app"), expanded=False):
        if ar:
            st.markdown("""
## 1) فكرة المشروع
نظام لإدارة مخزون متجر أجهزة آبل (آيفون، آيباد، ماك، ساعات، سماعات، إكسسوارات)، مكتوب بلغة **Python** وتعمل واجهته على الويب باستخدام مكتبة **Streamlit**.

## 2) المتطلبات وكيف تحققت

| المتطلب | كيف تحقق في النظام |
|---|---|
| تسجيل المنتجات وكمياتها وأسعارها | صفحة **المنتجات**: كل منتج له فئة وموديل ولون وسعة وسعر وكمية |
| إضافة صنف | نموذج "إضافة منتج جديد" مع منع تكرار المنتج |
| تحديث صنف | تعديل السعر والكمية ثم زر "حفظ التعديل" |
| حذف صنف | زر "حذف المنتج" |
| التنبيه عند حد إعادة الطلب | رسالة تحذير تظهر في كل الصفحات عندما تصبح الكمية أقل من الحد أو تساويه، ويُضبط الحد من الإعدادات |
| حساب قيمة المخزون | القيمة = السعر × الكمية، وتظهر في لوحة التحكم والمخزون والتقارير |

**ميزات إضافية:** تسجيل دخول بكلمة سر، وفواتير بيع بخصم تنقص المخزون تلقائياً، وزيادة المخزون من صفحة المخزون، وتسجيل الأجهزة (الرقم التسلسلي وIMEI والكفالة)، وتقارير، وواجهة بلغتين AR / EN.

## 3) هيكل البيانات
كل منتج يُخزَّن **قائمة (list)** بهذا الترتيب:

`[الفئة، الموديل، اللون، السعة، السعر، الكمية]`

وكل المنتجات موجودة في قائمة كبيرة اسمها `products`، أي **قائمة من القوائم**. وبالمثل المبيعات والأجهزة.

## 4) مفاهيم بايثون المستخدمة

| المفهوم | مثال من الكود | الاستخدام |
|---|---|---|
| المكتبات `import` | `import json, os, streamlit` | الواجهة، وحفظ البيانات، وفحص الملفات |
| المتغيرات وأنواع البيانات | `limit = 3` و`ar = True` | أعداد ونصوص وقيم منطقية |
| القوائم المتداخلة | `products[i][5]` | الوصول إلى كمية منتج معين |
| القاموس `dict` | `data = {"products": ...}` | تجميع كل البيانات قبل الحفظ |
| الحلقة `for` | `for p in products:` | حساب القيم وعرض الجداول |
| الحلقات المتداخلة | موديل ← لون ← سعة | توليد كل المنتجات من الكتالوج |
| الشروط `if / elif / else` | `if amount > stock:` | التحقق من المخزون والخصم وكلمة السر وIMEI |
| الدوال `def` | `save_data()` و`load_data()` | تجنب تكرار الكود |
| الملفات | `open()` و`json.dump` | حفظ البيانات في `data.json` |
| f-strings | `f"{model} \\| {storage}"` | بناء النصوص |
| دوال النصوص | `strip()` و`upper()` و`isdigit()` | تنظيف المدخلات والتحقق منها |
| دوال القوائم | `append()` و`pop()` و`index()` | إضافة المنتج وحذفه والبحث عنه |
| التقطيع | `restock[:1]` | عرض أول تنبيه فقط |
| الشرط المختصر | `"نص" if ar else "text"` | تبديل اللغة |

## 5) طريقة عمل البرنامج
1. عند التشغيل يقرأ البرنامج الملف `data.json`. إذا لم يوجد ينشئ المنتجات من الكتالوج.
2. يعرض صفحة تسجيل الدخول.
3. بعد الدخول يظهر الترحيب والشريط العلوي ويُعرض محتوى الصفحة المختارة.
4. أي تعديل (بيع، تعديل، إضافة، حذف، زيادة مخزون) يُحفظ فوراً في `data.json`، فلا تضيع البيانات عند إغلاق البرنامج.
5. تُحفظ حالة الجلسة (الدخول، اللغة، الرسائل) في `st.session_state`.
""")
        else:
            st.markdown("""
## 1) Project idea
An inventory management system for an Apple products store (iPhone, iPad, Mac, Watch, AirPods, accessories), written in **Python**, with a web interface built using **Streamlit**.

## 2) Requirements and how they are met

| Requirement | How the system meets it |
|---|---|
| Record products, quantities and prices | **Products** page: each product has a category, model, color, storage, price and quantity |
| Add an item | "Add a new product" form, with duplicate checking |
| Update an item | Edit price and quantity, then press "Save" |
| Delete an item | "Delete product" button |
| Alert at the reorder level | A warning on every page when quantity is at or below the level, set from Settings |
| Calculate inventory value | Value = price × quantity, shown in Dashboard, Inventory and Reports |

**Extra features:** password login, sales invoices with discount that reduce stock automatically, adding stock from the Inventory page, device registration (serial, IMEI, warranty), reports, and an AR / EN interface.

## 3) Data structure
Each product is stored as a **list** in this order:

`[category, model, color, storage, price, quantity]`

All products live in one big list called `products`, so it is a **list of lists**. Sales and devices work the same way.

## 4) Python concepts used

| Concept | Example from the code | Use |
|---|---|---|
| Libraries `import` | `import json, os, streamlit` | UI, saving data, checking files |
| Variables and data types | `limit = 3` and `ar = True` | Numbers, strings, booleans |
| Nested lists | `products[i][5]` | Reach the quantity of a product |
| Dictionary `dict` | `data = {"products": ...}` | Collect all data before saving |
| `for` loop | `for p in products:` | Compute values, build tables |
| Nested loops | model → color → storage | Generate all products from the catalog |
| `if / elif / else` | `if amount > stock:` | Validate stock, discount, password, IMEI |
| Functions `def` | `save_data()` and `load_data()` | Avoid repeating code |
| Files | `open()` and `json.dump` | Save data in `data.json` |
| f-strings | `f"{model} \\| {storage}"` | Build text |
| String methods | `strip()`, `upper()`, `isdigit()` | Clean and validate input |
| List methods | `append()`, `pop()`, `index()` | Add, delete and find products |
| Slicing | `restock[:1]` | Show only the first alert |
| Conditional expression | `"text" if ar else "نص"` | Language switching |

## 5) How the program works
1. On start, the program reads `data.json`. If it does not exist, it builds the products from the catalog.
2. It shows the login page.
3. After login, the welcome header and top menu appear and the selected page is shown.
4. Every change (sale, edit, add, delete, add stock) is saved immediately to `data.json`, so data is not lost when the app closes.
5. Session state (login, language, messages) is kept in `st.session_state`.
""")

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
