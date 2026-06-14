import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="DustShield Compliance AI", layout="wide")

st.title("🌍 DustShield - Industrial Air Quality Compliance AI")
st.subheader("EPA | NEQS Pakistan | ISO 14001 Monitoring System")

st.markdown("""
Upload or enter CEMS + meteorological + production data to analyze emissions,
compliance risk, and dispersion behavior.
""")

# -----------------------------
# INPUT SECTION
# -----------------------------
st.sidebar.header("📥 Input Parameters")

pm = st.sidebar.number_input("PM (mg/Nm³)", value=80.0)
so2 = st.sidebar.number_input("SO2 (mg/Nm³)", value=120.0)
nox = st.sidebar.number_input("NOx (mg/Nm³)", value=150.0)
co = st.sidebar.number_input("CO (mg/Nm³)", value=30.0)

o2_ref = st.sidebar.number_input("Reference O2 (%)", value=6.0)
wind_speed = st.sidebar.number_input("Wind Speed (m/s)", value=3.0)
stability = st.sidebar.selectbox("Stability Class", ["A","B","C","D","E","F"])

throughput = st.sidebar.number_input("Production Throughput (%)", value=80.0)

# -----------------------------
# PERMIT LIMITS (example NEQS-like)
# -----------------------------
limits = {
    "PM": 150,
    "SO2": 200,
    "NOx": 200,
    "CO": 100
}

data = pd.DataFrame({
    "Pollutant": ["PM", "SO2", "NOx", "CO"],
    "Measured": [pm, so2, nox, co],
    "Limit": list(limits.values())
})

# -----------------------------
# NORMALISATION (simplified)
# -----------------------------
def normalize(value, o2):
    return value * (21 - 6) / (21 - o2)

data["Normalized"] = data["Measured"].apply(lambda x: normalize(x, o2_ref))

# -----------------------------
# WARNING LOGIC
# -----------------------------
def status(row):
    if row["Measured"] > row["Limit"]:
        return "🔴 EXCEEDANCE"
    elif row["Measured"] > 0.85 * row["Limit"]:
        return "🟠 WARNING"
    else:
        return "🟢 OK"

data["Status"] = data.apply(status, axis=1)

st.header("📊 Emissions Compliance Dashboard")
st.dataframe(data, use_container_width=True)

# -----------------------------
# SIMPLE DISPERSION MODEL (Gaussian proxy)
# -----------------------------
st.header("🌫️ Dispersion Risk Model")

distance = np.linspace(100, 5000, 100)

def gaussian_plume(Q, u, x):
    return (Q / (u * np.sqrt(x))) * np.exp(-x / 2000)

pm_plume = gaussian_plume(pm, wind_speed, distance)

fig = px.line(x=distance, y=pm_plume, labels={"x":"Distance (m)", "y":"Concentration"})
st.plotly_chart(fig, use_container_width=True)

# fence line + receptor estimate
fence_line = pm_plume[5]
receptor = pm_plume[-1]

st.metric("Fence Line Concentration", f"{fence_line:.2f} mg/Nm³")
st.metric("Nearest Receptor Estimate", f"{receptor:.2f} mg/Nm³")

# -----------------------------
# RISK ASSESSMENT
# -----------------------------
risk_score = (pm/limits["PM"] + so2/limits["SO2"] + nox/limits["NOx"]) / 3 * 100

st.header("⚠️ 4-Hour Exceedance Risk")
st.progress(int(min(risk_score, 100)))

st.write(f"Estimated Risk Score: **{risk_score:.2f}%**")

if risk_score > 60:
    st.error("High exceedance risk detected!")

    st.subheader("🚨 Recommended Actions (Priority)")
    st.markdown("""
    1. 🔻 Reduce production throughput (recommended: 60–70%)
    2. 🔄 Switch to lower-sulphur fuel
    3. 🏭 Activate scrubber / bag filter boost
    4. 📢 Notify environmental compliance officer
    """)

elif risk_score > 40:
    st.warning("Moderate risk — monitor closely")
else:
    st.success("Low risk — within safe operational range")

# -----------------------------
# DATA QUALITY CHECK
# -----------------------------
st.header("🔍 CEMS Data Quality Check")

drift_flag = abs(pm - so2) > 100  # simplified heuristic
missing_data = False

if drift_flag:
    st.warning("Possible sensor drift detected (PM vs SO2 anomaly)")

if not drift_flag and not missing_data:
    st.success("CEMS data integrity OK")

# -----------------------------
# FOOTER
# -----------------------------
st.caption("DustShield v1.0 | Environmental Compliance AI Prototype")