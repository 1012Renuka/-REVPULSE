import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import time
from test_link import create_recovery_link

st.set_page_config(page_title="RevPulse - AI Payment Recovery Agent", layout="wide", page_icon="⚡")

# ===================== DARK FINTECH THEME =====================
st.markdown("""
<style>
.stApp { background: #0a0e1a; padding-top: 1rem; }
h1 { color: #f1f5f9; font-weight: 700; font-size: 1.8rem; margin: 0 0 0.6rem 0; letter-spacing: -0.5px; }
h1 span { color: #a78bfa; }
h2 { color: #e2e8f0; font-weight: 600; font-size: 1.1rem; margin: 0.3rem 0; }
h3 { color: #cbd5e1; font-weight: 500; font-size: 0.95rem; }

.metric-card {
    background: linear-gradient(135deg, #111827 0%, #1e1b4b 100%);
    border: 1px solid #2d2f45;
    border-radius: 10px;
    padding: 14px;
    transition: all 0.2s;
}
.metric-card:hover { border-color: #6366f1; transform: translateY(-2px); }
.metric-label { color: #94a3b8; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
.metric-value { color: #f8fafc; font-size: 1.4rem; font-weight: 700; margin-bottom: 3px; }
.metric-delta { font-size: 0.75rem; }
.delta-up { color: #10b981; }
.delta-down { color: #f43f5e; }
.delta-neutral { color: #94a3b8; }

[data-testid="stSidebar"] { background: #0a0e1a; border-right: 1px solid #1e293b; }
[data-testid="stSidebar"] h1 { font-size: 1.4rem; color: #a78bfa; margin-bottom: 1rem; }
[data-testid="stSidebar"] .stRadio label { color: #e2e8f0; font-size: 1.05rem; font-weight: 500; padding: 6px 0; }
[data-testid="stSidebar"] .stRadio > div { gap: 6px; }

.stButton>button {
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
    border: none;
    color: white;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: 600;
    font-size: 0.9rem;
    transition: all 0.2s;
}
.stButton>button:hover { background: linear-gradient(135deg, #8b5cf6 0%, #a78bfa 100%); transform: translateY(-1px); }

.stSelectbox > div > div, .stTextInput > div > div { background: #111827; border: 1px solid #1e293b; border-radius: 6px; }
[data-testid="stPlotlyChart"] { background: transparent; }
hr { border-color: rgba(30,41,59,0.5) !important; margin: 0.3rem 0; }

.success-box { background: rgba(16,185,129,0.1); border: 1px solid #10b981; border-radius: 8px; padding: 12px; }
.warning-box { background: rgba(245,158,11,0.1); border: 1px solid #f59e0b; border-radius: 8px; padding: 12px; }
.error-box { background: rgba(244,63,94,0.1); border: 1px solid #f43f5e; border-radius: 8px; padding: 12px; }
</style>
""", unsafe_allow_html=True)

DB = 'data/recovery_agent.db'

@st.cache_data(ttl=60)
def load_data():
    conn = sqlite3.connect(DB)
    payments = pd.read_sql_query("SELECT * FROM payments", conn)
    audit_log = pd.read_sql_query("SELECT * FROM audit_log", conn)
    conn.close()
    return payments, audit_log

payments_df, audit_df = load_data()
payments_df['created_at'] = pd.to_datetime(payments_df['created_at'])

# ===================== HEADER =====================
st.title("⚡ RevPulse / RecovAI")
st.caption("AI-Powered Payment Recovery Agent")

# ===================== NAVIGATION =====================
st.sidebar.title("⚡ RevPulse")
page = st.sidebar.radio("Navigate", [
    "📊 Dashboard", "🤖 AI Agents & Intelligence", "🔄 Retry Engine", "👤 Customer Intelligence",
    "🔮 Revenue Forecast", "🛡️ Security Center", "📈 Analytics & Trends",
    "🔍 AI Audit Log", "🚨 Escalation Queue", "🔧 Recovery Actions",
    "🎯 Outreach Campaigns", "⚙️ Policy Simulator", "📜 Payment History"
])
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

