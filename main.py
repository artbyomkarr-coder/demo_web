import streamlit as st
import sqlite3

# Database setup
conn = sqlite3.connect('laptop_store.db', check_same_thread=False)
c = conn.cursor()

# USERS TABLE
c.execute('''CREATE TABLE IF NOT EXISTS users (
    fullname TEXT,
    mobile TEXT,
    email TEXT UNIQUE,
    username TEXT UNIQUE,
    password TEXT
)''')

# BOOKINGS TABLE
c.execute('''CREATE TABLE IF NOT EXISTS bookings (
    fullname TEXT,
    mobile TEXT,
    brand TEXT,
    laptop TEXT,
    price TEXT,
    address TEXT
)''')

# PAYMENTS TABLE
c.execute('DROP TABLE IF EXISTS payments')
c.execute('''CREATE TABLE payments (
    name TEXT,
    brand TEXT,
    laptop TEXT,
    amount TEXT,
    method TEXT,
    details TEXT
)''')

conn.commit()

# SESSION STATE
if 'page' not in st.session_state:
    st.session_state.page = 'login'

if 'user' not in st.session_state:
    st.session_state.user = None

# NAVIGATION
def go_to(page):
    st.session_state.page = page

# BRAND LOGOS
brand_logos = {
    'Dell': 'https://1000logos.net/wp-content/uploads/2017/03/Dell-Logo.png',
    'HP': 'https://1000logos.net/wp-content/uploads/2017/03/HP-Logo.png',
    'Acer': 'https://1000logos.net/wp-content/uploads/2017/03/Acer-Logo.png',
    'Lenovo': 'https://1000logos.net/wp-content/uploads/2017/03/Lenovo-Logo.png',
    'Asus': 'https://1000logos.net/wp-content/uploads/2017/03/Asus-Logo.png'
}

