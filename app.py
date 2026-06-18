import os
import json
import requests
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
from sklearn.ensemble import IsolationForest
from generate_mock_logs import generate_logs

st.set_page_config(page_title="Log Anomaly Detector", page_icon="🔍", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}
.stApp, .stApp > header, section.main, section.main > div, .block-container {
    background:linear-gradient(135deg,#0f0c29,#1a1a4e,#0f3460) !important;
    min-height:100vh;
}
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div:first-child,
[data-testid="stSidebarContent"] {
    background: linear-gradient(180deg,#0f0c29,#1a1a4e) !important;
}
section[data-testid="stSidebar"] * { color: rgba(255,255,255,0.85) !important; }
.glass-card{background:rgba(255,255,255,0.06);border:1px solid rgba(255,255,255,0.12);border-radius:20px;padding:24px;margin-bottom:20px;backdrop-filter:blur(12px);}
.metric-glass{background:rgba(255,255,255,0.07);border:1px solid rgba(255,255,255,0.15);border-radius:16px;padding:20px;text-align:center;}
.metric-glass h4{color:rgba(255,255,255,0.6);font-size:12px;margin:0;text-transform:uppercase;letter-spacing:1px;}
.metric-glass h2{color:white;font-size:36px;font-weight:700;margin:6px 0 0;}
.metric-glass .sub{color:rgba(255,255,255,0.45);font-size:12px;margin-top:4px;}
.metric-danger h2{color:#ff6b6b!important;}
.metric-warn h2{color:#ffd43b!important;}
.metric-ok h2{color:#51cf66!important;}
.alert-bar{background:rgba(255,107,107,0.15);border-left:4px solid #ff6b6b;border-radius:8px;padding:12px 16px;margin:8px 0;color:rgba(255,255,255,0.9);font-size:14px;}
</style>
""", unsafe_allow_html=True)

LANG = {
    "en": {"title":"🔍 ML Server Log Anomaly Detector","subtitle":"Detect threats using Isolation Forest AI.",
           "contamination":"Expected Anomaly Rate","gen_btn":"⚡ Generate 1,000 Mock Logs","gen_ok":"✅ Generated!",
           "upload":"📂 Upload CSV log file","no_file":"💡 Generate or upload a log file to begin.",
           "tab_dash":"📊 Dashboard","tab_logs":"🚨 Anomaly Logs","tab_raw":"📄 Raw Data",
           "total":"Total Logs","detected":"Anomalies Detected","rate":"Anomaly Rate",
           "normal":"Normal","anomaly":"Anomaly","export_btn":"💾 Export Anomaly Report (CSV)"},
    "vi": {"title":"🔍 Phát hiện Bất thường Log bằng AI","subtitle":"Phát hiện tấn công và sự cố bằng Isolation Forest.",
           "contamination":"Tỷ lệ Bất thường Dự kiến","gen_btn":"⚡ Tạo 1.000 Dòng Log Mẫu","gen_ok":"✅ Đã tạo xong!",
           "upload":"📂 Upload file CSV log","no_file":"💡 Tạo hoặc upload file log để bắt đầu.",
           "tab_dash":"📊 Tổng quan","tab_logs":"🚨 Log Bất thường","tab_raw":"📄 Dữ liệu Gốc",
           "total":"Tổng số Log","detected":"Log Bất thường","rate":"Tỷ lệ Bất thường",
           "normal":"Bình thường","anomaly":"Bất thường","export_btn":"💾 Xuất Báo cáo CSV"},
}

with st.sidebar:
    st.markdown("### 🌐 Language / Ngôn ngữ")
    lang_choice = st.selectbox("", ["English","Tiếng Việt"], label_visibility="collapsed")
    L = LANG["vi"] if lang_choice == "Tiếng Việt" else LANG["en"]
    st.markdown("---")
    st.header("⚙️ Model Parameters")
    contamination = st.slider(L["contamination"], 0.01, 0.10, 0.03, 0.01)
    st.markdown("---")
    st.markdown("### 📁 Mock Log Generator")
    if st.button(L["gen_btn"], use_container_width=True):
        generate_logs("system_logs.csv", 1000)
        st.success(L["gen_ok"])
    st.markdown("---")
    st.markdown("### 🔔 Alert Webhook")
    webhook_url = st.text_input("Telegram/Discord Webhook URL", placeholder="https://...", type="password")
    alert_threshold = st.slider("Alert if anomaly rate >", 1.0, 20.0, 5.0, 0.5)

st.markdown(f"<h1 style='color:white'>{L['title']}</h1>", unsafe_allow_html=True)
st.markdown(f"<p style='color:rgba(255,255,255,0.6)'>{L['subtitle']}</p>", unsafe_allow_html=True)
st.markdown("---")

uploaded_file = st.file_uploader(L["upload"], type="csv")
df = None
if uploaded_file:
    df = pd.read_csv(uploaded_file)
elif os.path.exists("system_logs.csv"):
    df = pd.read_csv("system_logs.csv")
else:
    st.info(L["no_file"])

if df is None:
    st.stop()

required = ["timestamp","source","severity","response_time_ms","failure_rate","message"]
missing = [c for c in required if c not in df.columns]
if missing:
    st.error(f"❌ Missing columns: {', '.join(missing)}")
    st.stop()

X = df[["response_time_ms","failure_rate"]].copy()
model = IsolationForest(contamination=contamination, random_state=42)
df["anomaly_score"] = model.fit_predict(X)
df["class"] = np.where(df["anomaly_score"] == 1, L["normal"], L["anomaly"])

anomalies_df  = df[df["class"] == L["anomaly"]]
total_logs    = len(df)
anomaly_count = len(anomalies_df)
anomaly_rate  = (anomaly_count / total_logs) * 100

if webhook_url and anomaly_rate > alert_threshold and not anomalies_df.empty:
    sample = anomalies_df["message"].iloc[0]
    try:
        payload = {"text": f"🚨 *Anomaly Alert*\n• Detected: *{anomaly_count}* ({anomaly_rate:.2f}%)\n• Example: _{sample}_"}
        if "discord" in webhook_url:
            payload = {"content": payload["text"].replace("*","**")}
        r = requests.post(webhook_url, json=payload, timeout=5)
        st.toast("✅ Alert sent!" if r.status_code in (200,204) else "❌ Failed to send alert.")
    except Exception:
        st.toast("❌ Webhook error.")

tab1, tab2, tab3 = st.tabs([L["tab_dash"], L["tab_logs"], L["tab_raw"]])

with tab1:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"<div class='metric-glass metric-ok'><h4>{L['total']}</h4><h2>{total_logs:,}</h2><div class='sub'>Log entries</div></div>", unsafe_allow_html=True)
    with col2:
        st.markdown(f"<div class='metric-glass metric-danger'><h4>{L['detected']}</h4><h2>{anomaly_count}</h2><div class='sub'>Flagged by AI</div></div>", unsafe_allow_html=True)
    with col3:
        warn_cls = "metric-danger" if anomaly_rate > alert_threshold else "metric-warn"
        st.markdown(f"<div class='metric-glass {warn_cls}'><h4>{L['rate']}</h4><h2>{anomaly_rate:.2f}%</h2><div class='sub'>Threshold: {alert_threshold}%</div></div>", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    color_map = {L["normal"]:"#51cf66", L["anomaly"]:"#ff6b6b"}
    fig = px.scatter(df, x="response_time_ms", y="failure_rate", color="class",
                     color_discrete_map=color_map,
                     hover_data={"timestamp":True,"source":True,"severity":True,"message":True},
                     labels={"response_time_ms":"Response Time (ms)","failure_rate":"Failure Rate","class":"Status"},
                     title="🔍 Hover over red dots to see anomaly details",
                     template="plotly_dark", opacity=0.8)
    fig.update_traces(marker=dict(size=7))
    fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,0.03)", height=460)
    st.plotly_chart(fig, use_container_width=True)

    cola, colb = st.columns(2)
    with cola:
        sev = df.groupby(["severity","class"]).size().reset_index(name="count")
        fig2 = px.bar(sev, x="severity", y="count", color="class", color_discrete_map=color_map,
                      barmode="group", title="📊 Severity Breakdown", template="plotly_dark")
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,0.03)")
        st.plotly_chart(fig2, use_container_width=True)
    with colb:
        src = anomalies_df["source"].value_counts().reset_index()
        src.columns = ["source","count"]
        fig3 = px.pie(src, names="source", values="count", title="🎯 Anomalies by Source",
                      template="plotly_dark", color_discrete_sequence=px.colors.sequential.Plasma_r)
        fig3.update_layout(paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig3, use_container_width=True)

with tab2:
    st.subheader(f"🚨 {L['detected']}: {anomaly_count} entries")
    if not anomalies_df.empty:
        for _, row in anomalies_df.head(5).iterrows():
            st.markdown(f"<div class='alert-bar'>⚠️ <b>[{row['severity']}]</b> {row['source']} — {row['message']}<br><small>🕐 {row['timestamp']} | {row['response_time_ms']}ms | {row['failure_rate']:.1%}</small></div>", unsafe_allow_html=True)
        cols_show = ["timestamp","source","severity","response_time_ms","failure_rate","message"]
        st.dataframe(anomalies_df[cols_show].reset_index(drop=True), use_container_width=True, height=350)
        csv = anomalies_df[cols_show].to_csv(index=False).encode("utf-8")
        st.download_button(L["export_btn"], data=csv, file_name="anomaly_report.csv", mime="text/csv", use_container_width=True)
    else:
        st.success("✅ No anomalies detected.")

with tab3:
    st.subheader("📄 Raw Log Data (first 50 rows)")
    st.dataframe(df.head(50), use_container_width=True, height=400)
