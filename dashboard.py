import streamlit as st
import psycopg2
import pandas as pd
import time
import altair as alt

# --- CONFIGURATION ---
DB_NAME = "postgres"
DB_USER = "postgres"
DB_PASS = "Your_Password_Here" # <--- UPDATE THIS
DB_HOST = "localhost"

# Page Layout
st.set_page_config(page_title="Fraud Control Center", layout="wide", page_icon="🛡️")

# Custom CSS for "Dark Mode" feel and compact tables
st.markdown("""
<style>
    [data-testid="stMetricValue"] { font-size: 24px; }
    thead tr th:first-child { display:none }
    tbody th { display:none }
</style>
""", unsafe_allow_html=True)

# --- DATABASE FUNCTION ---
def get_data():
    try:
        conn = psycopg2.connect(dbname=DB_NAME, user=DB_USER, password=DB_PASS, host=DB_HOST)
        cur = conn.cursor()
        # Get last 200 transactions
        cur.execute("SELECT * FROM fraud_alerts ORDER BY id DESC LIMIT 200")
        rows = cur.fetchall()
        colnames = [desc[0] for desc in cur.description]
        conn.close()
        
        if rows:
            return pd.DataFrame(rows, columns=colnames)
        else:
            return pd.DataFrame(columns=['id', 'tx_id', 'amount', 'status'])
    except Exception as e:
        st.error(f"DB Error: {e}")
        return pd.DataFrame()

# --- HEADER (Static - runs once) ---
st.title("🛡️ Enterprise Fraud Detection System")
st.markdown("---")

# --- THE CANVAS (The Fix) ---
# We create a SINGLE empty container. 
# Everything in the loop will be drawn INSIDE this container.
# On the next loop, Streamlit clears this container automatically.
dashboard_placeholder = st.empty()

while True:
    df = get_data()
    
    # Open the container to overwrite its contents
    with dashboard_placeholder.container():
        
        if not df.empty:
            # Metrics Calculation
            fraud_count = len(df[df['status'] == 'FRAUD'])
            safe_count = len(df[df['status'] == 'SAFE'])
            fraud_rate = (fraud_count / len(df)) * 100 if len(df) > 0 else 0
            blocked_cash = df[df['status'] == 'FRAUD']['amount'].sum()
            
            # 1. KPI ROW
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Live Traffic (Last 200)", f"{len(df)} txns", delta_color="off")
            k2.metric("Security Threat Level", f"{fraud_rate:.1f}%", delta=f"{fraud_count} Alerts", delta_color="inverse")
            k3.metric("Safe Transactions", safe_count, delta_color="normal")
            k4.metric("Total Fraud Blocked", f"${blocked_cash:,.0f}")

            st.markdown("---") # Separator

            # 2. CHARTS ROW
            c1, c2 = st.columns([2, 1]) # Left chart is wider
            
            with c1:
                st.subheader("🔴 Anomaly Detection (Live Stream)")
                # Scatter Plot
                scatter = alt.Chart(df).mark_circle(size=100).encode(
                    x=alt.X('id:Q', scale=alt.Scale(zero=False), title='Transaction Sequence'),
                    y=alt.Y('amount:Q', title='Amount ($)'),
                    color=alt.Color('status', scale={'domain': ['SAFE', 'FRAUD'], 'range': ['#00CC96', '#EF553B']}),
                    tooltip=['id', 'amount', 'status']
                ).properties(height=350)
                st.altair_chart(scatter, use_container_width=True)
            
            with c2:
                st.subheader("📊 Traffic Distribution")
                # Donut Chart
                donut = alt.Chart(df).mark_arc(innerRadius=50).encode(
                    theta=alt.Theta(field="status", aggregate="count"),
                    color=alt.Color('status', scale={'domain': ['SAFE', 'FRAUD'], 'range': ['#00CC96', '#EF553B']}),
                    tooltip=['status', 'count()']
                ).properties(height=350)
                st.altair_chart(donut, use_container_width=True)

            # 3. DATA TABLE
            st.subheader("📝 Recent Logs")
            
            # Highlight Logic
            def highlight_fraud(row):
                return ['background-color: #ffcccc' if row.status == 'FRAUD' else '' for _ in row]
            
            st.dataframe(
                df.head(10).style.apply(highlight_fraud, axis=1), 
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("Waiting for data... Ensure producer.py is running.")

    time.sleep(1) # Fast refresh