# LOGIN PAGE
if st.session_state.page == 'login':
    st.markdown("""
        <style>
        .login-box {
            background-color: #0f172a;
            padding: 30px;
            border-radius: 15px;
            width: 400px;
            margin: auto;
            box-shadow: 0px 0px 20px rgba(0,0,0,0.4);
        }
        .title {
            text-align: center;
            color: #38bdf8;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 class='title'>💻 Laptop Store Login</h1>", unsafe_allow_html=True)

    st.markdown("---")

    with st.container():
        st.subheader("Welcome Back 👋")

        username = st.text_input("👤 Username")
        password = st.text_input("🔒 Password", type="password")

        col1, col2 = st.columns(2)

        with col1:
            if st.button("Login 🚀"):
                user = c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password)).fetchone()
                if user:
                    st.session_state.user = user[0]
                    st.success("Login Successful 🎉")
                    go_to('brands')
                else:
                    st.error("Invalid Credentials ❌")

        with col2:
            if st.button("Create Account 📝"):
                go_to('signup')

    st.markdown("---")
    st.info("Secure Laptop Shopping Platform 🔐")

# SIGNUP PAGE
elif st.session_state.page == 'signup':
    st.title("📝 Signup Page")

    fullname = st.text_input("Full Name")
    mobile = st.text_input("Mobile Number")
    email = st.text_input("Email")
    username = st.text_input("Username (min 8 chars)")
    password = st.text_input("Password", type="password")
    confirm = st.text_input("Confirm Password", type="password")

    if st.button("Register"):
        if len(username) < 8:
            st.error("Username must be at least 8 characters")
        elif password != confirm:
            st.error("Passwords do not match")
        else:
            try:
                c.execute("INSERT INTO users VALUES (?,?,?,?,?)", (fullname, mobile, email, username, password))
                conn.commit()
                st.success("Account Created")
                go_to('login')
            except:
                st.error("Email or Username already exists")

    if st.button("Back"):
        go_to('login')

# BRANDS PAGE
elif st.session_state.page == 'brands':
    st.title(f"🏷️ Welcome {st.session_state.user}")

    cols = st.columns(5)
    brands = ['Dell', 'HP', 'Acer', 'Lenovo', 'Asus']

    for i, brand in enumerate(brands):
        with cols[i]:
            st.image(brand_logos[brand], width=120)
            if st.button(brand):
                st.session_state.selected_brand = brand
                go_to('dashboard')

    st.divider()

    if st.button("Logout"):
        st.session_state.user = None
        go_to('login')

# DASHBOARD PAGE
elif st.session_state.page == 'dashboard':
    brand = st.session_state.selected_brand
    st.title(f"🛍️ {brand} Laptops")

    st.image(brand_logos[brand], width=150)

    laptops = {
        'Dell': [('Dell Inspiron', '50000'), ('Dell XPS', '90000')],
        'HP': [('HP Pavilion', '55000'), ('HP Envy', '85000')],
        'Acer': [('Acer Aspire', '45000'), ('Acer Nitro', '75000')],
        'Lenovo': [('Lenovo IdeaPad', '48000'), ('Lenovo Legion', '95000')],
        'Asus': [('Asus VivoBook', '52000'), ('Asus ROG', '100000')]
    }

    for laptop, price in laptops[brand]:
        st.image("https://via.placeholder.com/200", caption=laptop)
        st.write(f"💰 Price: ₹{price}")
        if st.button(f"Book {laptop}"):
            st.session_state.laptop = laptop
            st.session_state.price = price
            go_to('booking')

    if st.button("Back"):
        go_to('brands')

# BOOKING PAGE
elif st.session_state.page == 'booking':
    st.markdown("""
        <style>
        .booking-box {
            background: linear-gradient(135deg, #0f172a, #1e293b);
            padding: 25px;
            border-radius: 18px;
            box-shadow: 0px 0px 18px rgba(0,0,0,0.4);
        }
        .heading {
            text-align: center;
            color: #38bdf8;
        }
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<h1 class='heading'>📦 Laptop Booking</h1>", unsafe_allow_html=True)

    st.markdown("---")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.subheader("🧾 Enter Your Details")
        fullname = st.text_input("👤 Full Name")
        mobile = st.text_input("📱 Mobile Number")
        address = st.text_area("🏠 Delivery Address")

        if st.button("Confirm Booking ✅"):
            c.execute("INSERT INTO bookings VALUES (?,?,?,?,?,?)",
                      (fullname, mobile, st.session_state.selected_brand, st.session_state.laptop, st.session_state.price, address))
            conn.commit()
            st.success("Booking Confirmed 🎉")
            go_to('payment')

    with col2:
        st.markdown("### 🖥️ Order Summary")
        st.info(f"Brand: {st.session_state.selected_brand}")
        st.info(f"Laptop: {st.session_state.laptop}")
        st.info(f"Price: ₹{st.session_state.price}")

        st.image("https://cdn-icons-png.flaticon.com/512/891/891462.png", width=120)

    st.markdown("---")

    if st.button("⬅ Back"):
        go_to('dashboard')

# PAYMENT PAGE
elif st.session_state.page == 'payment':
    st.title("💳 Secure Payment Gateway")

    st.info(f"Amount to Pay: ₹{st.session_state.price}")

    payment_method = st.radio(
        "Select Method",
        ["UPI Payment", "Card Payment"],
        horizontal=True
    )

    name = st.text_input("Customer Name")

    if payment_method == "UPI Payment":
        st.text_input("Enter UPI ID (example@upi)")
        st.image("https://cdn-icons-png.flaticon.com/512/2830/2830284.png", width=120)
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.text_input("Card Number")
            st.text_input("Expiry Date")
        with col2:
            st.text_input("CVV")
            st.text_input("Card Holder Name")

    if st.button("Pay Now 💰"):
        c.execute("INSERT INTO payments VALUES (?,?,?,?,?,?)",
                  (name, st.session_state.selected_brand, st.session_state.laptop, st.session_state.price, payment_method, "Saved"))
        conn.commit()

        st.success("🎉 Payment Successful")
        go_to('brands')

    if st.button("⬅ Back"):
        go_to('booking')

# BOOKING HISTORY
elif st.session_state.page == 'booking_history':
    st.title("📦 Booking History")

    data = c.execute("SELECT * FROM bookings").fetchall()

    if data:
        for row in data:
            st.write(f"👤 {row[0]} | 📱 {row[1]}")
            st.write(f"🏷️ {row[2]} | 💻 {row[3]} | ₹{row[4]}")
            st.write(f"🏠 {row[5]}")
            st.write("---------------------")
    else:
        st.info("No bookings yet")

    if st.button("Back"):
        go_to('brands')
