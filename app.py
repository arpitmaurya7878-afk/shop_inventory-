import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

# 1. डेटाबेस सेटअप (Lifetime Free SQLite Database)
# यह फंक्शन डेटाबेस से कनेक्ट करता है और टेबल बनाता है अगर वह मौजूद नहीं है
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

# डेटाबेस में डेटा डालने का फंक्शन
def add_data(date, item_name, source, price):
    conn = sqlite3.connect('dukan_data.db')
    c = conn.cursor()
    c.execute('INSERT INTO goods VALUES (?,?,?,?)', (date, item_name, source, price))
    conn.commit()
    conn.close()

# डेटा देखने का फंक्शन
def view_data():
    conn = sqlite3.connect('dukan_data.db')
    df = pd.read_sql_query("SELECT * FROM goods", conn)
    conn.close()
    return df

# --- ऐप का मुख्य इंटरफ़ेस (UI) ---

st.set_page_config(page_title="मेरी दुकान का हिसाब", layout="centered")

# डेटाबेस शुरू करें
init_db()

st.title("🛒 मेरी दुकान - स्टॉक मैनेजर")
st.markdown("---")

# डेटा एंट्री सेक्शन (Sidebar में)
st.sidebar.header("नया सामान जोड़ें")

# आपकी मांग के अनुसार इनपुट्स
date_input = st.sidebar.date_input("तारीख (Date)", datetime.now())
item_name = st.sidebar.text_input("सामान का नाम (Item Name)")
source = st.sidebar.text_input("कहाँ से आया (Source/Supplier)")
price = st.sidebar.number_input("कितने का है (Price)", min_value=0.0, step=10.0)

# सेव बटन
if st.sidebar.button("सेव करें (Save)"):
    if item_name and source:
        add_data(date_input, item_name, source, price)
        st.sidebar.success("✅ सामान लिस्ट में जुड़ गया!")
    else:
        st.sidebar.error("कृपया सामान का नाम और स्रोत जरूर लिखें।")

# डेटा दिखाने वाला सेक्शन
st.header("📦 सामान की लिस्ट (Stock List)")

# डेटाबेस से डेटा मंगाकर टेबल दिखाएं
df = view_data()

if not df.empty:
    # टेबल को अच्छे से दिखाने के लिए कॉलम के नाम बदलें
    df.columns = ['तारीख', 'सामान का नाम', 'कहाँ से आया', 'कीमत (₹)']
    st.dataframe(df, use_container_width=True)
    
    # कुल कीमत का हिसाब
    total_value = df['कीमत (₹)'].sum()
    st.info(f"💰 दुकान में कुल सामान की वैल्यू: ₹ {total_value}")
else:
    st.write("अभी कोई डेटा नहीं है। साइडबार से नया सा")
