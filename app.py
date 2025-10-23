import streamlit as st
import pandas as pd
import requests

# --- Page Configuration ---
st.set_page_config(
    page_title="💵 Exchange Rate Calculator",
    page_icon="🪙",
    layout="wide"
)

# --- Custom Style ---
st.markdown("""
<style>
/* Background & Font */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(145deg, #0f172a, #1e293b);
    color: #e2e8f0;
    font-family: "Segoe UI", sans-serif;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e293b, #0f172a);
    color: #e2e8f0;
    border-right: 1px solid #334155;
}

/* Titles */
h1, h2, h3, h4, h5 {
    color: #f8fafc;
    font-weight: 700;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #2563eb, #6366f1);
    color: white;
    font-weight: 700;
    border-radius: 12px;
    border: none;
    padding: 0.6rem 1.5rem;
    transition: all 0.3s ease;
    box-shadow: 0 3px 8px rgba(59,130,246,0.3);
}
.stButton > button:hover {
    transform: scale(1.05);
    background: linear-gradient(90deg, #3b82f6, #818cf8);
    box-shadow: 0 4px 12px rgba(99,102,241,0.4);
}

/* DataFrame */
[data-testid="stDataFrame"] {
    background: #1e293b !important;
    color: #f1f5f9 !important;
    border-radius: 10px;
}

/* Info / Success Box */
[data-testid="stInfo"], [data-testid="stSuccess"], [data-testid="stError"] {
    border-radius: 10px;
}

/* Divider */
hr {
    border: 1px solid #475569;
}
</style>
""", unsafe_allow_html=True)

# --- Main Title ---
st.title("💵 Real-time Exchange Rate Calculator")
st.markdown("📊 ข้อมูลจาก [ExchangeRate-API](https://www.exchangerate-api.com/)")
st.markdown("---")

# --- Sidebar ---
st.sidebar.header("⚙️ การตั้งค่า")

# --- Sidebar Currency Selection ---
st.sidebar.subheader("💱 เลือกสกุลเงินหลัก")
base = st.sidebar.selectbox("🌍 Base Currency", ["USD", "THB", "EUR", "JPY", "GBP"], index=0)

# --- Get Exchange Rates ---
@st.cache_data(ttl=900)
def get_rates(base_code: str):
    url = f"https://open.er-api.com/v6/latest/{base_code}"
    r = requests.get(url, timeout=20)
    r.raise_for_status()
    data = r.json()
    if data.get("result") != "success":
        raise RuntimeError(data.get("error-type", "unknown error"))
    return data

try:
    data = get_rates(base)
    rates = data["rates"]

    st.info(f"🕒 อัปเดตล่าสุด: **{data.get('time_last_update_utc', 'N/A')}**")

    # --- Display Key Metrics ---
    col_ex1, col_ex2, col_ex3 = st.columns(3)
    if "THB" in rates and base != "THB":
        col_ex1.metric(f"🇹🇭 1 {base}", f"{rates['THB']:,.2f} THB")
    if "USD" in rates and base != "USD":
        col_ex2.metric(f"🇺🇸 1 {base}", f"{rates['USD']:,.3f} USD")
    if "EUR" in rates and base != "EUR":
        col_ex3.metric(f"🇪🇺 1 {base}", f"{rates['EUR']:,.3f} EUR")

    st.markdown("---")

    # --- Converter UI ---
    st.header("💹 ตัวคำนวณแลกเปลี่ยน")

    c1, c2, c3 = st.columns([1, 2, 2])
    with c1:
        amount = st.number_input("💰 จำนวนเงิน", min_value=0.01, value=100.0, step=1.0)

    all_ccy = sorted(rates.keys())
    with c2:
        from_ccy = st.selectbox("🔻 จากสกุลเงิน", all_ccy, index=all_ccy.index(base) if base in all_ccy else 0)
    with c3:
        to_ccy = st.selectbox("🔺 เป็นสกุลเงิน", all_ccy, index=all_ccy.index("THB") if "THB" in all_ccy else 1)

    # ปุ่มตรงกลาง
    st.markdown("<div style='text-align:center; margin-top:15px;'>", unsafe_allow_html=True)
    calc = st.button("✨ คำนวณอัตราแลกเปลี่ยน 💸")
    st.markdown("</div>", unsafe_allow_html=True)

    if calc:
        amount_in_base = amount if from_ccy == base else amount / float(rates[from_ccy])
        converted = amount_in_base * float(rates[to_ccy])
        st.success(f"### 💎 {amount:,.2f} {from_ccy}  ≈  **{converted:,.2f} {to_ccy}**")

    # --- Expandable Rates Table ---
    with st.expander("📋 ตารางอัตราแลกเปลี่ยนทั้งหมด"):
        df_rates = (
            pd.DataFrame(rates.items(), columns=["Currency", f"Rate (1 {base})"])
            .sort_values("Currency")
            .reset_index(drop=True)
        )
        st.dataframe(df_rates, use_container_width=True, height=500)

except Exception as e:
    st.error(f"❌ เกิดข้อผิดพลาดในการดึงข้อมูลอัตราแลกเปลี่ยน: {e}")

# --- Footer ---
st.markdown("---")
st.caption("🪙 พัฒนาโดยนักศึกษา | วิชา Data Visualization 💫")