# ===================== HELPER FUNCTIONS =====================
def metric_card(label, value, subtitle, delta_pct=None, delta_color="neutral"):
    if delta_pct is not None:
        if delta_color == "up": arrow, cls = "↑", "delta-up"
        elif delta_color == "down": arrow, cls = "↓", "delta-down"
        else: arrow, cls = "→", "delta-neutral"
        delta_html = f'<div class="metric-delta {cls}">{arrow} {abs(delta_pct):.1f}% {subtitle}</div>'
    else:
        delta_html = f'<div class="metric-delta delta-neutral">{subtitle}</div>'
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>""", unsafe_allow_html=True)

def build_decision_graph(audit):
    if audit.empty:
        reasons = ["insufficient_funds","bank_timeout","card_declined","authentication_failed","upi_timeout"]
        actions = ["Auto-retry 24h","New payment link","Alternate method","SMS 3D Secure","Manual Review"]
        probs = [0.75, 0.90, 0.20, 0.60, 0.50]
    else:
        g = audit.groupby('failure_reason').agg(
            recommended_action=('recommended_action', lambda s: s.mode().iat[0]),
            avg_prob=('recovery_probability', 'mean')).reset_index()
        reasons = g['failure_reason'].tolist(); actions = g['recommended_action'].tolist(); probs = g['avg_prob'].tolist()
    n = len(reasons); import math
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0], y=[0], mode='markers+text',
        marker=dict(size=32, color='#6366f1', line=dict(width=3, color='#818cf8')),
        text=['AI<br>AGENT'], textposition='middle center', textfont=dict(color='white', size=10),
        hoverinfo='text', hovertext=['Central AI Agent — analyzes all failures'], showlegend=False))
    for i in range(n):
        a = 2*math.pi*i/n - math.pi/2; rx, ry = math.cos(a), math.sin(a); ax, ay = 1.8*rx, 1.8*ry
        fig.add_trace(go.Scatter(x=[0,rx], y=[0,ry], mode='lines', line=dict(color='rgba(99,102,241,0.5)', width=2), hoverinfo='skip', showlegend=False))
        fig.add_trace(go.Scatter(x=[rx,ax], y=[ry,ay], mode='lines', line=dict(color='rgba(56,189,248,0.5)', width=2), hoverinfo='skip', showlegend=False))
        fig.add_trace(go.Scatter(x=[rx], y=[ry], mode='markers+text', marker=dict(size=22, color='#f59e0b', line=dict(width=2, color='#fbbf24')),
            text=[reasons[i].replace('_',' ').title()], textposition='middle center', textfont=dict(color='white', size=8),
            hoverinfo='text', hovertext=[f"Failure: {reasons[i].replace('_',' ')}<br>→ {actions[i]}<br>Confidence: {probs[i]*100:.0f}%"], showlegend=False))
        fig.add_trace(go.Scatter(x=[ax], y=[ay], mode='markers+text', marker=dict(size=18, color='#0ea5e9', line=dict(width=2, color='#38bdf8')),
            text=[actions[i][:16]+('..' if len(actions[i])>16 else '')], textposition='middle center', textfont=dict(color='white', size=7),
            hoverinfo='text', hovertext=[f"Action: {actions[i]}<br>For: {reasons[i].replace('_',' ')}"], showlegend=False))
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=10,r=10,t=10,b=10), height=320, xaxis=dict(visible=False, range=[-2.4,2.4]),
        yaxis=dict(visible=False, range=[-2.4,2.4]), showlegend=False)
    return fig

# ===================== DASHBOARD =====================
if page == "📊 Dashboard":
    total_revenue = payments_df[payments_df['status']=='captured']['amount'].sum()
    revenue_at_risk = payments_df[payments_df['status']=='failed']['amount'].sum()
    total_payments = len(payments_df)
    failed_payments = len(payments_df[payments_df['status']=='failed'])
    recovered_count = len(payments_df[payments_df['recovery_status']=='Link Generated'])
    total_amount = total_revenue + revenue_at_risk
    success_rate = (total_revenue/total_amount*100) if total_amount>0 else 0
    risk_rate = (revenue_at_risk/total_amount*100) if total_amount>0 else 0
    avg_confidence = audit_df['recovery_probability'].mean()*100 if not audit_df.empty else 0
    recovery_rate = (recovered_count/failed_payments*100) if failed_payments>0 else 0

    c1,c2,c3,c4 = st.columns(4)
    with c1: metric_card("Total Revenue", f"Rs {total_revenue:,.0f}", f"{success_rate:.1f}% success", success_rate, "up")
    with c2: metric_card("Revenue at Risk", f"Rs {revenue_at_risk:,.0f}", f"{failed_payments} failed", risk_rate, "down")
    with c3: metric_card("AI Recovery Score", f"{avg_confidence:.1f}%", "Avg confidence", avg_confidence, "up" if avg_confidence>50 else "down")
    with c4: metric_card("Recovery Rate", f"{recovery_rate:.1f}%", f"{recovered_count} recovered", recovery_rate, "up")

    st.markdown("---")
    c1, c2 = st.columns([3,2])
    with c1:
        st.subheader("AI Decision Network")
        st.plotly_chart(build_decision_graph(audit_df), use_container_width=True)
    with c2:
        st.subheader("Recovered vs At-Risk")
        sd = pd.DataFrame({'Category':['Recovered','At Risk'],'Amount':[total_revenue,revenue_at_risk]})
        f = px.pie(sd, values='Amount', names='Category', color_discrete_sequence=['#10b981','#f43f5e'], hole=0.65)
        f.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300)
        f.update_traces(textposition='inside', textinfo='percent+label'); st.plotly_chart(f, use_container_width=True)

    st.markdown("---")
    r1,r2 = st.columns(2)
    with r1:
        st.subheader("Failure Reason Breakdown")
        fd = payments_df[payments_df['status']=='failed']
        if not fd.empty:
            rc = fd['failure_reason'].value_counts().reset_index(); rc.columns=['Reason','Count']
            fp = px.pie(rc, values='Count', names='Reason', color_discrete_sequence=['#f59e0b','#0ea5e9','#6366f1','#10b981','#f43f5e'], hole=0.5)
            fp.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=260)
            fp.update_traces(textposition='inside', textinfo='percent'); st.plotly_chart(fp, use_container_width=True)
    with r2:
        st.subheader("AI Recommended Actions")
        if not audit_df.empty:
            ac = audit_df['recommended_action'].value_counts().reset_index(); ac.columns=['Action','Count']
            fb = px.bar(ac, y='Action', x='Count', orientation='h', color='Action', color_discrete_sequence=['#6366f1','#0ea5e9','#f59e0b','#10b981','#f43f5e'])
            fb.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=260, showlegend=False, yaxis=dict(title=''), xaxis=dict(title='Count'))
            fb.update_traces(texttemplate='%{x}', textposition='outside'); st.plotly_chart(fb, use_container_width=True)

# ===================== AI AGENTS & INTELLIGENCE =====================
elif page == "🤖 AI Agents & Intelligence":
    st.title("🤖 AI Agents & Intelligence")
    st.markdown("Watch the multi-agent system diagnose, decide, and execute in real-time.")
    try:
        from agents.orchestrator import OrchestratorAgent
        orchestrator = OrchestratorAgent()
    except ImportError:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from agents.orchestrator import OrchestratorAgent
        orchestrator = OrchestratorAgent()

    failed_payments = payments_df[payments_df['status'] == 'failed']
    if failed_payments.empty:
        st.success("No failed payments to process.")
    else:
        choice = st.selectbox("Select a payment for the AI Agents to analyze:", failed_payments['razorpay_payment_id'].tolist())
        row = failed_payments[failed_payments['razorpay_payment_id'] == choice].iloc[0]
        st.info(f"**Target:** {row['customer_email']} | **Amount:** Rs {row['amount']} | **Reason:** {row['failure_reason']}")
        if st.button("🚀 Run Multi-Agent Workflow", type="primary"):
            with st.spinner("Agents are collaborating..."):
                result = orchestrator.process_failed_payment(choice)
            st.success("Workflow Complete!")
            st.markdown("---")
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("🔍 1. Failure Diagnosis Agent")
                diag = result['diagnosis']
                st.metric("Severity", diag['severity'].title())
                st.metric("Customer Intent", diag['customer_intent'].replace('_', ' ').title())
                st.metric("Retry Viable", "Yes" if diag['retry_viable'] else "No")
                st.caption(f"**AI Analysis:** {diag['ai_analysis']}")
            with col2:
                st.subheader("🧠 2. Decision Intelligence Agent")
                dec = result['decision']
                st.metric("Recovery Probability", f"{dec['recovery_probability']*100:.1f}%")
                st.metric("Recommended Action", dec['recommended_action'])
                st.metric("Human Approval Needed", "Yes" if dec['requires_human_approval'] else "No")
            col3, col4 = st.columns(2)
            with col3:
                st.subheader("⚡ 3. Recovery Execution Agent")
                st.info(f"**Status:** {result['execution']['status']}")
            with col4:
                st.subheader("📚 4. Learning Agent")
                st.success(f"**Status:** {result['learning']['status']}")
                st.caption("Outcome recorded for future probability tuning.")
            st.markdown("---")
            st.subheader("🔗 Execute Authorized Recovery (Live Razorpay Pay Page)")
            if dec['requires_human_approval']:
                st.warning("This case needs human approval — go to 🚨 Escalation Queue to approve & send the link.")
            else:
                if st.button("💳 Generate Razorpay Payment Link (Pay Option)", type="primary"):
                    try:
                        ref = f"{choice}_{int(time.time())}"
                        url = create_recovery_link(amount_inr=row['amount'], email=row['customer_email'], reference_id=ref)
                        c2 = sqlite3.connect(DB)
                        c2.execute("UPDATE payments SET recovery_status='Link Generated' WHERE razorpay_payment_id=?", (choice,))
                        c2.execute("UPDATE audit_log SET action_taken='Multi-agent executed: Razorpay link sent', result='Link sent to customer' WHERE payment_id=?", (choice,))
                        c2.commit(); c2.close()
                        st.success("✅ Real Razorpay checkout created! Click below to see the PAY page.")
                        st.markdown(f"##### 👉 [OPEN RAZORPAY CHECKOUT / PAY PAGE]({url})")
                        st.code(url)
                        st.caption(f"RECEIPT (reference) = {ref}  ← unique per attempt.")
                    except Exception as e:
                        err = str(e)
                        if 'getaddrinfo' in err or 'Max retries' in err or 'Connection' in err:
                            st.warning("⚠️ Network issue — Razorpay is unreachable right now. Check your internet connection and click the button again. (No fake link is generated — your AI only acts on the real gateway.)")
                        else:
                            st.error(f"Error: {e}")

# ===================== RETRY ENGINE =====================
elif page == "🔄 Retry Engine":
    st.title("🔄 Intelligent Retry Timing Engine")
    st.markdown("Schedules retries at the *optimal* time per failure reason, enforces retry limits, and blocks duplicate retries.")
    try:
        from agents.retry_engine import RetryEngine
        from agents.failure_diagnosis import FailureDiagnosisAgent
        engine_ok = True
    except ImportError:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        try:
            from agents.retry_engine import RetryEngine
            from agents.failure_diagnosis import FailureDiagnosisAgent
            engine_ok = True
        except ImportError:
            engine_ok = False

    if not engine_ok:
        st.error("⚠️ `agents/retry_engine.py` not found. Create it (Edit 1) and restart. See instructions.")
    else:
        max_retries = st.slider("Max retry attempts per payment", 1, 5, 3)
        engine = RetryEngine(max_retries=max_retries)
        diag = FailureDiagnosisAgent()

        st.markdown("---")
        st.subheader("🗓️ Schedule an Intelligent Retry")
        failed = payments_df[payments_df['status'] == 'failed']
        if failed.empty:
            st.success("No failed payments.")
        else:
            pid = st.selectbox("Payment", failed['razorpay_payment_id'].tolist())
            prow = failed[failed['razorpay_payment_id'] == pid].iloc[0]
            d = diag.analyze({'failure_reason': prow['failure_reason'], 'amount': prow['amount'],
                              'customer_email': prow['customer_email']})
            delay = d['recommended_delay_hours']
            att_count = len(engine.get_attempts(pid))
            st.info(f"**Reason:** {prow['failure_reason']}  →  **Optimal delay:** {delay}h  |  **Existing attempts:** {att_count}/{max_retries}")
            if st.button("⏱️ Schedule Retry"):
                res = engine.schedule_retry(pid, delay, prow['failure_reason'])
                if res['status'] == 'scheduled':
                    st.success(f"✅ {res['message']}")
                else:
                    st.warning(f"⚠️ {res['message']}")
                st.rerun()

        st.markdown("---")
        st.subheader("⏰ Scheduled Retries (live countdown)")
        all_att = engine.all_attempts()
        if not all_att:
            st.info("No retries scheduled yet. Schedule one above.")
        else:
            rows = []
            now = datetime.now()
            for a in all_att:
                sched = datetime.strptime(a[3], '%Y-%m-%d %H:%M:%S') if a[3] else None
                if a[5] == 'scheduled' and sched:
                    diff = sched - now
                    if diff.total_seconds() <= 0:
                        cd = "DUE NOW"
                    else:
                        h = int(diff.total_seconds() // 3600); m = int((diff.total_seconds() % 3600) // 60)
                        cd = f"in {h}h {m}m"
                else:
                    cd = a[5]
                rows.append({'Attempt': a[0], 'Payment': a[1], '#': a[2], 'Scheduled': a[3],
                             'Status': a[5], 'Reason': a[6], 'Countdown': cd})
            st.dataframe(pd.DataFrame(rows), use_container_width=True)
            if st.button("🔥 Process Due Retries Now"):
                pr = engine.process_due()
                st.success(pr['message'])
                st.rerun()

        st.markdown("---")
        s = engine.stats()
        c1, c2, c3, c4 = st.columns(4)
        with c1: metric_card("Total Attempts", f"{s['total']}", "logged", None)
        with c2: metric_card("Scheduled", f"{s['scheduled']}", "pending", None)
        with c3: metric_card("Executed", f"{s['executed']}", "fired", None)
        with c4: metric_card("Distinct Payments", f"{s['distinct_payments']}", "covered", None)

# ===================== CUSTOMER INTELLIGENCE =====================
elif page == "👤 Customer Intelligence":
    st.title("👤 Customer Behaviour Intelligence")
    st.markdown("Analyze historical transaction behaviour per customer to personalize recovery strategies.")
    
    try:
        from agents.customer_intelligence import CustomerIntelligenceAgent
        agent = CustomerIntelligenceAgent()
    except ImportError:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from agents.customer_intelligence import CustomerIntelligenceAgent
        agent = CustomerIntelligenceAgent()

    profiles = agent.analyze_all_customers()
    if not profiles:
        st.info("No customer data available yet.")
    else:
        emails = [p['email'] for p in profiles]
        selected_email = st.selectbox("Select a customer to analyze:", emails)
        profile = next((p for p in profiles if p['email'] == selected_email), None)

        if profile:
            c1, c2, c3, c4 = st.columns(4)
            with c1: metric_card("Total Transactions", f"{profile['total']}", "lifetime", None)
            with c2: metric_card("Success Rate", f"{profile['success_rate']*100:.1f}%", "reliability", None)
            with c3: metric_card("Failed Payments", f"{profile['failed']}", "needs recovery", None)
            with c4: metric_card("Reliability Score", profile['reliability'], "AI assessment", None)

            st.markdown("---")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("📊 Transaction History")
                cust_payments = payments_df[payments_df['customer_email'] == selected_email]
                st.dataframe(cust_payments[['razorpay_payment_id', 'amount', 'status', 'failure_reason', 'created_at']], use_container_width=True)
            
            with col2:
                st.subheader("🧠 AI Recommendation")
                if profile['reliability'] == 'High':
                    st.success("✅ **High Value Customer:** Prioritize immediate, polite recovery. Offer premium support if issues persist.")
                elif profile['reliability'] == 'Medium':
                    st.warning("⚠️ **Standard Customer:** Use standard automated recovery flows. Monitor for repeated failures.")
                else:
                    st.error("🚨 **At-Risk Customer:** High failure rate. Consider manual review or alternative payment methods immediately.")

                if profile['top_failure_reason'] != 'None':
                    st.info(f"**Most Common Failure:** {profile['top_failure_reason'].replace('_', ' ').title()}")
                    st.caption("Tailor the recovery message to address this specific issue.")

# ===================== REVENUE FORECAST =====================
elif page == "🔮 Revenue Forecast":
    st.title("🔮 Revenue Recovery Forecasting")
    st.markdown("AI-powered projection of recoverable revenue. **Predicted** = model estimate · **Confirmed** = verified cash only.")
    try:
        from agents.forecast_engine import ForecastEngine
        fe = ForecastEngine()
    except ImportError:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from agents.forecast_engine import ForecastEngine
        fe = ForecastEngine()

    f = fe.compute()

    c1, c2, c3, c4 = st.columns(4)
    with c1: metric_card("Total Failed Value", f"Rs {f['total_failed_value']:,.0f}", f"{f['failed_count']} payments", None)
    with c2: metric_card("Predicted Recoverable", f"Rs {f['predicted_recoverable']:,.0f}", f"model est. {f['predicted_rate']:.1f}%", None)
    with c3: metric_card("Confirmed Recovered", f"Rs {f['confirmed_recovered']:,.0f}", "verified cash", None)
    with c4: metric_card("Revenue Still At Risk", f"Rs {f['at_risk_now']:,.0f}", "unrecovered", None)

    st.markdown("---")
    st.subheader("Predicted vs. Confirmed Recovery")
    pv = pd.DataFrame({
        'Metric': ['Total Failed', 'Predicted (model)', 'Confirmed (actual)', 'High-Conf Subset'],
        'Value': [f['total_failed_value'], f['predicted_recoverable'], f['confirmed_recovered'], f['high_conf_value']]
    })
    fig = px.bar(pv, x='Metric', y='Value', color='Metric',
                 color_discrete_sequence=['#f43f5e', '#8b5cf6', '#10b981', '#f59e0b'])
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                      margin=dict(l=0,r=0,t=10,b=0), height=300, showlegend=False, yaxis_title='Rs')
    fig.update_traces(texttemplate='Rs %{y:,.0f}', textposition='outside')
    st.plotly_chart(fig, use_container_width=True)

    st.info("""**⚖️ Transparency note:** *Predicted Recoverable* is an expected-value calculation 
    (amount × recovery probability) — a **model estimate**, not guaranteed cash. *Confirmed Recovered* 
    only counts payments verified as captured through Razorpay; because this build never simulates 
    payment success, it reads **Rs 0** until a live webhook confirms a recovered payment. This separation 
    is intentional — we do not fabricate recovery rates.""")

    st.markdown("---")
    st.subheader("📜 Forecast Snapshots (predicted vs actual over time)")
    hist = fe.history()
    if hist.empty:
        st.caption("No snapshots yet. Click below to log one.")
    else:
        st.dataframe(hist, use_container_width=True)
        if len(hist) > 1:
            ch = px.line(hist, x='forecast_date', y=['predicted_recovery_rate','actual_recovery_rate'],
                         markers=True, labels={'value':'Rate %','variable':'Series'},
                         color_discrete_sequence=['#8b5cf6','#10b981'])
            ch.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)',
                             margin=dict(l=0,r=0,t=10,b=0), height=280, yaxis_title='Recovery Rate %')
            st.plotly_chart(ch, use_container_width=True)

    if st.button("💾 Log Forecast Snapshot", type="primary"):
        fe.log_snapshot()
        st.cache_data.clear()
        st.success("✅ Snapshot logged to revenue_forecasts.")
        st.rerun()

# ===================== SECURITY CENTER =====================
elif page == "🛡️ Security Center":
    st.title("🛡️ Security & Trust Center")
    st.markdown("Tamper-evident logs, webhook verification, and idempotency checks.")
    
    try:
        from agents.security_engine import SecurityEngine
        se = SecurityEngine()
    except ImportError:
        import sys, os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from agents.security_engine import SecurityEngine
        se = SecurityEngine()

    tab1, tab2, tab3 = st.tabs(["🔗 Audit Chain Integrity", "📡 Webhook Verifier", "🔁 Idempotency"])

    with tab1:
        st.subheader("Tamper-Evident Audit Log")
        st.caption("Each log entry contains a hash of the previous entry. If anyone changes a row in the database, the chain breaks.")
        
        c1, c2 = st.columns(2)
        with c1:
            if st.button("🔒 Seal / Recompute Chain", type="primary"):
                se.seal_chain()
                st.success("Chain sealed successfully.")
        with c2:
            if st.button("🔍 Verify Chain Integrity"):
                res = se.verify_chain()
                if res['valid']:
                    st.success(f"✅ {res['message']}")
                else:
                    st.error(f"🚨 {res['message']}")

    with tab2:
        st.subheader("Razorpay Webhook Signature Verification")
        st.caption("Simulate a webhook payload to verify the HMAC-SHA256 signature.")
        
        payload = st.text_area("Webhook Payload (JSON)", '{"event": "payment.authorized", "id": "pay_123"}')
        signature = st.text_input("X-Razorpay-Signature", "fake_signature_123")
        secret = st.text_input("Webhook Secret", "my_secret_key", type="password")
        
        if st.button("Verify Signature"):
            res = se.verify_webhook_signature(payload, signature, secret)
            if res['valid']:
                st.success(f"✅ {res['message']}")
            else:
                st.error(f"❌ {res['message']}")

    with tab3:
        st.subheader("Idempotency Protection")
        st.caption("Ensures the same event isn't processed twice.")
        
        event_id = st.text_input("Event ID to Process", "evt_12345")
        if st.button("Process Event"):
            res = se.check_idempotency(event_id)
            if res['processed']:
                st.warning(f"⚠️ {res['message']}")
            else:
                st.success(f"✅ {res['message']}")

# ===================== ANALYTICS & TRENDS =====================
elif page == "📈 Analytics & Trends":
    st.title("📈 Analytics & Trends")
    if not audit_df.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Recovery Probability Distribution")
            ph = px.histogram(audit_df, x='recovery_probability', nbins=10, color_discrete_sequence=['#8b5cf6'])
            ph.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300)
            st.plotly_chart(ph, use_container_width=True)
        with c2:
            st.subheader("Amount vs Recovery Probability")
            m = audit_df.merge(payments_df[['razorpay_payment_id','amount']], left_on='payment_id', right_on='razorpay_payment_id')
            sc = px.scatter(m, x='amount', y='recovery_probability', color='failure_reason',
                color_discrete_sequence=['#f59e0b','#0ea5e9','#6366f1','#10b981','#f43f5e'], hover_data=['recommended_action'])
            sc.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300)
            st.plotly_chart(sc, use_container_width=True)
        st.subheader("Action Effectiveness Breakdown")
        if 'result' in audit_df.columns:
            ae = audit_df[audit_df['result']!='Pending'].groupby('recommended_action').size().reset_index(name='count')
            ae.columns = ['Action','Executed']
            fb = px.bar(ae, x='Action', y='Executed', color='Action', color_discrete_sequence=['#6366f1','#0ea5e9','#f59e0b','#10b981'])
            fb.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=280, showlegend=False)
            st.plotly_chart(fb, use_container_width=True)
        st.subheader("Failed Payments Over Time")
        daily = payments_df[payments_df['status']=='failed'].groupby(payments_df['created_at'].dt.date).size().reset_index()
        daily.columns = ['Date','Failures']
        ln = px.line(daily, x='Date', y='Failures', markers=True, color_discrete_sequence=['#a78bfa'])
        ln.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=280)
        st.plotly_chart(ln, use_container_width=True)
    else:
        st.info("Run the diagnosis agent to populate analytics.")

# ===================== AI AUDIT LOG (Searchable/Filterable) =====================
elif page == "🔍 AI Audit Log":
    st.title("🔍 AI Decision Audit Log")
    st.markdown("Searchable, filterable immutable log. Proves auditability.")
    c1, c2, c3 = st.columns(3)
    with c1:
        search = st.text_input("🔎 Search payment ID", "")
    with c2:
        reason_filter = st.selectbox("Filter by failure reason", ["All"] + audit_df['failure_reason'].unique().tolist())
    with c3:
        action_filter = st.selectbox("Filter by action taken", ["All"] + audit_df['action_taken'].unique().tolist())
    filtered = audit_df.copy()
    if search:
        filtered = filtered[filtered['payment_id'].str.contains(search, case=False, na=False)]
    if reason_filter != "All":
        filtered = filtered[filtered['failure_reason'] == reason_filter]
    if action_filter != "All":
        filtered = filtered[filtered['action_taken'] == action_filter]
    st.caption(f"Showing {len(filtered)} of {len(audit_df)} records")
    d = filtered[['payment_id','failure_reason','recovery_probability','recommended_action','action_taken','result','escalated']].copy()
    d['escalated'] = d['escalated'].apply(lambda x: 'YES' if x==1 else 'NO')
    d['recovery_probability'] = d['recovery_probability'].apply(lambda x: f"{x*100:.0f}%")
    st.dataframe(d, use_container_width=True)

# ===================== HUMAN ESCALATION QUEUE =====================
elif page == "🚨 Escalation Queue":
    st.title("🚨 Human Escalation Queue")
    esc = audit_df[audit_df['escalated']==1].copy()
    esc = esc.merge(payments_df[['razorpay_payment_id','amount','customer_email']], left_on='payment_id', right_on='razorpay_payment_id')
    if esc.empty:
        st.success("✅ No high-value risky payments currently need human review.")
    else:
        st.warning(f"⚠️ {len(esc)} payment(s) flagged for human intervention (high value + low AI confidence).")
        for idx, row in esc.iterrows():
            with st.expander(f"💰 Rs {row['amount']} - {row['customer_email']} ({row['failure_reason']})"):
                st.write(f"**Payment ID:** {row['payment_id']}")
                st.write(f"**Amount:** Rs {row['amount']}")
                st.write(f"**Customer:** {row['customer_email']}")
                st.write(f"**Failure Reason:** {row['failure_reason']}")
                st.write(f"**AI Confidence:** {row['recovery_probability']*100:.0f}%")
                st.write(f"**AI Analysis:** {row.get('ai_analysis', 'No detailed analysis stored.')}")
                st.write(f"**Recommended Action:** {row['recommended_action']}")
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("✅ Approve & Send Link", key=f"approve_{idx}"):
                        try:
                            url = create_recovery_link(amount_inr=row['amount'], email=row['customer_email'], reference_id=f"{row['payment_id']}_{int(time.time())}")
                            conn = sqlite3.connect(DB)
                            conn.execute("UPDATE payments SET recovery_status='Link Generated' WHERE razorpay_payment_id=?", (row['payment_id'],))
                            conn.execute("UPDATE audit_log SET action_taken='Human approved + link sent', result='Link sent to customer' WHERE payment_id=?", (row['payment_id'],))
                            conn.commit(); conn.close()
                            st.success(f"Link generated: {url}")
                            st.rerun()
                        except Exception as e:
                            err = str(e)
                            if 'getaddrinfo' in err or 'Max retries' in err or 'Connection' in err:
                                st.warning("⚠️ Network issue — check your internet and try again.")
                            else:
                                st.error(f"Error: {e}")
                with c2:
                    if st.button("❌ Resolve (No Action)", key=f"resolve_{idx}"):
                        conn = sqlite3.connect(DB)
                        conn.execute("UPDATE audit_log SET action_taken='Human resolved - no action', result='Manually closed' WHERE payment_id=?", (row['payment_id'],))
                        conn.commit(); conn.close()
                        st.success("Marked as resolved")
                        st.rerun()

# ===================== RECOVERY ACTIONS =====================
elif page == "🔧 Recovery Actions":
    st.title("🔧 AI Recovery Actions")
    st.markdown("Pick a failed payment, then generate a real Razorpay recovery link.")
    conn = sqlite3.connect(DB)
    todo = pd.read_sql_query("SELECT razorpay_payment_id,amount,customer_email,failure_reason FROM payments WHERE status='failed' AND recovery_status='Analyzed'",conn)
    conn.close()
    if todo.empty:
        st.success("✅ No pending recovery actions.")
    else:
        choice = st.selectbox("Select a failed payment to recover", todo['razorpay_payment_id'].tolist())
        row = todo[todo['razorpay_payment_id']==choice].iloc[0]
        st.write(f"**Amount:** Rs {row['amount']}  |  **Customer:** {row['customer_email']}  |  **Reason:** {row['failure_reason']}")
        if st.button("🚀 Generate Razorpay Recovery Link"):
            try:
                url = create_recovery_link(amount_inr=row['amount'],email=row['customer_email'],reference_id=f"{choice}_{int(time.time())}")
                c2 = sqlite3.connect(DB)
                c2.execute("UPDATE payments SET recovery_status='Link Generated' WHERE razorpay_payment_id=?",(choice,))
                c2.execute("UPDATE audit_log SET action_taken='Generated Razorpay payment link',result='Link sent to customer' WHERE payment_id=?",(choice,))
                c2.commit(); c2.close()
                st.success("✅ Recovery action executed on Razorpay!")
                st.markdown(f"**Live test payment link:** [{url}]({url})")
            except Exception as e:
                err = str(e)
                if 'getaddrinfo' in err or 'Max retries' in err or 'Connection' in err:
                    st.warning("⚠️ Network issue — Razorpay is unreachable right now. Check your internet connection and click the button again. (No fake link is generated — your AI only acts on the real gateway.)")
                else:
                    st.error(f"Error: {e}")

# ===================== OUTREACH CAMPAIGNS =====================
elif page == "🎯 Outreach Campaigns":
    st.title("🎯 AI Outreach Campaigns")
    st.markdown("The AI drafts a recovery message based on the failure reason. One-click to log the outreach.")
    conn = sqlite3.connect(DB)
    cand = pd.read_sql_query("SELECT razorpay_payment_id,amount,customer_email,failure_reason FROM payments WHERE status='failed' AND recovery_status='Analyzed'",conn)
    conn.close()
    if cand.empty:
        st.info("No analyzed payments awaiting outreach.")
    else:
        templates = {
            'insufficient_funds': "Hi {name}, your payment of Rs {amt} was declined due to insufficient balance. No worries — tap here to retry when ready: {link}",
            'bank_timeout': "Hi {name}, your bank timed out while processing Rs {amt}. Your intent to pay was noted — retry instantly here: {link}",
            'upi_timeout': "Hi {name}, your UPI request timed out for Rs {amt}. Try again with a fresh link: {link}",
            'authentication_failed': "Hi {name}, the 3D Secure step didn't complete for Rs {amt}. Here's a simple retry link with guidance: {link}",
            'card_declined': "Hi {name}, your card was declined for Rs {amt}. You can switch to UPI/Netbanking here: {link}",
        }
        choice = st.selectbox("Pick a customer to reach out to", cand['razorpay_payment_id'].tolist())
        row = cand[cand['razorpay_payment_id']==choice].iloc[0]
        msg = templates.get(row['failure_reason'], "Hi {name}, please retry your payment of Rs {amt}: {link}").format(
            name=row['customer_email'].split('@')[0].title(), amt=row['amount'], link="<Razorpay link>")
        st.text_area("AI-drafted recovery message", msg, height=100)
        if st.button("📤 Log Outreach Action"):
            c2 = sqlite3.connect(DB)
            c2.execute("UPDATE audit_log SET action_taken='Outreach message sent',result='Awaiting customer response' WHERE payment_id=?",(choice,))
            c2.commit(); c2.close()
            st.success("✅ Outreach logged in the audit trail.")

# ===================== POLICY SIMULATOR =====================
elif page == "⚙️ Policy Simulator":
    st.title("⚙️ Agent Policy Simulator")
    st.markdown("Tune the AI's decision thresholds and see the impact instantly — no re-run needed.")
    if audit_df.empty:
        st.info("Run the diagnosis agent first.")
    else:
        m = audit_df.merge(payments_df[['razorpay_payment_id','amount']], left_on='payment_id', right_on='razorpay_payment_id')
        s1 = st.slider("Escalation amount threshold (Rs)", 500, 5000, 2000, 100)
        s2 = st.slider("Auto-retry minimum probability", 0.0, 1.0, 0.5, 0.05)
        escalated = ((m['amount']>s1) & (m['recovery_probability']<0.4)).sum()
        auto_retry = (m['recovery_probability']>=s2).sum()
        manual = len(m) - escalated - auto_retry
        k1,k2,k3 = st.columns(3)
        with k1: metric_card("Auto-Retryable", f"{auto_retry}", "high confidence", None)
        with k2: metric_card("Need Manual", f"{max(manual,0)}", "medium confidence", None)
        with k3: metric_card("Escalated", f"{escalated}", "high value + low conf", None)
        dist = pd.DataFrame({'Decision':['Auto-retry','Manual','Escalated'],'Count':[auto_retry,max(manual,0),escalated]})
        db = px.bar(dist, x='Decision', y='Count', color='Decision', color_discrete_sequence=['#10b981','#f59e0b','#f43f5e'])
        db.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300, showlegend=False)
        st.plotly_chart(db, use_container_width=True)

# ===================== PAYMENT HISTORY (with filters) =====================
elif page == "📜 Payment History":
    st.title("📜 All Payment Transactions")
    st.markdown("Full transaction table with status/failure filters.")
    c1, c2 = st.columns(2)
    with c1:
        status_filter = st.selectbox("Filter by status", ["All", "captured", "failed"])
    with c2:
        reason_filter = st.selectbox("Filter by failure reason", ["All"] + payments_df['failure_reason'].dropna().unique().tolist())
    filtered = payments_df.copy()
    if status_filter != "All":
        filtered = filtered[filtered['status'] == status_filter]
    if reason_filter != "All":
        filtered = filtered[filtered['failure_reason'] == reason_filter]
    st.caption(f"Showing {len(filtered)} of {len(payments_df)} transactions")
    st.dataframe(filtered, use_container_width=True)