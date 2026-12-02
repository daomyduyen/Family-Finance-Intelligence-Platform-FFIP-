import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
from datetime import datetime, date
import os

st.set_page_config(
    page_title="FFIP — Kế hoạch Tài chính Gia đình",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.metric-card {
    background: #ffffff;
    border: 1px solid #E6E5E3;
    border-radius: 12px;
    padding: 20px 24px;
    margin: 6px 0;
    box-shadow: 0 1px 2px rgba(0,0,0,.04);
}
.metric-card .label { font-size: 13px; color: #7D7A75; font-weight: 500; margin-bottom: 4px; }
.metric-card .value { font-size: 28px; font-weight: 700; color: #2C2C2B; }
.metric-card .sub { font-size: 12px; color: #7D7A75; margin-top: 4px; }

.status-good  { color: #46A171; }
.status-warn  { color: #D5803B; }
.status-bad   { color: #E56458; }

.insight-card {
    border-left: 4px solid #2783DE;
    background: #E5F2FC;
    border-radius: 0 8px 8px 0;
    padding: 14px 18px;
    margin: 10px 0;
    font-size: 14px;
    color: #2C2C2B;
}
.insight-card.warn { border-left-color: #D5803B; background: #FBEBDE; }
.insight-card.good { border-left-color: #46A171; background: #E8F1EC; }
.insight-card.risk { border-left-color: #E56458; background: #FCE9E7; }

.section-title {
    font-size: 20px; font-weight: 700; color: #2C2C2B;
    margin: 32px 0 16px 0; padding-bottom: 8px;
    border-bottom: 2px solid #E6E5E3;
}
div[data-testid="stMetric"] {
    background: #F9F8F7;
    border: 1px solid #E6E5E3;
    border-radius: 10px;
    padding: 16px 20px;
}
</style>
""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────────────────────
def fmt(n, unit="₫"):
    if n >= 1_000_000_000:
        return f"{n/1_000_000_000:.2f} tỷ {unit}"
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f} tr {unit}"
    return f"{n:,.0f} {unit}"

def pct(n): return f"{n:.1f}%"

def status_color(val, good, warn):
    if val >= good: return "good"
    if val >= warn: return "warn"
    return "bad"

# ── Session state ─────────────────────────────────────────────────────────────
if "sessions" not in st.session_state:
    st.session_state.sessions = []
if "current" not in st.session_state:
    st.session_state.current = {}

# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR — Navigation
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 🏦 FFIP")
    st.markdown("**Family Finance Intelligence Platform**")
    st.divider()
    page = st.radio("Điều hướng", [
        "📋 Nhập số liệu",
        "📊 Phân tích & Chỉ số",
        "🎯 Mục tiêu tài chính",
        "🔮 Dự báo & Kịch bản",
        "📁 Lịch sử phân tích",
    ], label_visibility="collapsed")
    st.divider()
    st.markdown("**Phiên làm việc**")
    if st.session_state.sessions:
        st.success(f"✅ {len(st.session_state.sessions)} phân tích đã lưu")
    else:
        st.info("Chưa có phiên nào")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 1 — NHẬP SỐ LIỆU
# ══════════════════════════════════════════════════════════════════════════════
if page == "📋 Nhập số liệu":
    st.markdown("# 📋 Nhập số liệu tài chính")
    st.markdown("Nhập thông tin cho **kỳ phân tích** này (tháng/quý/năm).")

    with st.form("input_form"):
        col1, col2 = st.columns(2)

        with col1:
            st.markdown("### 💰 Thu nhập")
            period_label = st.text_input("Tên kỳ (ví dụ: Tháng 12/2026)", value=f"Tháng {datetime.now().month}/{datetime.now().year}")
            inc_salary   = st.number_input("Lương & thu nhập cố định (₫)", min_value=0, value=30_000_000, step=500_000, format="%d")
            inc_business = st.number_input("Kinh doanh / freelance (₫)",   min_value=0, value=0,          step=500_000, format="%d")
            inc_invest   = st.number_input("Thu từ đầu tư / cho thuê (₫)", min_value=0, value=0,          step=500_000, format="%d")
            inc_other    = st.number_input("Thu nhập khác (₫)",             min_value=0, value=0,          step=500_000, format="%d")

            st.markdown("### 🏠 Tài sản hiện có")
            asset_cash   = st.number_input("Tiền mặt / tiết kiệm (₫)", min_value=0, value=100_000_000, step=1_000_000, format="%d")
            asset_stock  = st.number_input("Cổ phiếu / quỹ (₫)",       min_value=0, value=0,           step=1_000_000, format="%d")
            asset_re     = st.number_input("Bất động sản (₫)",          min_value=0, value=0,           step=10_000_000, format="%d")
            asset_gold   = st.number_input("Vàng / tài sản khác (₫)",   min_value=0, value=0,           step=1_000_000, format="%d")

        with col2:
            st.markdown("### 💸 Chi tiêu")
            exp_house    = st.number_input("Nhà ở (thuê / điện nước / sửa chữa) (₫)", min_value=0, value=5_000_000,  step=500_000, format="%d")
            exp_food     = st.number_input("Ăn uống & sinh hoạt (₫)",                  min_value=0, value=8_000_000,  step=500_000, format="%d")
            exp_edu      = st.number_input("Giáo dục con cái (₫)",                     min_value=0, value=3_000_000,  step=500_000, format="%d")
            exp_health   = st.number_input("Y tế & bảo hiểm (₫)",                      min_value=0, value=1_000_000,  step=500_000, format="%d")
            exp_travel   = st.number_input("Đi lại & xăng xe (₫)",                     min_value=0, value=2_000_000,  step=500_000, format="%d")
            exp_entertain= st.number_input("Giải trí & mua sắm (₫)",                   min_value=0, value=2_000_000,  step=500_000, format="%d")
            exp_other    = st.number_input("Chi tiêu khác (₫)",                         min_value=0, value=1_000_000,  step=500_000, format="%d")

            st.markdown("### 🏦 Nợ")
            debt_mortgage= st.number_input("Vay mua nhà — dư nợ (₫)",         min_value=0, value=0, step=10_000_000, format="%d")
            debt_car     = st.number_input("Vay mua xe — dư nợ (₫)",          min_value=0, value=0, step=1_000_000,  format="%d")
            debt_other   = st.number_input("Nợ khác (tiêu dùng, cá nhân) (₫)",min_value=0, value=0, step=1_000_000,  format="%d")
            debt_payment = st.number_input("Trả nợ hàng tháng (₫)",           min_value=0, value=0, step=500_000,    format="%d")

            st.markdown("### 👨‍👩‍👧 Gia đình")
            members      = st.number_input("Số thành viên gia đình", min_value=1, max_value=10, value=3)
            notes        = st.text_area("Ghi chú (mục tiêu, sự kiện đặc biệt...)", placeholder="Ví dụ: Tháng này có chi phí đám cưới, dự định mua xe năm sau...")

        submitted = st.form_submit_button("✅ Lưu & Phân tích", use_container_width=True, type="primary")

    if submitted:
        total_income   = inc_salary + inc_business + inc_invest + inc_other
        total_expenses = exp_house + exp_food + exp_edu + exp_health + exp_travel + exp_entertain + exp_other
        total_assets   = asset_cash + asset_stock + asset_re + asset_gold
        total_debt     = debt_mortgage + debt_car + debt_other
        free_cash_flow = total_income - total_expenses - debt_payment
        savings        = max(0, free_cash_flow)
        savings_rate   = (savings / total_income * 100) if total_income > 0 else 0
        dti_ratio      = (debt_payment / total_income * 100) if total_income > 0 else 0
        net_worth      = total_assets - total_debt
        ef_months      = (asset_cash / total_expenses) if total_expenses > 0 else 0

        record = {
            "label": period_label,
            "date": str(date.today()),
            "income": {
                "salary": inc_salary, "business": inc_business,
                "invest": inc_invest, "other": inc_other, "total": total_income
            },
            "expenses": {
                "house": exp_house, "food": exp_food, "edu": exp_edu,
                "health": exp_health, "travel": exp_travel,
                "entertain": exp_entertain, "other": exp_other, "total": total_expenses
            },
            "assets": {
                "cash": asset_cash, "stock": asset_stock,
                "re": asset_re, "gold": asset_gold, "total": total_assets
            },
            "debt": {"mortgage": debt_mortgage, "car": debt_car,
                     "other": debt_other, "payment": debt_payment, "total": total_debt},
            "members": members, "notes": notes,
            "metrics": {
                "total_income": total_income,
                "total_expenses": total_expenses,
                "free_cash_flow": free_cash_flow,
                "savings": savings,
                "savings_rate": savings_rate,
                "dti_ratio": dti_ratio,
                "net_worth": net_worth,
                "ef_months": ef_months,
            }
        }
        st.session_state.current = record
        # save to history
        exists = [i for i, s in enumerate(st.session_state.sessions) if s["label"] == period_label]
        if exists:
            st.session_state.sessions[exists[0]] = record
        else:
            st.session_state.sessions.append(record)

        st.success(f"✅ Đã lưu phân tích **{period_label}**! Chuyển sang tab **📊 Phân tích & Chỉ số** để xem kết quả.")
        st.balloons()

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 2 — PHÂN TÍCH & CHỈ SỐ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📊 Phân tích & Chỉ số":
    st.markdown("# 📊 Phân tích tài chính")

    if not st.session_state.current:
        st.warning("⚠️ Chưa có dữ liệu. Vui lòng nhập số liệu ở tab **📋 Nhập số liệu** trước.")
        st.stop()

    d = st.session_state.current
    m = d["metrics"]
    inc = d["income"]
    exp = d["expenses"]
    ast = d["assets"]
    dbt = d["debt"]

    st.markdown(f"**Kỳ phân tích:** {d['label']}  •  Ngày: {d['date']}")
    st.divider()

    # ── KPI Cards ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">🔑 Chỉ số tài chính cốt lõi</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)

    sr  = m["savings_rate"]
    dti = m["dti_ratio"]
    ef  = m["ef_months"]
    nw  = m["net_worth"]

    with c1:
        color = "#46A171" if sr >= 20 else "#D5803B" if sr >= 10 else "#E56458"
        st.metric("💚 Tỷ lệ tiết kiệm", pct(sr), "Mục tiêu ≥ 20%")
    with c2:
        color = "#46A171" if dti <= 30 else "#D5803B" if dti <= 43 else "#E56458"
        st.metric("🏦 Tỷ lệ Nợ/Thu nhập", pct(dti), "Mục tiêu < 36%")
    with c3:
        color = "#46A171" if ef >= 6 else "#D5803B" if ef >= 3 else "#E56458"
        st.metric("🛡️ Quỹ khẩn cấp", f"{ef:.1f} tháng", "Mục tiêu ≥ 6 tháng")
    with c4:
        st.metric("📈 Tài sản ròng", fmt(nw), "Tài sản − Nợ")

    c5, c6, c7, c8 = st.columns(4)
    with c5:
        st.metric("💰 Thu nhập tổng", fmt(m["total_income"]))
    with c6:
        st.metric("💸 Chi tiêu tổng", fmt(m["total_expenses"]))
    with c7:
        fcf = m["free_cash_flow"]
        st.metric("💵 Dòng tiền tự do", fmt(fcf), "Thu − Chi − Trả nợ")
    with c8:
        per_cap = m["total_income"] / d["members"] if d["members"] > 0 else 0
        st.metric("👤 Thu nhập bình quân", fmt(per_cap), f"{d['members']} người")

    # ── Insights ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">💡 Nhận xét tự động</div>', unsafe_allow_html=True)
    insights = []

    if sr < 10:
        insights.append(("risk", f"🚨 Tỷ lệ tiết kiệm chỉ {pct(sr)} — rất thấp. Mục tiêu tối thiểu 10%, lý tưởng 20%. Cần rà soát các khoản chi tiêu không thiết yếu."))
    elif sr < 20:
        insights.append(("warn", f"⚠️ Tỷ lệ tiết kiệm {pct(sr)} — đang ở mức trung bình. Hãy cố gắng đẩy lên 20%."))
    else:
        insights.append(("good", f"✅ Tỷ lệ tiết kiệm {pct(sr)} — rất tốt! Bạn đang xây dựng tài sản hiệu quả."))

    if dti > 43:
        insights.append(("risk", f"🚨 Tỷ lệ nợ/thu nhập {pct(dti)} — nguy hiểm. Phần lớn thu nhập đang dùng để trả nợ, cần ưu tiên giảm nợ gấp."))
    elif dti > 36:
        insights.append(("warn", f"⚠️ Tỷ lệ nợ/thu nhập {pct(dti)} — hơi cao. Nên tránh vay thêm và tập trung trả nợ."))
    elif dti > 0:
        insights.append(("good", f"✅ Tỷ lệ nợ/thu nhập {pct(dti)} — ở mức an toàn."))

    if ef < 3:
        insights.append(("risk", f"🚨 Quỹ khẩn cấp chỉ đủ {ef:.1f} tháng — rất mỏng. Nếu mất việc hoặc có sự cố, gia đình sẽ gặp khó ngay. Ưu tiên tích lũy quỹ này trước mọi đầu tư."))
    elif ef < 6:
        insights.append(("warn", f"⚠️ Quỹ khẩn cấp {ef:.1f} tháng — chưa đủ 6 tháng. Tiếp tục tích lũy."))
    else:
        insights.append(("good", f"✅ Quỹ khẩn cấp {ef:.1f} tháng — an toàn. Có thể bắt đầu nghĩ đến đầu tư thêm."))

    if exp["entertain"] / m["total_income"] > 0.15 and m["total_income"] > 0:
        insights.append(("warn", f"⚠️ Chi giải trí & mua sắm chiếm {pct(exp['entertain']/m['total_income']*100)} thu nhập — hơi cao."))

    if ast["stock"] == 0 and ast["re"] == 0 and nw > 500_000_000:
        insights.append(("warn", "💡 Tài sản ròng khá tốt nhưng toàn bộ ở tiền mặt. Hãy cân nhắc đa dạng hóa đầu tư để bảo vệ sức mua."))

    for kind, text in insights:
        st.markdown(f'<div class="insight-card {kind}">{text}</div>', unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────
    st.markdown('<div class="section-title">📈 Biểu đồ phân tích</div>', unsafe_allow_html=True)
    col_l, col_r = st.columns(2)

    with col_l:
        # Cashflow waterfall
        cats  = ["Thu nhập", "Nhà ở", "Ăn uống", "Giáo dục", "Y tế", "Đi lại", "Giải trí", "Khác", "Trả nợ", "Tiết kiệm"]
        vals  = [
            m["total_income"],
            -exp["house"], -exp["food"], -exp["edu"],
            -exp["health"], -exp["travel"], -exp["entertain"], -exp["other"],
            -dbt["payment"],
            m["savings"]
        ]
        colors = ["#2783DE" if v > 0 else "#E56458" for v in vals]
        colors[-1] = "#46A171"

        fig_wf = go.Figure(go.Bar(
            x=cats, y=[abs(v)/1e6 for v in vals],
            marker_color=colors,
            text=[f"{abs(v)/1e6:.1f}tr" for v in vals],
            textposition="outside"
        ))
        fig_wf.update_layout(
            title="Dòng tiền tháng (triệu ₫)",
            height=380, plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter", size=12),
            showlegend=False,
            margin=dict(t=50, b=20)
        )
        st.plotly_chart(fig_wf, use_container_width=True)

    with col_r:
        # Chi tiêu donut
        exp_labels = ["Nhà ở", "Ăn uống", "Giáo dục", "Y tế", "Đi lại", "Giải trí", "Khác"]
        exp_values = [exp["house"], exp["food"], exp["edu"], exp["health"], exp["travel"], exp["entertain"], exp["other"]]
        exp_values = [v for v in exp_values if v > 0]
        exp_labels = [l for l, v in zip(exp_labels, [exp["house"], exp["food"], exp["edu"], exp["health"], exp["travel"], exp["entertain"], exp["other"]]) if v > 0]

        fig_pie = go.Figure(go.Pie(
            labels=exp_labels, values=exp_values,
            hole=0.5,
            marker_colors=["#5E9FE8","#EAC26B","#72BC8F","#BF8EDA","#DE9255","#DF84A8","#4FB9C9"],
            textinfo="label+percent"
        ))
        fig_pie.update_layout(
            title="Cơ cấu chi tiêu",
            height=380, paper_bgcolor="#FFFFFF",
            font=dict(family="Inter", size=12),
            margin=dict(t=50, b=20)
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # Tài sản vs Nợ
    col_l2, col_r2 = st.columns(2)
    with col_l2:
        fig_net = go.Figure()
        fig_net.add_trace(go.Bar(name="Tài sản", x=["Tiền mặt","Cổ phiếu","Bất động sản","Vàng/Khác"],
            y=[v/1e6 for v in [ast["cash"], ast["stock"], ast["re"], ast["gold"]]],
            marker_color="#2783DE"))
        fig_net.add_trace(go.Bar(name="Nợ", x=["Vay nhà","Vay xe","Nợ khác"],
            y=[v/1e6 for v in [dbt["mortgage"], dbt["car"], dbt["other"]]],
            marker_color="#E56458"))
        fig_net.update_layout(title="Tài sản & Nợ (triệu ₫)", barmode="group",
            height=320, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
            font=dict(family="Inter", size=12), margin=dict(t=50, b=20))
        st.plotly_chart(fig_net, use_container_width=True)

    with col_r2:
        # 50/30/20 benchmark
        needs_pct   = (exp["house"] + exp["food"] + exp["health"] + exp["travel"]) / m["total_income"] * 100 if m["total_income"] > 0 else 0
        wants_pct   = (exp["entertain"] + exp["other"]) / m["total_income"] * 100 if m["total_income"] > 0 else 0
        savings_pct = sr

        fig_rule = go.Figure()
        cats_r = ["Nhu cầu thiết yếu", "Mong muốn", "Tiết kiệm/Đầu tư"]
        actual = [needs_pct, wants_pct, savings_pct]
        target = [50, 30, 20]
        fig_rule.add_trace(go.Bar(name="Thực tế (%)", x=cats_r, y=actual,
            marker_color=["#5E9FE8","#EAC26B","#72BC8F"], text=[f"{v:.1f}%" for v in actual], textposition="outside"))
        fig_rule.add_trace(go.Bar(name="Mục tiêu 50/30/20 (%)", x=cats_r, y=target,
            marker_color=["rgba(94,159,232,0.3)","rgba(234,194,107,0.3)","rgba(114,188,143,0.3)"],
            text=[f"{v}%" for v in target], textposition="outside"))
        fig_rule.update_layout(title="So sánh quy tắc 50/30/20", barmode="group",
            height=320, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
            font=dict(family="Inter", size=12), margin=dict(t=50, b=20))
        st.plotly_chart(fig_rule, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 3 — MỤC TIÊU TÀI CHÍNH
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🎯 Mục tiêu tài chính":
    st.markdown("# 🎯 Lập kế hoạch mục tiêu")

    if not st.session_state.current:
        st.warning("⚠️ Nhập số liệu trước ở tab **📋 Nhập số liệu**.")
        st.stop()

    m = st.session_state.current["metrics"]
    monthly_saving = m["savings"]

    st.markdown(f"💵 Dựa trên dữ liệu hiện tại, bạn có thể tiết kiệm **{fmt(monthly_saving)}/tháng**.")
    st.divider()

    with st.expander("➕ Thêm mục tiêu tài chính", expanded=True):
        col1, col2, col3 = st.columns(3)
        with col1:
            goal_name   = st.text_input("Tên mục tiêu", placeholder="Mua nhà, Học phí con, Hưu trí...")
            goal_type   = st.selectbox("Loại mục tiêu", ["🏠 Mua nhà","🚗 Mua xe","🎓 Học phí","✈️ Du lịch","👴 Hưu trí","🛡️ Quỹ khẩn cấp","💡 Khác"])
        with col2:
            goal_amount = st.number_input("Số tiền cần (₫)", min_value=0, value=500_000_000, step=10_000_000, format="%d")
            goal_saved  = st.number_input("Đã có sẵn (₫)", min_value=0, value=0, step=1_000_000, format="%d")
        with col3:
            goal_years  = st.slider("Thời hạn (năm)", 1, 30, 5)
            annual_rate = st.slider("Lãi suất tiết kiệm (%/năm)", 0.0, 12.0, 6.0, 0.5)

        if st.button("📐 Tính kế hoạch", type="primary"):
            needed      = goal_amount - goal_saved
            r_monthly   = annual_rate / 100 / 12
            n_months    = goal_years * 12
            if r_monthly > 0:
                pmt = needed * r_monthly / ((1 + r_monthly)**n_months - 1)
            else:
                pmt = needed / n_months

            feasibility = "✅ Khả thi" if pmt <= monthly_saving else "⚠️ Cần điều chỉnh" if pmt <= monthly_saving * 1.3 else "❌ Cần xem lại"
            gap = pmt - monthly_saving

            st.divider()
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("🎯 Tổng cần tích lũy", fmt(needed))
            c2.metric("📅 Tiết kiệm/tháng cần", fmt(pmt))
            c3.metric("💰 Bạn có thể tiết kiệm", fmt(monthly_saving))
            c4.metric("📊 Tình trạng", feasibility)

            if pmt > monthly_saving:
                st.markdown(f'<div class="insight-card warn">⚠️ Bạn cần thêm <b>{fmt(gap)}/tháng</b> để đạt mục tiêu. Hãy cân nhắc: kéo dài thời gian, tăng thu nhập, hoặc điều chỉnh số tiền mục tiêu.</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="insight-card good">✅ Mục tiêu hoàn toàn khả thi! Bạn còn dư <b>{fmt(monthly_saving - pmt)}/tháng</b> để phân bổ cho mục tiêu khác.</div>', unsafe_allow_html=True)

            # Progress chart
            balances = [goal_saved]
            for i in range(n_months):
                new_bal = balances[-1] * (1 + r_monthly) + pmt
                balances.append(min(new_bal, goal_amount))

            months_list = list(range(0, n_months + 1))
            fig_goal = go.Figure()
            fig_goal.add_trace(go.Scatter(x=months_list, y=[b/1e6 for b in balances],
                mode="lines", fill="tozeroy", name="Số dư tích lũy",
                line=dict(color="#2783DE", width=2.5),
                fillcolor="rgba(39,131,222,0.12)"))
            fig_goal.add_hline(y=goal_amount/1e6, line_dash="dash", line_color="#46A171",
                annotation_text=f"Mục tiêu: {fmt(goal_amount)}", annotation_position="top right")
            fig_goal.update_layout(
                title=f"Lộ trình tích lũy: {goal_name or 'Mục tiêu'}",
                xaxis_title="Tháng", yaxis_title="Số dư (triệu ₫)",
                height=360, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
                font=dict(family="Inter", size=12), margin=dict(t=50, b=40)
            )
            st.plotly_chart(fig_goal, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 4 — DỰ BÁO & KỊCH BẢN
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔮 Dự báo & Kịch bản":
    st.markdown("# 🔮 Dự báo dòng tiền & Phân tích kịch bản")

    if not st.session_state.current:
        st.warning("⚠️ Nhập số liệu trước ở tab **📋 Nhập số liệu**.")
        st.stop()

    d = st.session_state.current
    m = d["metrics"]

    # ── Forecast simple ────────────────────────────────────────────────────
    st.markdown("### 📈 Dự báo tài sản ròng (12 tháng)")
    col1, col2, col3 = st.columns(3)
    with col1:
        inc_growth = st.slider("Tăng trưởng thu nhập (%/tháng)", -5.0, 10.0, 0.5, 0.1)
    with col2:
        exp_growth = st.slider("Tăng chi tiêu (%/tháng)", 0.0, 10.0, 1.0, 0.1)
    with col3:
        inv_return = st.slider("Lợi nhuận đầu tư (%/năm)", 0.0, 20.0, 7.0, 0.5)

    months = 12
    nw_base    = m["net_worth"]
    inc_now    = m["total_income"]
    exp_now    = m["total_expenses"]
    debt_pmt   = d["debt"]["payment"]
    invest_now = d["assets"]["stock"]

    nw_list, inc_list, exp_list, sav_list = [nw_base], [inc_now], [exp_now], []
    for i in range(1, months + 1):
        inc_i = inc_list[-1] * (1 + inc_growth / 100)
        exp_i = exp_list[-1] * (1 + exp_growth / 100)
        sav_i = max(0, inc_i - exp_i - debt_pmt)
        nw_i  = nw_list[-1] + sav_i + invest_now * (inv_return / 100 / 12)
        nw_list.append(nw_i)
        inc_list.append(inc_i)
        exp_list.append(exp_i)
        sav_list.append(sav_i)

    month_labels = [f"T+{i}" for i in range(months + 1)]
    fig_fc = make_subplots(rows=1, cols=2,
        subplot_titles=("Tài sản ròng dự báo (triệu ₫)", "Thu nhập vs Chi tiêu (triệu ₫)"))
    fig_fc.add_trace(go.Scatter(x=month_labels, y=[v/1e6 for v in nw_list],
        mode="lines+markers", name="Tài sản ròng",
        line=dict(color="#2783DE", width=2.5)), row=1, col=1)
    fig_fc.add_trace(go.Scatter(x=month_labels, y=[v/1e6 for v in inc_list],
        mode="lines", name="Thu nhập", line=dict(color="#46A171", width=2)), row=1, col=2)
    fig_fc.add_trace(go.Scatter(x=month_labels[1:], y=[v/1e6 for v in exp_list[1:]],
        mode="lines", name="Chi tiêu", line=dict(color="#E56458", width=2, dash="dot")), row=1, col=2)
    fig_fc.update_layout(height=360, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
        font=dict(family="Inter", size=12), margin=dict(t=60, b=20))
    st.plotly_chart(fig_fc, use_container_width=True)

    proj_nw = nw_list[-1]
    proj_sav = sum(sav_list)
    col_a, col_b, col_c = st.columns(3)
    col_a.metric("📈 Tài sản ròng sau 12 tháng", fmt(proj_nw), f"+{fmt(proj_nw - nw_base)}")
    col_b.metric("💰 Tổng tiết kiệm dự kiến", fmt(proj_sav))
    col_c.metric("📊 Tài sản ròng hiện tại", fmt(nw_base))

    # ── What-if ────────────────────────────────────────────────────────────
    st.divider()
    st.markdown("### 🧮 Phân tích kịch bản What-If")
    scenario = st.selectbox("Chọn kịch bản", [
        "🏠 Mua nhà với vay ngân hàng",
        "🚗 Mua xe trả góp",
        "👶 Sinh thêm con",
        "😮 Mất việc / giảm thu nhập",
        "📈 Tăng lương đột biến",
        "💉 Chi phí y tế lớn",
    ])

    if scenario == "🏠 Mua nhà với vay ngân hàng":
        col1, col2 = st.columns(2)
        with col1:
            house_price  = st.number_input("Giá nhà (₫)", min_value=0, value=3_000_000_000, step=100_000_000, format="%d")
            down_pct     = st.slider("Tỷ lệ trả trước (%)", 10, 70, 30)
            loan_years   = st.slider("Thời hạn vay (năm)", 5, 25, 20)
            interest_pct = st.slider("Lãi suất vay (%/năm)", 7.0, 14.0, 10.5, 0.5)
        with col2:
            down = house_price * down_pct / 100
            loan = house_price - down
            r    = interest_pct / 100 / 12
            n    = loan_years * 12
            pmt_loan = loan * r * (1+r)**n / ((1+r)**n - 1)
            new_dti = (debt_pmt + pmt_loan) / m["total_income"] * 100 if m["total_income"] > 0 else 0
            new_fcf = m["free_cash_flow"] - pmt_loan
            new_sr  = max(0, new_fcf) / m["total_income"] * 100 if m["total_income"] > 0 else 0

            st.markdown("**Tác động tài chính:**")
            st.metric("Trả trước", fmt(down))
            st.metric("Dư nợ vay", fmt(loan))
            st.metric("Trả góp hàng tháng", fmt(pmt_loan))
            status = "✅ An toàn" if new_dti < 36 else "⚠️ Căng" if new_dti < 43 else "❌ Nguy hiểm"
            st.metric("Tỷ lệ Nợ/Thu nhập mới", f"{new_dti:.1f}% {status}")
            st.metric("Dòng tiền tự do mới", fmt(new_fcf))
            if down > d["assets"]["cash"]:
                st.error(f"⚠️ Tiền mặt hiện có {fmt(d['assets']['cash'])} — KHÔNG đủ trả trước {fmt(down)}!")

    elif scenario == "😮 Mất việc / giảm thu nhập":
        reduction = st.slider("Thu nhập giảm bao nhiêu % ?", 10, 100, 50)
        new_inc = m["total_income"] * (1 - reduction / 100)
        new_fcf = new_inc - m["total_expenses"] - debt_pmt
        runway  = d["assets"]["cash"] / m["total_expenses"] if m["total_expenses"] > 0 else 0

        c1, c2, c3 = st.columns(3)
        c1.metric("Thu nhập còn lại", fmt(new_inc), f"-{reduction}%")
        c2.metric("Dòng tiền tự do", fmt(new_fcf), "Âm = cần rút tiết kiệm" if new_fcf < 0 else "")
        c3.metric("Tiền mặt đủ sống", f"{runway:.1f} tháng")

        if new_fcf < 0:
            burn = abs(new_fcf)
            months_left = d["assets"]["cash"] / burn if burn > 0 else 999
            st.markdown(f'<div class="insight-card risk">🚨 Với thu nhập giảm {reduction}%, mỗi tháng bạn cần rút <b>{fmt(burn)}</b> từ tiết kiệm. Tiền mặt hiện tại đủ cầm cự <b>{months_left:.1f} tháng</b>.</div>', unsafe_allow_html=True)

    elif scenario == "👶 Sinh thêm con":
        extra_monthly = st.number_input("Chi phí thêm hàng tháng ước tính (₫)", min_value=0, value=5_000_000, step=500_000, format="%d")
        years_ahead   = st.slider("Dự kiến thêm bao nhiêu năm nữa?", 0, 5, 1)
        new_exp  = m["total_expenses"] + extra_monthly
        new_fcf  = m["total_income"] - new_exp - debt_pmt
        new_sr   = max(0, new_fcf) / m["total_income"] * 100 if m["total_income"] > 0 else 0
        cost_18y = extra_monthly * 12 * 18

        c1, c2, c3 = st.columns(3)
        c1.metric("Chi tiêu tháng mới", fmt(new_exp), f"+{fmt(extra_monthly)}")
        c2.metric("Tiết kiệm/tháng mới", fmt(max(0, new_fcf)))
        c3.metric("Tỷ lệ tiết kiệm mới", pct(new_sr))
        st.info(f"💡 Chi phí nuôi con đến 18 tuổi ước tính: **{fmt(cost_18y)}** (chưa tính lạm phát)")

# ══════════════════════════════════════════════════════════════════════════════
# PAGE 5 — LỊCH SỬ
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📁 Lịch sử phân tích":
    st.markdown("# 📁 Lịch sử phân tích")

    if not st.session_state.sessions:
        st.info("Chưa có phiên phân tích nào. Hãy nhập dữ liệu ở **📋 Nhập số liệu**.")
        st.stop()

    # Timeline table
    rows = []
    for s in st.session_state.sessions:
        mm = s["metrics"]
        rows.append({
            "Kỳ": s["label"],
            "Ngày": s["date"],
            "Thu nhập": fmt(mm["total_income"]),
            "Chi tiêu": fmt(mm["total_expenses"]),
            "Tiết kiệm": fmt(mm["savings"]),
            "Tiết kiệm (%)": pct(mm["savings_rate"]),
            "Nợ/TN (%)": pct(mm["dti_ratio"]),
            "Quỹ KCap (tháng)": f"{mm['ef_months']:.1f}",
            "Tài sản ròng": fmt(mm["net_worth"]),
        })
    df = pd.DataFrame(rows)
    st.dataframe(df, use_container_width=True, hide_index=True)

    if len(st.session_state.sessions) >= 2:
        st.divider()
        st.markdown("### 📊 Xu hướng theo thời gian")
        labels   = [s["label"] for s in st.session_state.sessions]
        inc_data = [s["metrics"]["total_income"]/1e6 for s in st.session_state.sessions]
        exp_data = [s["metrics"]["total_expenses"]/1e6 for s in st.session_state.sessions]
        sav_data = [s["metrics"]["savings"]/1e6 for s in st.session_state.sessions]
        nw_data  = [s["metrics"]["net_worth"]/1e6 for s in st.session_state.sessions]

        fig_trend = make_subplots(rows=1, cols=2,
            subplot_titles=("Thu nhập / Chi tiêu / Tiết kiệm (triệu ₫)", "Tài sản ròng (triệu ₫)"))
        fig_trend.add_trace(go.Scatter(x=labels, y=inc_data, name="Thu nhập", line=dict(color="#46A171", width=2.5)), row=1, col=1)
        fig_trend.add_trace(go.Scatter(x=labels, y=exp_data, name="Chi tiêu", line=dict(color="#E56458", width=2.5, dash="dot")), row=1, col=1)
        fig_trend.add_trace(go.Scatter(x=labels, y=sav_data, name="Tiết kiệm", line=dict(color="#2783DE", width=2.5)), row=1, col=1)
        fig_trend.add_trace(go.Scatter(x=labels, y=nw_data, name="Tài sản ròng",
            fill="tozeroy", fillcolor="rgba(39,131,222,0.1)", line=dict(color="#2783DE", width=2.5)), row=1, col=2)
        fig_trend.update_layout(height=360, plot_bgcolor="#FFFFFF", paper_bgcolor="#FFFFFF",
            font=dict(family="Inter", size=12), margin=dict(t=60, b=20))
        st.plotly_chart(fig_trend, use_container_width=True)

    # Export JSON
    st.divider()
    st.markdown("### 💾 Xuất dữ liệu")
    json_data = json.dumps(st.session_state.sessions, ensure_ascii=False, indent=2)
    st.download_button("⬇️ Tải xuống toàn bộ lịch sử (JSON)", data=json_data,
        file_name="ffip_history.json", mime="application/json")
