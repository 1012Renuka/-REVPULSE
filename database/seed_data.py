import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from test_link import create_recovery_link

st.set_page_config(page_title="AI Payment Recovery Agent", layout="wide", page_icon="🤖")

st.markdown("""
<style>
.stApp { background: #0b0f1a; padding-top: 1rem; }
h1 { color: #f1f5f9; font-weight: 700; font-size: 1.7rem; margin: 0 0 0.6rem 0; letter-spacing: -0.5px; }
h2 { color: #e2e8f0; font-weight: 600; font-size: 1.05rem; margin: 0.3rem 0; }
h3 { color: #cbd5e1; font-weight: 500; font-size: 0.9rem; }
.metric-card { background: #111827; border: 1px solid #1e293b; border-radius: 8px; padding: 10px; }
.metric-card:hover { border-color: #6366f1; }
.metric-label { color: #94a3b8; font-size: 0.65rem; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 4px; }
.metric-value { color: #f8fafc; font-size: 1.2rem; font-weight: 600; margin-bottom: 3px; }
.metric-delta { font-size: 0.7rem; }
.delta-up { color: #10b981; }
.delta-down { color: #f43f5e; }
.delta-neutral { color: #94a3b8; }
[data-testid="stSidebar"] { background: #0a0e1a; border-right: 1px solid #1e293b; }
[data-testid="stSidebar"] h1 { font-size: 1.3rem; color: #a78bfa; margin-bottom: 1rem; }
[data-testid="stSidebar"] .stRadio label { color: #e2e8f0; font-size: 1.05rem; font-weight: 500; padding: 6px 0; }
[data-testid="stSidebar"] .stRadio > div { gap: 6px; }
.stButton>button { background: #1e293b; border: 1px solid #334155; color: #e2e8f0; border-radius: 6px; padding: 8px 14px; font-weight: 500; font-size: 0.9rem; }
.stButton>button:hover { background: #334155; border-color: #6366f1; }
.stSelectbox > div > div { background: #111827; border: 1px solid #1e293b; border-radius: 6px; }
[data-testid="stPlotlyChart"] { background: transparent; }
hr { border-color: rgba(30,41,59,0.5) !important; margin: 0.3rem 0; }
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

st.title("🤖 AI Payment Recovery Agent")

st.sidebar.title("🤖 AI Recovery Agent")
page = st.sidebar.radio("Navigate", [
    "📊 Dashboard", "📈 Analytics & Trends", "🔍 AI Audit Log",
    "🚨 Escalation Queue", "🔧 Recovery Actions", "🎯 Outreach Campaigns",
    "⚙️ Policy Simulator", "📜 Payment History"
])
if st.sidebar.button("🔄 Refresh Data"):
    st.cache_data.clear()
    st.rerun()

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
        marker=dict(size=28, color='#6366f1', line=dict(width=3, color='#818cf8')),
        text=['AI<br>AGENT'], textposition='middle center', textfont=dict(color='white', size=9),
        hoverinfo='text', hovertext=['Central AI Agent'], showlegend=False))
    for i in range(n):
        a = 2*math.pi*i/n - math.pi/2; rx, ry = math.cos(a), math.sin(a); ax, ay = 1.8*rx, 1.8*ry
        fig.add_trace(go.Scatter(x=[0,rx], y=[0,ry], mode='lines', line=dict(color='rgba(99,102,241,0.5)', width=2), hoverinfo='skip', showlegend=False))
        fig.add_trace(go.Scatter(x=[rx,ax], y=[ry,ay], mode='lines', line=dict(color='rgba(56,189,248,0.5)', width=2), hoverinfo='skip', showlegend=False))
        fig.add_trace(go.Scatter(x=[rx], y=[ry], mode='markers+text', marker=dict(size=20, color='#f59e0b', line=dict(width=2, color='#fbbf24')),
            text=[reasons[i].replace('_',' ').title()], textposition='middle center', textfont=dict(color='white', size=7),
            hoverinfo='text', hovertext=[f"{reasons[i]} -> {actions[i]} ({probs[i]*100:.0f}%)"], showlegend=False))
        fig.add_trace(go.Scatter(x=[ax], y=[ay], mode='markers+text', marker=dict(size=16, color='#0ea5e9', line=dict(width=2, color='#38bdf8')),
            text=[actions[i][:14]+('..' if len(actions[i])>14 else '')], textposition='middle center', textfont=dict(color='white', size=6),
            hoverinfo='text', hovertext=[f"Action: {actions[i]}"], showlegend=False))
    fig.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=10,r=10,t=10,b=10), height=280, xaxis=dict(visible=False, range=[-2.4,2.4]),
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
    with c4: metric_card("Total Payments", f"{total_payments}", f"{recovery_rate:.0f}% recovered", recovery_rate, "up")
    st.markdown("---")
    c1, c2 = st.columns([3,2])
    with c1:
        st.subheader("AI Decision Network"); st.plotly_chart(build_decision_graph(audit_df), use_container_width=True)
    with c2:
        st.subheader("Recovered vs At-Risk")
        sd = pd.DataFrame({'Category':['Recovered','At Risk'],'Amount':[total_revenue,revenue_at_risk]})
        f = px.pie(sd, values='Amount', names='Category', color_discrete_sequence=['#10b981','#f43f5e'], hole=0.65)
        f.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=260)
        f.update_traces(textposition='inside', textinfo='percent+label'); st.plotly_chart(f, use_container_width=True)
    st.markdown("---")
    r1,r2 = st.columns(2)
    with r1:
        st.subheader("Failure Reason Breakdown")
        fd = payments_df[payments_df['status']=='failed']
        if not fd.empty:
            rc = fd['failure_reason'].value_counts().reset_index(); rc.columns=['Reason','Count']
            fp = px.pie(rc, values='Count', names='Reason', color_discrete_sequence=['#f59e0b','#0ea5e9','#6366f1','#10b981','#f43f5e'], hole=0.5)
            fp.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=240)
            fp.update_traces(textposition='inside', textinfo='percent'); st.plotly_chart(fp, use_container_width=True)
    with r2:
        st.subheader("AI Recommended Actions")
        if not audit_df.empty:
            ac = audit_df['recommended_action'].value_counts().reset_index(); ac.columns=['Action','Count']
            fb = px.bar(ac, y='Action', x='Count', orientation='h', color='Action', color_discrete_sequence=['#6366f1','#0ea5e9','#f59e0b','#10b981','#f43f5e'])
            fb.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=240, showlegend=False, yaxis=dict(title=''), xaxis=dict(title='Count'))
            fb.update_traces(texttemplate='%{x}', textposition='outside'); st.plotly_chart(fb, use_container_width=True)

# ===================== ANALYTICS & TRENDS =====================
elif page == "📈 Analytics & Trends":
    st.title("📈 Analytics & Trends")
    if not audit_df.empty:
        c1, c2 = st.columns(2)
        with c1:
            st.subheader("Recovery Probability Distribution")
            ph = px.histogram(audit_df, x='recovery_probability', nbins=10, color='recovery_probability',
                color_continuous_scale=['#f43f5e','#f59e0b','#10b981'], range_color=[0,1])
            ph.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300, coloraxis_showscale=False)
            st.plotly_chart(ph, use_container_width=True)
        with c2:
            st.subheader("Amount vs Recovery Probability")
            m = audit_df.merge(payments_df[['razorpay_payment_id','amount']], left_on='payment_id', right_on='razorpay_payment_id')
            sc = px.scatter(m, x='amount', y='recovery_probability', color='failure_reason',
                color_discrete_sequence=['#f59e0b','#0ea5e9','#6366f1','#10b981','#f43f5e'], hover_data=['recommended_action'])
            sc.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=300)
            st.plotly_chart(sc, use_container_width=True)
        st.subheader("Failed Payments Over Time")
        daily = payments_df[payments_df['status']=='failed'].groupby(payments_df['created_at'].dt.date).size().reset_index()
        daily.columns = ['Date','Failures']
        ln = px.line(daily, x='Date', y='Failures', markers=True, color_discrete_sequence=['#a78bfa'])
        ln.update_layout(template='plotly_dark', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=0,r=0,t=10,b=0), height=280)
        st.plotly_chart(ln, use_container_width=True)
    else:
        st.info("Run the diagnosis agent to populate analytics.")

# ===================== AI AUDIT LOG =====================
elif page == "🔍 AI Audit Log":
    st.title("🔍 AI Decision Audit Log")
    st.markdown("Every AI decision with reasoning and probability. Proves auditability.")
    d = audit_df[['payment_id','failure_reason','recovery_probability','recommended_action','action_taken','result','escalated']].copy()
    d['escalated'] = d['escalated'].apply(lambda x: 'YES' if x==1 else 'NO')
    d['recovery_probability'] = d['recovery_probability'].apply(lambda x: f"{x*100:.0f}%")
    st.dataframe(d, use_container_width=True)

# ===================== ESCALATION QUEUE =====================
elif page == "🚨 Escalation Queue":
    st.title("🚨 Human Escalation Queue")
    esc = audit_df[audit_df['escalated']==1].copy()
    esc = esc.merge(payments_df[['razorpay_payment_id','amount','customer_email']], left_on='payment_id', right_on='razorpay_payment_id')
    if esc.empty:
        st.success("No high-value risky payments currently need human review.")
    else:
        st.warning(f"{len(esc)} payment(s) flagged for human intervention (high value + low AI confidence).")
        e = esc[['payment_id','amount','customer_email','failure_reason','recovery_probability','ai_analysis']].copy()
        e['recovery_probability'] = e['recovery_probability'].apply(lambda x: f"{x*100:.0f}%")
        st.dataframe(e, use_container_width=True)
        st.markdown("These are **not** auto-retried by the AI — a human agent should review before any recovery action, protecting merchant reputation.")

# ===================== RECOVERY ACTIONS =====================
elif page == "🔧 Recovery Actions":
    st.title("🔧 AI Recovery Actions")
    st.markdown("Pick a failed payment, then generate a real Razorpay recovery link.")
    conn = sqlite3.connect(DB)
    todo = pd.read_sql_query("SELECT razorpay_payment_id,amount,customer_email,failure_reason FROM payments WHERE status='failed' AND recovery_status='Analyzed'",conn)
    conn.close()
    if todo.empty:
        st.success("No pending recovery actions.")
    else:
        choice = st.selectbox("Select a failed payment to recover", todo['razorpay_payment_id'].tolist())
        row = todo[todo['razorpay_payment_id']==choice].iloc[0]
        st.write(f"**Amount:** Rs {row['amount']}  |  **Customer:** {row['customer_email']}  |  **Reason:** {row['failure_reason']}")
        if st.button("Generate Razorpay Recovery Link"):
            try:
                url = create_recovery_link(amount_inr=row['amount'],email=row['customer_email'],reference_id=choice)
                c2 = sqlite3.connect(DB)
                c2.execute("UPDATE payments SET recovery_status='Link Generated' WHERE razorpay_payment_id=?",(choice,))
                c2.execute("UPDATE audit_log SET action_taken='Generated Razorpay payment link',result='Link sent to customer' WHERE payment_id=?",(choice,))
                c2.commit(); c2.close()
                st.success("Recovery action executed on Razorpay!")
                st.markdown(f"**Live test payment link:** [{url}]({url})")
            except Exception as e:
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
        if st.button("Log Outreach Action"):
            c2 = sqlite3.connect(DB)
            c2.execute("UPDATE audit_log SET action_taken='Outreach message sent',result='Awaiting customer response' WHERE payment_id=?",(choice,))
            c2.commit(); c2.close()
            st.success("Outreach logged in the audit trail.")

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

# ===================== PAYMENT HISTORY =====================
elif page == "📜 Payment History":
    st.title("📜 All Payment Transactions")
    st.markdown("Raw data of all successful and failed payments.")
    st.dataframe(payments_df, use_container_width=True)