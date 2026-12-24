import io
import os
import pandas as pd
import plotly.express as px
import streamlit as st
from src.analyzer import analyze_rfp, analyze_status_notes

st.set_page_config(page_title="Enterprise RFP & Delivery Copilot", layout="wide")
st.title("Enterprise Cloud RFP & Delivery Copilot")
st.caption("Unified AI Portfolio: Bid Management • Project Management • Product Management • Solution Architecture")

# Sidebar Configuration
with st.sidebar:
    st.header("AI Routing & Privacy")
    mode = st.radio("Execution Mode", ["Cloud (Gemini API)", "Local Private (Gemma)"])
    api_key = st.text_input("Gemini API Key (Cloud Mode)", type="password", value=os.getenv("GEMINI_API_KEY", ""))
    local_model = st.text_input("Ollama Model Name (Local Mode)", value="gemma3:4b")
    st.info("Local Mode keeps 100% of NDA/GDPR RFP data on-premise ($0 API cost).")

if "runs" not in st.session_state:
    st.session_state.runs = []
if "latest_risks" not in st.session_state:
    st.session_state.latest_risks = []

tab1, tab2, tab3, tab4 = st.tabs([
    "1. RFP Risk Auditor (PM / Bid)",
    "2. Cloud vs Local Benchmark (SA)",
    "3. Go/No-Go & Margin Simulator (Bid)",
    "4. Automated RAID & PMO Health (PMO)"
])

# ---------------- TAB 1: RFP RISK AUDITOR ----------------
with tab1:
    st.subheader("Automated RFP Clause & Trap Auditor")
    col_u1, col_u2 = st.columns([2, 1])
    with col_u1:
        uploaded = st.file_uploader("Upload Enterprise RFP (PDF)", type=["pdf"])
    with col_u2:
        use_sample = st.checkbox("Use built-in 10-page EU Healthcare RFP", value=True)

    if st.button("Run AI Risk Audit", type="primary"):
        if mode == "Cloud (Gemini API)" and not api_key:
            st.error("Please paste your Gemini API Key in the left sidebar (or switch to Local Private Mode).")
        else:
            pdf_bytes = uploaded.read() if uploaded else open("data/synthetic_rfps/EU_Healthcare_Cloud_RFP.pdf", "rb").read()
            with st.spinner(f"Auditing RFP using {mode}..."):
                try:
                    result = analyze_rfp(pdf_bytes, mode, api_key, local_model)
                    st.session_state.latest_risks = result["risks"]
                    st.session_state.runs.append({
                        "Mode": result["mode"],
                        "Risks Found": len(result["risks"]),
                        "Verified Citations": sum(1 for r in result["risks"] if r["citation_status"] == "Verified"),
                        "Latency (sec)": result["latency_sec"],
                        "Est. Cost / 1,000 RFPs ($)": round(result["est_cost_usd"] * 1000, 2),
                        "Data Privacy": "External TLS API" if "Cloud" in result["mode"] else "100% On-Premise"
                    })
                    st.success(f"Audit complete in {result['latency_sec']}s — found {len(result['risks'])} risks.")
                except Exception as e:
                    st.error(f"Error: {e}")

    if st.session_state.latest_risks:
        df_risks = pd.DataFrame(st.session_state.latest_risks)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Risks", len(df_risks))
        c2.metric("High Severity", int((df_risks["severity"] == "High").sum()))
        verified_pct = round((df_risks["citation_status"] == "Verified").mean() * 100, 1)
        c3.metric("Citation Accuracy", f"{verified_pct}%")
        c4.metric("Categories Flagged", df_risks["category"].nunique())

        st.dataframe(df_risks, use_container_width=True)
        st.download_button("Download Compliance & Risk Matrix (CSV)", df_risks.to_csv(index=False), "rfp_risk_matrix.csv")

# ---------------- TAB 2: CLOUD VS LOCAL BENCHMARK ----------------
with tab2:
    st.subheader("Hybrid LLM Architecture Benchmark (Cloud API vs. Local Open-Weight)")
    if st.session_state.runs:
        df_bench = pd.DataFrame(st.session_state.runs)
        st.dataframe(df_bench, use_container_width=True)
        fig = px.bar(df_bench, x="Mode", y="Latency (sec)", color="Mode", title="Inference Latency Comparison")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Run Tab 1 once in Cloud Mode and once in Local Mode to populate the live benchmark comparison.")

