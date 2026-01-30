

import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# ---------------- DATABASE FUNCTIONS ----------------

def init_db():
    conn = sqlite3.connect('dukan_data.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS goods (
            date TEXT,
            item_name TEXT,
            source TEXT,
            price REAL
        )
    ''')
    conn.commit()
    conn.close()

def add_data(date, item_name, source, price):
    conn = sqlite3.connect('dukan_data.db')
    c = conn.cursor()
    c.execute(
        'INSERT INTO goods VALUES (?,?,?,?)',
        (str(date), item_name, source, price)
    )
    conn.commit()
    conn.close()

def view_data():
    conn = sqlite3.connect('dukan_data.db')
    df = pd.read_sql_query("SELECT * FROM goods", conn)
    conn.close()
    return df

def search_data(keyword):
    conn = sqlite3.connect('dukan_data.db')
    query = """
        SELECT * FROM goods
        WHERE item_name LIKE ?
    """
    df = pd.read_sql_query(query, conn, params=(f"%{keyword}%",))
    conn.close()
    return df

def delete_data(date, item_name):
    conn = sqlite3.connect('dukan_data.db')
    c = conn.cursor()
    c.execute(
        "DELETE FROM goods WHERE date=? AND item_name=?",
        (date, item_name)
    )
    conn.commit()
    conn.close()

# ---------------- STREAMLIT UI ----------------

st.set_page_config(page_title="मेरी दुकान का हिसाब", layout="centered")

init_db()

st.title("🛒 मेरी दुकान - स्टॉक मैनेजर")
st.markdown("---")

# ---------------- SIDEBAR : ADD DATA ----------------

st.sidebar.header("नया सामान जोड़ें")

date_input = st.sidebar.date_input("तारीख (Date)", datetime.now())
item_name = st.sidebar.text_input("सामान का नाम (Item Name)")
source = st.sidebar.text_input("कहाँ से आया (Source/Supplier)")
price = st.sidebar.number_input(
    "कितने का है (Price)", min_value=0.0, step=10.0
)

if st.sidebar.button("सेव करें (Save)"):
    if item_name and source:
        add_data(date_input, item_name, source, price)
        st.sidebar.success("✅ सामान लिस्ट में जुड़ गया!")
    else:
        st.sidebar.error("कृपया सामान का नाम और स्रोत जरूर लिखें।")

# ---------------- VIEW DATA ----------------

st.header("📦 सामान की लिस्ट (Stock List)")

df = view_data()

if not df.empty:
    df.columns = ['तारीख', 'सामान का नाम', 'कहाँ से आया', 'कीमत (₹)']
    st.dataframe(df, use_container_width=True)

    total_value = df['कीमत (₹)'].sum()
    st.info(f"💰 दुकान में कुल सामान की वैल्यू: ₹ {total_value}")
else:
    st.write("अभी कोई डेटा नहीं है। साइडबार से नया सामान जोड़ें।")

st.markdown("---")

# ---------------- SEARCH SECTION ----------------

st.subheader("🔍 सामान खोजें (Search Product)")

search_keyword = st.text_input("सामान का नाम लिखें")

if search_keyword:
    search_df = search_data(search_keyword)

    if not search_df.empty:
        search_df.columns = ['तारीख', 'सामान का नाम', 'कहाँ से आया', 'कीमत (₹)']
        st.dataframe(search_df, use_container_width=True)
    else:
        st.warning("❌ कोई सामान नहीं मिला।")

# ---------------- DELETE SECTION ----------------

st.markdown("---")
st.subheader("🗑 सामान हटाएँ (Delete Product)")

delete_date = st.date_input("तारीख चुनें (Delete Date)")
delete_name = st.text_input("हटाने वाला सामान नाम (Item Name)")

if st.button("❌ Delete"):
    if delete_name:
        delete_data(str(delete_date), delete_name)
        st.success("✅ सामान सफलतापूर्वक हटा दिया गया!")
    else:
        st.error("कृपया सामान का नाम डालें।")