# ---------------- TAB 3: BID MANAGER GO/NO-GO & MARGIN SIMULATOR ----------------
with tab3:
    st.subheader("Bid Qualification (Go/No-Go) & Deal Margin Simulator")
    high_risks = sum(1 for r in st.session_state.latest_risks if r.get("severity") == "High")

    c_left, c_right = st.columns(2)
    with c_left:
        st.markdown("**1. Weighted Go/No-Go Scorecard**")
        s_fit = st.slider("Strategic & Domain Fit (25%)", 0, 100, 85)
        s_tech = st.slider("Technical Feasibility (25%)", 0, 100, max(30, 90 - high_risks * 8))
        s_comm = st.slider("Commercial & Margin Viability (30%)", 0, 100, 75)
        s_rel = st.slider("Client Relationship & Win Probability (20%)", 0, 100, 70)
        score = round(0.25 * s_fit + 0.25 * s_tech + 0.30 * s_comm + 0.20 * s_rel, 1)
        verdict = "GO" if score >= 75 else ("CONDITIONAL GO (Exec Sign-Off)" if score >= 60 else "NO-GO")
        st.metric("Weighted Bid Score", f"{score} / 100", verdict)
        st.caption(f"Auto-adjusted for {high_risks} High-Severity risks detected in Tab 1.")

    with c_right:
        st.markdown("**2. $10M Cloud Deal Margin Sensitivity**")
        deal_val = st.number_input("Deal Value ($M)", min_value=1.0, max_value=50.0, value=10.0, step=1.0)
        offshore_mix = st.slider("Offshore Staffing Mix (%)", 50, 85, 75)
        discount = st.slider("Client Discount (%)", 0, 15, 5)
        risk_reserve = min(10.0, high_risks * 1.2)

        net_rev = deal_val * (1 - discount / 100)
        blended_cost_ratio = 0.78 - (offshore_mix - 50) * 0.0055
        direct_cost = deal_val * blended_cost_ratio
        contingency = deal_val * (risk_reserve / 100)
        gross_margin_usd = net_rev - direct_cost - contingency
        gross_margin_pct = round((gross_margin_usd / net_rev) * 100, 1)

        m1, m2, m3 = st.columns(3)
        m1.metric("Net Revenue", f"${net_rev:.2f}M")
        m2.metric("Risk Reserve", f"{risk_reserve:.1f}%")
        m3.metric("Gross Margin", f"{gross_margin_pct}%", f"${gross_margin_usd:.2f}M")

        # Sensitivity Matrix
        rows = []
        for off in [60, 70, 75, 80, 85]:
            row = {"Offshore Mix": f"{off}%"}
            for disc in [0, 5, 10, 15]:
                nr = deal_val * (1 - disc / 100)
                dc = deal_val * (0.78 - (off - 50) * 0.0055)
                gm = round(((nr - dc - contingency) / nr) * 100, 1)
                row[f"{disc}% Disc"] = f"{gm}%"
            rows.append(row)
        df_sens = pd.DataFrame(rows)
        st.dataframe(df_sens, use_container_width=True)

        buf = io.BytesIO()
        df_sens.to_excel(buf, index=False, engine="openpyxl")
        st.download_button("Download Margin Sensitivity Model (.xlsx)", buf.getvalue(), "Cloud_Deal_Pricing_Model.xlsx")

# ---------------- TAB 4: AUTOMATED RAID & PMO HEALTH ----------------
with tab4:
    st.subheader("16-Week Cloud Migration Tracker & Automated RAID Copilot")
    df_track = pd.read_csv("data/migration_tracker.csv")

    planned_total = df_track["Budget_Planned"].sum()
    actual_total = df_track["Budget_Actual"].sum()
    earned_value = (df_track["Budget_Planned"] * (df_track["Pct_Complete"] / 100)).sum()
    cpi = round(earned_value / actual_total, 2) if actual_total else 1.0
    delayed_ids = set(df_track[df_track["Status"] == "Delayed"]["Task_ID"])
    df_track["Slippage_Alert"] = df_track["Predecessor_ID"].apply(
        lambda p: "BLOCKED BY DELAYED PREDECESSOR" if p in delayed_ids else "OK"
    )

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Cost Perf. Index (CPI)", cpi, "Under Budget" if cpi >= 1 else "Overrun Risk")
    k2.metric("Budget Burned", f"${actual_total:,.0f}", f"of ${planned_total:,.0f}")
    k3.metric("Delayed Tasks", len(delayed_ids))
    k4.metric("Blocked Downstream", int((df_track["Slippage_Alert"] != "OK").sum()))

    fig_burn = px.bar(
        df_track.groupby("Workstream")[["Budget_Planned", "Budget_Actual"]].sum().reset_index(),
        x="Workstream", y=["Budget_Planned", "Budget_Actual"], barmode="group",
        title="Planned vs. Actual Spend by Workstream ($)"
    )
    st.plotly_chart(fig_burn, use_container_width=True)
    st.dataframe(df_track, use_container_width=True)

    default_notes = open("data/sample_status_notes.txt", encoding="utf-8").read()
    notes_input = st.text_area("Paste Weekly Status Meeting Notes", value=default_notes, height=140)
    if st.button("Generate Executive RAG Brief & RAID Update"):
        if mode == "Cloud (Gemini API)" and not api_key:
            st.error("Please paste your Gemini API Key in the sidebar (or switch to Local Private Mode).")
        else:
            delayed_str = df_track[df_track["Status"].isin(["Delayed", "At Risk"])][
                ["Task_ID", "Workstream", "Owner", "Status", "Slippage_Alert"]
            ].to_string(index=False)
            with st.spinner("Generating Executive RAG Status Brief..."):
                brief = analyze_status_notes(notes_input, delayed_str, mode, api_key, local_model)
                st.markdown(brief)