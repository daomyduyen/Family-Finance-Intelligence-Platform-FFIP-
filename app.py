import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, date

st.set_page_config(page_title="FFIP", page_icon="🏦", layout="wide", initial_sidebar_state="expanded")

CSS = "<style>@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');html,body,[class*=css]{font-family:'Inter',sans-serif;}[data-testid=stSidebar]{background:#0F172A!important;border-right:1px solid #1E293B;}[data-testid=stSidebar] *{color:#CBD5E1!important;}.main .block-container{padding:2rem 2.5rem 4rem;max-width:1300px;}.ph{background:linear-gradient(135deg,#0F172A,#1E3A5F);border-radius:16px;padding:32px 36px;margin-bottom:28px;position:relative;overflow:hidden;}.ph h1{color:#fff;font-size:26px;font-weight:700;margin:0 0 6px;}.ph p{color:#94A3B8;font-size:14px;margin:0;}.ph .badge{display:inline-block;background:rgba(39,131,222,.2);border:1px solid rgba(39,131,222,.4);color:#60A5FA;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;margin-bottom:10px;text-transform:uppercase;letter-spacing:.5px;}.sl{font-size:11px;font-weight:700;color:#94A3B8;letter-spacing:1.2px;text-transform:uppercase;margin:32px 0 14px;}.kpi{background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:20px 22px 16px;position:relative;transition:box-shadow .2s,transform .2s;}.kpi:hover{box-shadow:0 8px 24px rgba(0,0,0,.08);transform:translateY(-1px);}.kpi .ico{width:38px;height:38px;border-radius:9px;display:flex;align-items:center;justify-content:center;font-size:17px;margin-bottom:10px;}.kpi .lbl{font-size:12px;font-weight:600;color:#64748B;margin-bottom:4px;}.kpi .val{font-size:23px;font-weight:800;color:#0F172A;line-height:1.1;}.kpi .sub{font-size:12px;color:#94A3B8;margin-top:5px;}.kpi .bar{height:4px;border-radius:2px;background:#F1F5F9;margin-top:12px;overflow:hidden;}.kpi .bf{height:100%;border-radius:2px;}.kpi .dot{position:absolute;top:18px;right:18px;width:8px;height:8px;border-radius:50%;}.ins{background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:16px 18px;margin-bottom:10px;}.ins .it{font-size:14px;font-weight:600;color:#0F172A;margin-bottom:3px;}.ins .ix{font-size:13px;color:#475569;line-height:1.55;}.ins .ia{font-size:12px;font-weight:600;color:#2563EB;margin-top:6px;}.ins.good{border-left:3px solid #22C55E;}.ins.warn{border-left:3px solid #F59E0B;background:#FFFBEB;}.ins.bad{border-left:3px solid #EF4444;background:#FFF5F5;}.eb{background:#F0F9FF;border:1px solid #BAE6FD;border-radius:10px;padding:14px 16px;margin-bottom:14px;}.eh{font-size:13px;font-weight:700;color:#0369A1;margin-bottom:6px;}.ex{font-size:13px;color:#0C4A6E;line-height:1.6;}.ef2{background:#E0F2FE;border-radius:6px;padding:8px 12px;margin-top:8px;font-family:monospace;font-size:12px;color:#0369A1;}.gr{display:flex;gap:10px;align-items:center;margin:7px 0;}.gl{font-size:13px;color:#475569;width:170px;flex-shrink:0;}.gt{flex:1;height:8px;background:#F1F5F9;border-radius:4px;overflow:hidden;}.gf{height:100%;border-radius:4px;}.gv{font-size:13px;font-weight:600;width:90px;text-align:right;}.ct{width:100%;border-collapse:collapse;font-size:13px;}.ct th{background:#F8FAFC;color:#64748B;font-weight:600;padding:10px 14px;text-align:left;border-bottom:2px solid #E2E8F0;}.ct td{padding:10px 14px;border-bottom:1px solid #F1F5F9;color:#0F172A;}.ct tr:last-child td{border-bottom:none;}.rc{background:#fff;border:1px solid #E2E8F0;border-radius:12px;padding:20px;text-align:center;}.rc .ri{font-size:28px;margin-bottom:8px;}.rc .rl{font-size:12px;color:#64748B;font-weight:600;margin-bottom:4px;}.rc .rv{font-size:21px;font-weight:800;}.rc .rs{font-size:12px;color:#94A3B8;margin-top:4px;}div[data-testid=stFormSubmitButton]>button{background:linear-gradient(135deg,#1D4ED8,#2563EB)!important;color:#fff!important;border:none!important;border-radius:10px!important;padding:14px!important;font-size:15px!important;font-weight:600!important;width:100%!important;box-shadow:0 4px 14px rgba(37,99,235,.3)!important;cursor:pointer!important;}div[data-testid=stMetric]{display:none;}</style>"
st.markdown(CSS, unsafe_allow_html=True)


def fmt(n, dec=1):
    if n is None: return "—"
    neg = n < 0; n = abs(n)
    if n >= 1_000_000_000: s = f"{n/1e9:.{dec}f} tỷ"
    elif n >= 1_000_000:   s = f"{n/1e6:.{dec}f} tr"
    elif n >= 1_000:       s = f"{n/1e3:.0f}k"
    else:                  s = f"{n:.0f}"
    return f"-{s} ₫" if neg else f"{s} ₫"

def pct(n, d=1): return f"{n:.{d}f}%"
def h3(v,g,w):  return "#22C55E" if v>=g else "#F59E0B" if v>=w else "#EF4444"

PL = dict(plot_bgcolor="#fff", paper_bgcolor="#fff",
    font=dict(family="Inter,sans-serif", size=12, color="#374151"),
    margin=dict(t=52,b=36,l=16,r=16),
    xaxis=dict(showgrid=False, linecolor="#E2E8F0", tickfont=dict(size=11)),
    yaxis=dict(gridcolor="#F1F5F9", linecolor="#E2E8F0", tickfont=dict(size=11)),
    hoverlabel=dict(bgcolor="#0F172A", font_color="#fff", font_size=12),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                font=dict(size=11), bgcolor="rgba(0,0,0,0)"))

if "sessions" not in st.session_state: st.session_state.sessions = []
if "current"  not in st.session_state: st.session_state.current  = {}

with st.sidebar:
    st.markdown('<div style="padding:20px 16px 8px;"><div style="font-size:22px;font-weight:800;color:#F1F5F9;">🏦 FFIP</div><div style="font-size:11px;color:#64748B;text-transform:uppercase;letter-spacing:.5px;margin-top:2px;">Family Finance Intelligence</div></div>', unsafe_allow_html=True)
    st.divider()
    page = st.radio("", ["📋  Nhập số liệu","📊  Phân tích & Chỉ số","🎯  Mục tiêu tài chính","🔮  Dự báo & Kịch bản","📁  Lịch sử phân tích"], label_visibility="collapsed")
    st.divider()
    n = len(st.session_state.sessions)
    if n:
        st.markdown(f'<div style="background:#1E293B;border-radius:10px;padding:14px 16px;margin-bottom:10px;"><div style="font-size:11px;color:#64748B;text-transform:uppercase;letter-spacing:.5px;margin-bottom:6px;">Phiên làm việc</div><div style="font-size:24px;font-weight:800;color:#60A5FA;">{n}</div><div style="font-size:12px;color:#94A3B8;">kỳ đã phân tích</div></div>', unsafe_allow_html=True)
    if st.session_state.current:
        cur = st.session_state.current
        st.markdown(f'<div style="background:#1E293B;border-radius:10px;padding:14px 16px;"><div style="font-size:11px;color:#64748B;text-transform:uppercase;margin-bottom:6px;">Kỳ hiện tại</div><div style="font-size:13px;font-weight:600;color:#E2E8F0;">{cur["label"]}</div><div style="font-size:12px;color:#94A3B8;margin-top:4px;">{fmt(cur["metrics"]["net_worth"])} tài sản ròng</div></div>', unsafe_allow_html=True)

# ══ P1 ══
if "Nhập" in page:
    st.markdown('<div class="ph"><div class="badge">Bước 1</div><h1>📋 Nhập số liệu tài chính</h1><p>Điền đầy đủ để hệ thống phân tích và xây dựng chiến lược tài chính cho gia đình bạn.</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="eb"><div class="eh">💡 Hướng dẫn</div><div class="ex">Nhập số liệu cho <strong>một kỳ</strong> (thường 1 tháng). Có thể nhập nhiều kỳ để theo dõi xu hướng. Hệ thống tự tính 8 chỉ số cốt lõi và đưa ra nhận xét cá nhân hoá.</div></div>', unsafe_allow_html=True)
    with st.form("f1"):
        period = st.text_input("Tên kỳ phân tích", value=f"Tháng {__import__('datetime').datetime.now().month}/{__import__('datetime').datetime.now().year}")
        cl, cr = st.columns(2, gap="large")
        with cl:
            st.markdown("#### 💰 Thu nhập")
            inc_s = st.number_input("Lương & thu nhập cố định (₫)", min_value=0, value=30_000_000, step=500_000, format="%d", help="Lương net sau thuế, phụ cấp, thưởng định kỳ")
            inc_b = st.number_input("Kinh doanh / Freelance / Làm thêm (₫)", min_value=0, value=0, step=500_000, format="%d", help="Doanh thu từ kinh doanh riêng, bán hàng online, dạy học...")
            inc_i = st.number_input("Đầu tư / Cho thuê tài sản (₫)", min_value=0, value=0, step=500_000, format="%d", help="Cổ tức, lãi tiết kiệm, tiền thuê nhà/xe...")
            inc_o = st.number_input("Thu nhập khác (₫)", min_value=0, value=0, step=500_000, format="%d", help="Trợ cấp, quà tặng, hoàn thuế...")
            st.divider()
            st.markdown("#### 🏦 Tài sản hiện có")
            a_cash  = st.number_input("💵 Tiền mặt & Tiết kiệm ngân hàng (₫)", min_value=0, value=100_000_000, step=1_000_000, format="%d", help="Tiền mặt tại nhà + số dư ngân hàng + sổ tiết kiệm")
            a_stock = st.number_input("📈 Cổ phiếu / Quỹ đầu tư (₫)", min_value=0, value=0, step=1_000_000, format="%d", help="Giá trị thị trường hiện tại của danh mục chứng khoán, ETF")
            a_re    = st.number_input("🏠 Bất động sản (₫)", min_value=0, value=0, step=10_000_000, format="%d", help="Giá trị thị trường ước tính của nhà, đất bạn sở hữu")
            a_gold  = st.number_input("🥇 Vàng & Tài sản khác (₫)", min_value=0, value=0, step=1_000_000, format="%d", help="Vàng miếng, xe cộ có giá trị...")
            st.divider()
            st.markdown("#### 👨‍👩‍👧 Gia đình")
            members = st.number_input("Số thành viên gia đình", min_value=1, max_value=12, value=3, help="Tính cả người phụ thuộc")
            notes   = st.text_area("📝 Ghi chú kỳ này", placeholder="Sự kiện đặc biệt, quyết định tài chính lớn...")
        with cr:
            st.markdown("#### 💸 Chi tiêu (phân loại theo 7 nhóm chuẩn)")
            e_house = st.number_input("🏠 Nhà ở — thuê/điện nước/sửa chữa (₫)", min_value=0, value=5_000_000, step=500_000, format="%d", help="Tiền thuê hoặc lãi vay, điện nước gas internet, sửa chữa nhỏ")
            e_food  = st.number_input("🍚 Ăn uống & Sinh hoạt hàng ngày (₫)", min_value=0, value=8_000_000, step=500_000, format="%d", help="Chợ, siêu thị, ăn ngoài, đồ dùng hàng ngày")
            e_edu   = st.number_input("🎓 Giáo dục — học phí, sách vở (₫)", min_value=0, value=3_000_000, step=500_000, format="%d", help="Học phí, học thêm, khóa học online, sách")
            e_hlth  = st.number_input("🏥 Y tế & Bảo hiểm (₫)", min_value=0, value=1_000_000, step=500_000, format="%d", help="Khám chữa bệnh, thuốc, phí bảo hiểm sức khỏe/nhân thọ hàng tháng")
            e_trvl  = st.number_input("🚗 Đi lại — xăng, gửi xe, grab (₫)", min_value=0, value=2_000_000, step=500_000, format="%d", help="Xăng xe, gửi xe, grab/taxi, bảo dưỡng xe định kỳ")
            e_ent   = st.number_input("🎉 Giải trí, Du lịch & Mua sắm (₫)", min_value=0, value=2_000_000, step=500_000, format="%d", help="Phim, nhà hàng, du lịch, quần áo, điện tử, quà tặng")
            e_oth   = st.number_input("📦 Chi tiêu khác (₫)", min_value=0, value=1_000_000, step=500_000, format="%d", help="Từ thiện, biếu xén, phí ngân hàng...")
            st.divider()
            st.markdown("#### 🏦 Nợ hiện tại")
            st.caption("Nhập **dư nợ** (số tiền còn nợ), không phải số tiền đã trả.")
            d_mort  = st.number_input("🏠 Vay mua nhà — Dư nợ (₫)", min_value=0, value=0, step=10_000_000, format="%d", help="Số tiền còn lại phải trả cho ngân hàng")
            d_car   = st.number_input("🚗 Vay mua xe — Dư nợ (₫)", min_value=0, value=0, step=1_000_000, format="%d")
            d_oth   = st.number_input("💳 Nợ khác — Thẻ tín dụng, tiêu dùng (₫)", min_value=0, value=0, step=1_000_000, format="%d", help="Dư nợ thẻ tín dụng, vay tiêu dùng, vay người thân")
            d_pmt   = st.number_input("💳 Tổng trả nợ hàng tháng — gốc+lãi (₫)", min_value=0, value=0, step=500_000, format="%d", help="Tổng gốc+lãi phải trả hàng tháng cho TẤT CẢ khoản vay")
        st.markdown("<br/>", unsafe_allow_html=True)
        sub = st.form_submit_button("✅  Lưu & Phân tích ngay", use_container_width=True)
    if sub:
        ti=inc_s+inc_b+inc_i+inc_o; te=e_house+e_food+e_edu+e_hlth+e_trvl+e_ent+e_oth
        ta=a_cash+a_stock+a_re+a_gold; td=d_mort+d_car+d_oth
        fcf=ti-te-d_pmt; sav=max(0,fcf); sr=sav/ti*100 if ti>0 else 0
        dti=d_pmt/ti*100 if ti>0 else 0; nw=ta-td; ef=a_cash/te if te>0 else 0
        ir=(a_stock+a_re)/ta*100 if ta>0 else 0
        rec=dict(label=period,date=str(__import__("datetime").date.today()),members=members,notes=notes,
            income=dict(salary=inc_s,business=inc_b,invest=inc_i,other=inc_o,total=ti),
            expenses=dict(house=e_house,food=e_food,edu=e_edu,health=e_hlth,travel=e_trvl,entertain=e_ent,other=e_oth,total=te),
            assets=dict(cash=a_cash,stock=a_stock,re=a_re,gold=a_gold,total=ta),
            debt=dict(mortgage=d_mort,car=d_car,other=d_oth,payment=d_pmt,total=td),
            metrics=dict(total_income=ti,total_expenses=te,free_cash_flow=fcf,savings=sav,
                savings_rate=sr,dti_ratio=dti,net_worth=nw,ef_months=ef,invest_ratio=ir,
                per_capita=ti/members if members>0 else 0,
                needs_pct=(e_house+e_food+e_hlth+e_trvl)/ti*100 if ti>0 else 0,
                wants_pct=(e_ent+e_oth)/ti*100 if ti>0 else 0))
        idx=next((i for i,s in enumerate(st.session_state.sessions) if s["label"]==period),None)
        if idx is not None: st.session_state.sessions[idx]=rec
        else: st.session_state.sessions.append(rec)
        st.session_state.current=rec
        st.success(f"✅ Đã lưu **{period}**! Chuyển sang **📊 Phân tích & Chỉ số** để xem kết quả.")
        st.balloons()

# ══ P2 ══
elif "Phân tích" in page:
    if not st.session_state.current:
        st.warning("⚠️ Chưa có dữ liệu — nhập số liệu ở **📋 Nhập số liệu** trước."); st.stop()
    d=st.session_state.current; m=d["metrics"]; inc=d["income"]; exp=d["expenses"]; ast=d["assets"]; dbt=d["debt"]
    sr=m["savings_rate"]; dti=m["dti_ratio"]; ef=m["ef_months"]; nw=m["net_worth"]; fcf=m["free_cash_flow"]; ir=m["invest_ratio"]
    st.markdown(f'<div class="ph"><div class="badge">Báo cáo tài chính</div><h1>📊 Kết quả phân tích gia đình</h1><p>Kỳ: <strong style="color:#93C5FD">{d["label"]}</strong> &nbsp;•&nbsp; {d["date"]} &nbsp;•&nbsp; {d["members"]} thành viên</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="sl">Chỉ số tài chính cốt lõi</div>', unsafe_allow_html=True)
    def kpi_card(icon,lbl,val,sub,bar,color):
        bar=min(100,max(0,bar))
        return f'<div class="kpi"><div class="dot" style="background:{color};"></div><div class="ico" style="background:{color}22;">{icon}</div><div class="lbl">{lbl}</div><div class="val">{val}</div><div class="sub">{sub}</div><div class="bar"><div class="bf" style="width:{bar}%;background:{color};"></div></div></div>'
    c1,c2,c3,c4=st.columns(4)
    with c1: st.markdown(kpi_card("💚","Tỷ lệ Tiết kiệm",pct(sr),"Mục tiêu ≥ 20%",sr/30*100,h3(sr,20,10)),unsafe_allow_html=True)
    with c2: st.markdown(kpi_card("🏦","Nợ / Thu nhập",pct(dti),"Mục tiêu < 36%",(43-min(dti,43))/43*100,h3(43-dti,13,0)),unsafe_allow_html=True)
    with c3: st.markdown(kpi_card("🛡️","Quỹ Khẩn cấp",f"{ef:.1f} tháng","Mục tiêu ≥ 6 tháng",ef/9*100,h3(ef,6,3)),unsafe_allow_html=True)
    with c4: st.markdown(kpi_card("📈","Tài sản Ròng",fmt(nw),f"{fmt(ast['total'])} − {fmt(dbt['total'])}",80,"#2563EB"),unsafe_allow_html=True)
    st.markdown("<div style='height:12px'></div>",unsafe_allow_html=True)
    c5,c6,c7,c8=st.columns(4)
    with c5: st.markdown(kpi_card("💰","Thu nhập Tổng",fmt(m["total_income"]),f"Bình quân {fmt(m['per_capita'])}/người",100,"#2563EB"),unsafe_allow_html=True)
    with c6:
        r2=m["total_expenses"]/max(m["total_income"],1)
        st.markdown(kpi_card("💸","Chi tiêu Tổng",fmt(m["total_expenses"]),pct(r2*100)+" thu nhập",(1-r2)*100,h3((1-r2)*100,50,30)),unsafe_allow_html=True)
    with c7: st.markdown(kpi_card("💵","Dòng tiền Tự do",fmt(fcf),"Thu − Chi − Trả nợ",max(0,fcf/max(m["total_income"],1)*100),"#16A34A" if fcf>0 else "#DC2626"),unsafe_allow_html=True)
    with c8: st.markdown(kpi_card("🌱","Tỷ lệ Đầu tư",pct(ir),"CP+BĐS / Tài sản",ir,h3(ir,30,10)),unsafe_allow_html=True)
    st.markdown("<br/>",unsafe_allow_html=True)
    tab1,tab2,tab3=st.tabs(["💡 Giải thích chi tiết từng chỉ số","📈 Biểu đồ phân tích","📋 Nhận xét & Khuyến nghị"])
    with tab1:
        c_="good" if sr>=20 else "warn" if sr>=10 else "bad"
        lbl_="🟢 Rất tốt" if sr>=20 else "🟡 Trung bình" if sr>=10 else "🔴 Thấp"
        col_="#16A34A" if sr>=20 else "#D97706" if sr>=10 else "#DC2626"
        st.markdown(f'<div class="eb"><div class="eh">1. Tỷ lệ Tiết kiệm (Savings Rate) — <span style="color:{col_}">{pct(sr)} {lbl_}</span></div><div class="ex"><strong>Ý nghĩa:</strong> Trong mỗi đồng kiếm được, bạn tiết kiệm/đầu tư được bao nhiêu %. Đây là chỉ số <em>quan trọng nhất</em> — quyết định tốc độ xây dựng tài sản và lộ trình tự do tài chính.<br/><br/><strong>Thực tế:</strong> SR 50% = đạt tự do tài chính sớm hơn gấp đôi so với SR 25% — dù thu nhập bằng nhau. SR 10% cần 40+ năm làm việc, SR 50% chỉ cần 17 năm.</div><div class="ef2">SR = (Thu nhập − Chi tiêu − Trả nợ) ÷ Thu nhập × 100% = ({fmt(m["total_income"])} − {fmt(m["total_expenses"])} − {fmt(dbt["payment"])}) ÷ {fmt(m["total_income"])} = {pct(sr)}</div><div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;"><span style="background:#FEE2E2;color:#DC2626;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&lt; 10% — Nguy hiểm</span><span style="background:#FEF3C7;color:#D97706;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">10–20% — Trung bình</span><span style="background:#DCFCE7;color:#16A34A;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">20–30% — Tốt</span><span style="background:#D1FAE5;color:#059669;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&gt; 30% — Xuất sắc</span></div></div>', unsafe_allow_html=True)
        c2b="#16A34A" if dti<=36 else "#D97706" if dti<=43 else "#DC2626"
        lbl2="🟢 An toàn" if dti<=36 else "🟡 Căng thẳng" if dti<=43 else "🔴 Nguy hiểm"
        st.markdown(f'<div class="eb"><div class="eh">2. Tỷ lệ Nợ / Thu nhập (DTI) — <span style="color:{c2b}">{pct(dti)} {lbl2}</span></div><div class="ex"><strong>Ý nghĩa:</strong> % thu nhập hàng tháng dùng để trả nợ. Ngân hàng dùng chỉ số này để xét duyệt vay. DTI cao = ít linh hoạt tài chính, dễ rơi vào "bẫy nợ".<br/><br/><strong>Thực tế:</strong> DTI 50% = một nửa thu nhập biến mất trước khi bạn tiêu — cực kỳ rủi ro khi có biến cố.</div><div class="ef2">DTI = Tổng trả nợ hàng tháng ÷ Thu nhập = {fmt(dbt["payment"])} ÷ {fmt(m["total_income"])} = {pct(dti)}</div><div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;"><span style="background:#D1FAE5;color:#059669;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&lt; 20% — Lý tưởng</span><span style="background:#DCFCE7;color:#16A34A;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">20–36% — An toàn</span><span style="background:#FEF3C7;color:#D97706;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">36–43% — Cẩn thận</span><span style="background:#FEE2E2;color:#DC2626;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&gt; 43% — Nguy hiểm</span></div></div>', unsafe_allow_html=True)
        c3b="#16A34A" if ef>=6 else "#D97706" if ef>=3 else "#DC2626"
        lbl3="🟢 An toàn" if ef>=6 else "🟡 Chưa đủ" if ef>=3 else "🔴 Mỏng manh"
        st.markdown(f'<div class="eb"><div class="eh">3. Quỹ Khẩn cấp (Emergency Fund) — <span style="color:{c3b}">{ef:.1f} tháng {lbl3}</span></div><div class="ex"><strong>Ý nghĩa:</strong> Nếu tất cả thu nhập dừng lại ngay hôm nay, bạn sống được bao nhiêu tháng bằng tiền mặt hiện có mà không phải bán tài sản hay vay nợ?<br/><br/><strong>Tại sao cần:</strong> Mất việc, tai nạn, bệnh nặng có thể xảy ra bất cứ lúc. Quỹ khẩn cấp là lớp đệm đầu tiên — không có nó, bạn buộc vay nóng hoặc bán đầu tư đúng thời điểm thị trường xấu nhất.</div><div class="ef2">EF = Tiền mặt & Tiết kiệm ngắn hạn ÷ Chi tiêu hàng tháng = {fmt(ast["cash"])} ÷ {fmt(m["total_expenses"])} = {ef:.1f} tháng</div><div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;"><span style="background:#FEE2E2;color:#DC2626;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&lt; 3 tháng — Rủi ro cao</span><span style="background:#FEF3C7;color:#D97706;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">3–6 tháng — Chấp nhận được</span><span style="background:#DCFCE7;color:#16A34A;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">6–12 tháng — Tốt</span><span style="background:#D1FAE5;color:#059669;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&gt; 12 tháng — Xuất sắc</span></div></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="eb"><div class="eh">4. Tài sản Ròng (Net Worth) — {fmt(nw)}</div><div class="ex"><strong>Ý nghĩa:</strong> Nếu bán tất cả tài sản và trả hết nợ, bạn còn lại bao nhiêu? Đây là thước đo thực sự của "sự giàu có" — không phải thu nhập hay lối sống bề ngoài.<br/><br/><strong>Mục tiêu:</strong> NW nên tăng mỗi năm. Quy tắc ngón tay cái: NW mục tiêu ở tuổi X = Thu nhập năm × (Tuổi ÷ 10).</div><div class="ef2">Net Worth = Tổng tài sản − Tổng nợ = {fmt(ast["total"])} − {fmt(dbt["total"])} = {fmt(nw)}</div></div>', unsafe_allow_html=True)
        c5b="#16A34A" if fcf>0 else "#DC2626"
        st.markdown(f'<div class="eb"><div class="eh">5. Dòng tiền Tự do (Free Cash Flow) — <span style="color:{c5b}">{fmt(fcf)} {"🟢 Dương" if fcf>0 else "🔴 Âm"}</span></div><div class="ex"><strong>Ý nghĩa:</strong> Số tiền thực sự "tự do" sau khi trả hết chi tiêu thiết yếu và trả nợ. Đây là khoản có thể dùng để tiết kiệm, đầu tư, hoặc chi tiêu tùy ý.<br/><br/><strong>FCF âm:</strong> Bạn đang chi nhiều hơn kiếm — phải rút tiết kiệm hoặc vay thêm. Nguy hiểm nếu kéo dài.</div><div class="ef2">FCF = {fmt(m["total_income"])} − {fmt(m["total_expenses"])} − {fmt(dbt["payment"])} = {fmt(fcf)}</div></div>', unsafe_allow_html=True)
        np_=m["needs_pct"]; wp_=m["wants_pct"]; sp_=sr
        def gr(lbl,sub,val,target,good,bad_th):
            color="#22C55E" if val<=good else "#F59E0B" if val<=bad_th else "#EF4444"
            fw=min(100,val/target*100) if target>0 else val
            return f'<div class="gr"><div class="gl">{lbl}<br/><span style="font-size:11px;color:#94A3B8;">{sub}</span></div><div class="gt"><div class="gf" style="width:{fw}%;background:{color};"></div></div><div class="gv" style="color:{color};">{val:.1f}% <span style="font-size:10px;color:#94A3B8;">/{target}%</span></div></div>'
        def gr2(lbl,sub,val,target):
            color="#22C55E" if val>=target else "#F59E0B" if val>=target*0.6 else "#EF4444"
            return f'<div class="gr"><div class="gl">{lbl}<br/><span style="font-size:11px;color:#94A3B8;">{sub}</span></div><div class="gt"><div class="gf" style="width:{min(100,val)}%;background:{color};"></div></div><div class="gv" style="color:{color};">{val:.1f}% <span style="font-size:10px;color:#94A3B8;">/{target}%</span></div></div>'
        st.markdown(f'<div class="eb"><div class="eh">6. Quy tắc Phân bổ 50/30/20</div><div class="ex"><strong>Nguyên tắc:</strong> Phân chia thu nhập theo 3 nhóm để cân bằng cuộc sống và xây dựng tương lai. Đây là khung tham chiếu — bạn có thể điều chỉnh tỷ lệ theo hoàn cảnh.</div>{gr("🏠 Nhu cầu thiết yếu","Nhà, ăn, y tế, đi lại",np_,50,50,60)}{gr("🎉 Mong muốn","Giải trí, mua sắm",wp_,30,30,40)}{gr2("💰 Tiết kiệm/Đầu tư","Tương lai tài chính",sp_,20)}</div>', unsafe_allow_html=True)
        c8b="#16A34A" if ir>=30 else "#D97706" if ir>=10 else "#DC2626"
        st.markdown(f'<div class="eb"><div class="eh">7. Tỷ lệ Đầu tư / Tài sản — <span style="color:{c8b}">{pct(ir)}</span></div><div class="ex"><strong>Ý nghĩa:</strong> Phần trăm tài sản đang "làm việc" (sinh lợi nhuận) thay vì nằm im trong tiền mặt. Tiền mặt mất ~4-6% giá trị/năm do lạm phát — đầu tư bù đắp điều này.<br/><br/><strong>Lưu ý:</strong> Không nên đầu tư quá nhiều nếu chưa đủ quỹ khẩn cấp — rủi ro phải bán đầu tư đúng lúc thị trường xấu khi có biến cố.</div><div style="display:flex;gap:8px;margin-top:10px;flex-wrap:wrap;"><span style="background:#FEE2E2;color:#DC2626;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&lt; 10% — Chưa đầu tư</span><span style="background:#FEF3C7;color:#D97706;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">10–30% — Bắt đầu</span><span style="background:#DCFCE7;color:#16A34A;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">30–60% — Tốt</span><span style="background:#D1FAE5;color:#059669;font-size:11px;font-weight:600;padding:3px 10px;border-radius:20px;">&gt; 60% — Chủ động đầu tư</span></div></div>', unsafe_allow_html=True)
    with tab2:
        st.markdown('<div class="sl">Trực quan hoá tài chính</div>', unsafe_allow_html=True)
        c_l,c_r=st.columns(2)
        with c_l:
            cats=["Thu nhập","Nhà ở","Ăn uống","Giáo dục","Y tế","Đi lại","Giải trí","Khác","Trả nợ","Tiết kiệm"]
            vals=[m["total_income"],-exp["house"],-exp["food"],-exp["edu"],-exp["health"],-exp["travel"],-exp["entertain"],-exp["other"],-dbt["payment"],m["savings"]]
            colors=["#2563EB"]+["#EF4444"]*8+["#16A34A"]
            fig=go.Figure(go.Bar(x=cats,y=[abs(v)/1e6 for v in vals],marker_color=colors,
                text=[f"{abs(v)/1e6:.1f}tr" if abs(v)>0 else "" for v in vals],textposition="outside",textfont_size=11))
            fig.update_layout(title="<b>Dòng tiền tháng</b> (triệu ₫)",height=380,showlegend=False,**{k:v for k,v in PL.items() if k!="legend"})
            st.plotly_chart(fig,use_container_width=True)
        with c_r:
            em={"Nhà ở":exp["house"],"Ăn uống":exp["food"],"Giáo dục":exp["edu"],"Y tế":exp["health"],"Đi lại":exp["travel"],"Giải trí":exp["entertain"],"Khác":exp["other"]}
            lbs2=[k for k,v in em.items() if v>0]; vls2=[v for v in em.values() if v>0]
            fig2=go.Figure(go.Pie(labels=lbs2,values=vls2,hole=.52,
                marker_colors=["#3B82F6","#F59E0B","#10B981","#8B5CF6","#EF4444","#EC4899","#06B6D4"],
                textinfo="label+percent",textfont_size=12))
            fig2.add_annotation(text=f"<b>{fmt(m['total_expenses'])}</b>",x=.5,y=.5,showarrow=False,font=dict(size=13,color="#0F172A"),align="center")
            fig2.update_layout(title="<b>Cơ cấu chi tiêu</b>",height=380,paper_bgcolor="#fff",
                font=dict(family="Inter",size=12),margin=dict(t=52,b=20,l=20,r=20),
                legend=dict(orientation="v",x=1.02,y=.5,font=dict(size=11)))
            st.plotly_chart(fig2,use_container_width=True)
        c_l2,c_r2=st.columns(2)
        with c_l2:
            fig3=go.Figure()
            fig3.add_trace(go.Bar(name="Tài sản",x=["Tiền mặt","CP/Quỹ","Bất động sản","Vàng"],y=[v/1e6 for v in [ast["cash"],ast["stock"],ast["re"],ast["gold"]]],marker_color="#3B82F6"))
            fig3.add_trace(go.Bar(name="Nợ",x=["Vay nhà","Vay xe","Nợ khác"],y=[v/1e6 for v in [dbt["mortgage"],dbt["car"],dbt["other"]]],marker_color="#EF4444"))
            fig3.update_layout(title="<b>Tài sản & Nợ</b> (tr ₫)",barmode="group",height=340,**PL)
            st.plotly_chart(fig3,use_container_width=True)
        with c_r2:
            fig4=go.Figure(go.Indicator(mode="gauge+number+delta",value=sr,
                delta={"reference":20,"valueformat":".1f","suffix":"%","increasing":{"color":"#16A34A"},"decreasing":{"color":"#DC2626"}},
                number={"suffix":"%","font":{"size":40,"family":"Inter","color":"#0F172A"}},
                gauge={"axis":{"range":[0,50]},"bar":{"color":h3(sr,20,10),"thickness":.25},"bgcolor":"white","borderwidth":0,
                       "steps":[{"range":[0,10],"color":"#FEE2E2"},{"range":[10,20],"color":"#FEF3C7"},{"range":[20,30],"color":"#DCFCE7"},{"range":[30,50],"color":"#D1FAE5"}],
                       "threshold":{"line":{"color":"#0F172A","width":2},"thickness":.75,"value":20}},
                title={"text":"<b>Tỷ lệ Tiết kiệm</b><br><span style='font-size:11px;color:#64748B'>Mục tiêu: 20%</span>","font":{"size":14,"family":"Inter"}}))
            fig4.update_layout(height=340,paper_bgcolor="#fff",font_family="Inter",margin=dict(t=60,b=30,l=30,r=30))
            st.plotly_chart(fig4,use_container_width=True)
    with tab3:
        st.markdown('<div class="sl">So sánh với chuẩn tài chính quốc tế</div>', unsafe_allow_html=True)
        rows=[["Tỷ lệ tiết kiệm",pct(sr),"≥ 20%","🟢 Tốt" if sr>=20 else "🟡 Cần cải thiện" if sr>=10 else "🔴 Thấp"],
              ["Nợ / Thu nhập",pct(dti),"< 36%","🟢 An toàn" if dti<=36 else "🟡 Căng thẳng" if dti<=43 else "🔴 Nguy hiểm"],
              ["Quỹ khẩn cấp",f"{ef:.1f} tháng","≥ 6 tháng","🟢 Đủ" if ef>=6 else "🟡 Chưa đủ" if ef>=3 else "🔴 Thiếu"],
              ["Chi nhu cầu thiết yếu",pct(m["needs_pct"]),"≤ 50%","🟢 Tốt" if m["needs_pct"]<=50 else "🟡 Hơi cao" if m["needs_pct"]<=60 else "🔴 Cao"],
              ["Chi giải trí / mua sắm",pct(m["wants_pct"]),"≤ 30%","🟢 Tốt" if m["wants_pct"]<=30 else "🟡 Hơi nhiều" if m["wants_pct"]<=40 else "🔴 Nhiều"],
              ["Tỷ lệ đầu tư / tài sản",pct(ir),"≥ 30%","🟢 Tốt" if ir>=30 else "🟡 Trung bình" if ir>=10 else "🔴 Thấp"]]
        st.markdown('<table class="ct"><tr><th>Chỉ số</th><th>Của bạn</th><th>Mục tiêu</th><th>Đánh giá</th></tr>'+"".join(f"<tr><td><b>{r[0]}</b></td><td><b>{r[1]}</b></td><td>{r[2]}</td><td>{r[3]}</td></tr>" for r in rows)+"</table>",unsafe_allow_html=True)
        st.markdown("<br/>",unsafe_allow_html=True)
        st.markdown('<div class="sl">Nhận xét & Khuyến nghị ưu tiên</div>', unsafe_allow_html=True)
        insights=[]
        if fcf<0: insights.append(("bad","🚨 Dòng tiền âm — Hành động ngay",f"Mỗi tháng thiếu hụt {fmt(abs(fcf))}. Nếu kéo dài, tiết kiệm sẽ cạn kiệt.","Rà soát chi tiêu không thiết yếu, hoặc tìm thêm nguồn thu."))
        if ef<3:  insights.append(("bad","🚨 Quỹ khẩn cấp quá mỏng",f"Chỉ còn {ef:.1f} tháng — rủi ro rất cao khi có biến cố.","Dành 20% tiết kiệm vào tài khoản riêng chỉ dùng cho khẩn cấp."))
        if dti>43: insights.append(("bad","🚨 Gánh nặng nợ nguy hiểm",f"DTI {pct(dti)} — quá cao. Hơn 43% thu nhập dùng để trả nợ.","Chiến lược Debt Avalanche: trả nợ lãi suất cao nhất trước."))
        if sr<10: insights.append(("bad","🔴 Tỷ lệ tiết kiệm cực thấp",f"Chỉ tiết kiệm {pct(sr)} — sẽ mất rất lâu để xây dựng tài sản.","Mục tiêu: 10% trong 3 tháng tới, sau đó nâng lên 20%."))
        elif sr<20: insights.append(("warn","⚠️ Tỷ lệ tiết kiệm cần cải thiện",f"SR {pct(sr)} — trung bình. Tăng thêm 5% SR = rút ngắn đáng kể lộ trình tự do tài chính.","Quy tắc 'trả bản thân trước': chuyển tiết kiệm ngay khi nhận lương."))
        if sr>=20 and ef>=6 and dti<=36 and fcf>0: insights.append(("good","✅ Nền tảng tài chính vững chắc!","Tất cả 4 chỉ số cốt lõi đều đạt mục tiêu. Đang xây dựng đúng hướng.","Tăng tỷ lệ đầu tư, đa dạng hóa tài sản và lên kế hoạch dài hạn."))
        if ir<10 and nw>200_000_000: insights.append(("warn","💡 Quá nhiều tiền để không",f"Tỷ lệ đầu tư {pct(ir)} — tiền mặt đang mất giá do lạm phát.","Cân nhắc: Quỹ chỉ số ETF, tiết kiệm kỳ hạn dài, hoặc BĐS nhỏ."))
        for kind,title,text,action in insights:
            st.markdown(f'<div class="ins {kind}"><div class="it">{title}</div><div class="ix">{text}</div><div class="ia">→ {action}</div></div>',unsafe_allow_html=True)

# ══ P3 ══
elif "Mục tiêu" in page:
    if not st.session_state.current:
        st.warning("⚠️ Nhập số liệu trước."); st.stop()
    m=st.session_state.current["metrics"]; ms=m["savings"]
    st.markdown(f'<div class="ph"><div class="badge">Lập kế hoạch</div><h1>🎯 Mục tiêu tài chính</h1><p>Nhập mục tiêu — hệ thống tính toán lộ trình và kiểm tra tính khả thi bằng công thức lãi kép. Tiết kiệm hiện tại: <strong style="color:#93C5FD">{fmt(ms)}/tháng</strong>.</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="eb"><div class="eh">📐 Phương pháp lập kế hoạch ngược (Goal-Based Planning)</div><div class="ex">Bắt đầu từ <strong>mục tiêu cuối</strong> rồi tính ngược ra số tiền cần tiết kiệm mỗi tháng. Áp dụng lãi kép để tính chính xác. Phương pháp này được các chuyên gia tài chính cá nhân sử dụng toàn cầu.</div><div class="ef2">PMT = PV × r ÷ [(1+r)^n − 1]  (Công thức lãi kép hàng tháng)</div></div>', unsafe_allow_html=True)
    c1,c2,c3=st.columns(3,gap="large")
    with c1:
        gname=st.text_input("🏷️ Tên mục tiêu",placeholder="Mua nhà, Học phí con, Hưu trí...")
        gtype=st.selectbox("Phân loại",["🏠 Mua nhà","🚗 Mua xe","🎓 Học phí","✈️ Du lịch","👴 Hưu trí","🛡️ Quỹ khẩn cấp","💡 Khác"])
    with c2:
        gamt=st.number_input("💰 Số tiền cần đạt (₫)",min_value=0,value=1_000_000_000,step=50_000_000,format="%d",help="Giá trị hiện tại của mục tiêu (ví dụ: giá nhà hôm nay)")
        gsaved=st.number_input("✅ Đã có sẵn (₫)",min_value=0,value=0,step=1_000_000,format="%d",help="Số tiền đã tích lũy được cho mục tiêu này rồi")
    with c3:
        gyrs=st.slider("⏱️ Thời hạn (năm)",1,30,10,help="Muốn đạt trong bao nhiêu năm?")
        grate=st.slider("📈 Lãi suất tích lũy (%/năm)",0.0,15.0,7.0,0.5,help="Tiết kiệm: 5-7%. Đầu tư chứng khoán: 8-12%")
    if st.button("📐 Tính lộ trình",type="primary"):
        need=gamt-gsaved; r=grate/100/12; n=gyrs*12
        pmt=need*r/((1+r)**n-1) if r>0 else need/n
        ok=pmt<=ms; gap=pmt-ms; tpaid=pmt*n; tint=tpaid-need
        st.markdown('<div class="sl">Kết quả tính toán</div>',unsafe_allow_html=True)
        c1,c2,c3,c4=st.columns(4)
        for col,ico,lbl,val,sub,clr in [(c1,"🎯","Cần tích lũy thêm",fmt(need),"= Mục tiêu − Đã có","#0F172A"),
            (c2,"📅","Tiết kiệm cần/tháng",fmt(pmt),"Để đạt mục tiêu đúng hạn","#16A34A" if ok else "#DC2626"),
            (c3,"💰","Bạn đang tiết kiệm",fmt(ms),"Dòng tiền tự do hiện tại","#0F172A"),
            (c4,"📊","Tình trạng","✅ Khả thi" if ok else "⚠️ Cần điều chỉnh",f"Dư {fmt(ms-pmt)}" if ok else f"Thiếu {fmt(abs(gap))}","#16A34A" if ok else "#D97706")]:
            col.markdown(f'<div class="rc"><div class="ri">{ico}</div><div class="rl">{lbl}</div><div class="rv" style="color:{clr};">{val}</div><div class="rs">{sub}</div></div>',unsafe_allow_html=True)
        if not ok:
            st.markdown(f'<div class="ins warn" style="margin-top:16px;"><div class="it">⚠️ Mục tiêu cần điều chỉnh</div><div class="ix">Cần <b>{fmt(pmt)}/tháng</b> nhưng chỉ có <b>{fmt(ms)}/tháng</b>. Thiếu <b>{fmt(abs(gap))}</b>.</div><div class="ia">→ Lựa chọn: (1) Kéo dài thêm thời gian, (2) Tăng thu nhập {fmt(abs(gap))}/tháng, (3) Điều chỉnh số tiền mục tiêu</div></div>', unsafe_allow_html=True)
        bal=[gsaved]
        for _ in range(n): bal.append(min(bal[-1]*(1+r)+pmt,gamt))
        fig_g=go.Figure()
        fig_g.add_trace(go.Scatter(x=list(range(n+1)),y=[b/1e6 for b in bal],mode="lines",fill="tozeroy",
            line=dict(color="#2563EB",width=2.5),fillcolor="rgba(37,99,235,.08)",
            hovertemplate="Tháng %{x}: <b>%{y:.1f} tr ₫</b><extra></extra>"))
        fig_g.add_hline(y=gamt/1e6,line_dash="dash",line_color="#16A34A",line_width=1.5,
            annotation_text=f"🎯 {fmt(gamt)}",annotation_font_color="#16A34A")
        fig_g.update_layout(title=f"<b>Lộ trình tích lũy: {gname or 'Mục tiêu'}</b>",
            xaxis_title="Tháng",yaxis_title="Số dư (tr ₫)",height=400,showlegend=False,
            **{k:v for k,v in PL.items() if k!="legend"})
        st.plotly_chart(fig_g,use_container_width=True)
        st.markdown(f'<div class="eb"><div class="eh">🧮 Sức mạnh lãi kép trong {gyrs} năm</div><div class="ex">Bạn thực bỏ ra: <strong>{fmt(tpaid)}</strong> &nbsp;|&nbsp; Lãi kép sinh ra: <strong style="color:#16A34A">{fmt(tint)}</strong> &nbsp;|&nbsp; Lãi chiếm <strong>{tint/max(tpaid,1)*100:.1f}%</strong> tổng mục tiêu — đây chính là sức mạnh của "tiền đẻ ra tiền".</div></div>', unsafe_allow_html=True)

# ══ P4 ══
elif "Dự báo" in page:
    if not st.session_state.current:
        st.warning("⚠️ Nhập số liệu trước."); st.stop()
    d=st.session_state.current; m=d["metrics"]; dbt=d["debt"]
    st.markdown('<div class="ph"><div class="badge">Phân tích nâng cao</div><h1>🔮 Dự báo & Phân tích kịch bản</h1><p>Mô phỏng tương lai tài chính và trả lời câu hỏi "Nếu như..." (What-If Analysis).</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="eb"><div class="eh">🧠 What-If Analysis là gì?</div><div class="ex">Phân tích kịch bản giả định giúp bạn <strong>chuẩn bị trước</strong> cho các tình huống có thể xảy ra. Thay vì bị bất ngờ, bạn đã biết chính xác tác động tài chính và có kế hoạch ứng phó. Đây là công cụ CFO (Giám đốc tài chính) dùng hàng ngày.</div></div>', unsafe_allow_html=True)
    tab_fc,tab_wi=st.tabs(["📈 Dự báo 12 tháng","🔀 Phân tích kịch bản"])
    with tab_fc:
        c1,c2,c3=st.columns(3)
        with c1: ig=st.slider("📈 Thu nhập tăng (%/tháng)",-3.0,5.0,0.5,0.1,help="0.5% ≈ 6% tăng lương/năm. Nếu không kỳ vọng, để 0%")
        with c2: eg=st.slider("💸 Chi tiêu tăng (%/tháng)",0.0,5.0,0.5,0.1,help="Lạm phát VN ≈ 0.3-0.5%/tháng")
        with c3: ir2=st.slider("🌱 Lợi nhuận đầu tư (%/năm)",0.0,20.0,7.0,0.5,help="Tiết kiệm: 5-7%, Chứng khoán: 8-12%")
        nw0=m["net_worth"]; i0=m["total_income"]; e0=m["total_expenses"]; inv0=d["assets"]["stock"]+d["assets"]["re"]
        nb,nu,nd=[nw0],[nw0],[nw0]; il,el,sl=[i0],[e0],[]
        for _ in range(12):
            ii=il[-1]*(1+ig/100); ei=el[-1]*(1+eg/100); il.append(ii); el.append(ei)
            si=max(0,ii-ei-dbt["payment"]); sl.append(si)
            nb.append(nb[-1]+si+inv0*(ir2/100/12))
            nu.append(nu[-1]+max(0,ii*1.1-ei*0.9-dbt["payment"])+inv0*(ir2*1.5/100/12))
            nd.append(nd[-1]+max(0,ii*0.85-ei*1.1-dbt["payment"])+inv0*(ir2*0.3/100/12))
        xl=[f"T+{i}" for i in range(13)]
        fig_f=go.Figure()
        fig_f.add_trace(go.Scatter(x=xl,y=[v/1e6 for v in nd],mode="lines",name="Kịch bản xấu",line=dict(color="#EF4444",width=1.5,dash="dot")))
        fig_f.add_trace(go.Scatter(x=xl,y=[v/1e6 for v in nb],mode="lines+markers",name="Cơ sở",line=dict(color="#2563EB",width=2.5),marker=dict(size=5)))
        fig_f.add_trace(go.Scatter(x=xl,y=[v/1e6 for v in nu],mode="lines",name="Kịch bản tốt",line=dict(color="#16A34A",width=1.5,dash="dot")))
        fig_f.update_layout(title="<b>Dự báo Tài sản ròng — 3 kịch bản</b> (tr ₫)",height=400,**PL)
        st.plotly_chart(fig_f,use_container_width=True)
        c1,c2,c3=st.columns(3)
        for col,lbl,val in [(c1,"Tài sản ròng T+12 (cơ sở)",nb[-1]),(c2,"Tổng tiết kiệm dự kiến",sum(sl)),(c3,"Tăng trưởng",nb[-1]-nw0)]:
            col.markdown(f'<div class="rc"><div class="rl">{lbl}</div><div class="rv" style="font-size:20px;color:#0F172A;">{fmt(val)}</div></div>',unsafe_allow_html=True)
    with tab_wi:
        sc=st.selectbox("🔀 Chọn kịch bản",["🏠 Mua nhà với vay ngân hàng","🚗 Mua xe trả góp","👶 Sinh thêm con","😮 Mất việc / Giảm thu nhập","📈 Tăng lương đột biến"])
        st.divider()
        if "Mua nhà" in sc:
            st.markdown('<div class="eb"><div class="eh">🏠 Phân tích kịch bản mua nhà</div><div class="ex">Mua nhà là quyết định tài chính lớn nhất của hầu hết gia đình. Quy tắc vàng: <strong>trả nợ nhà không vượt quá 28% thu nhập</strong>. Cần đảm bảo đủ tiền mặt cho trả trước và vẫn còn quỹ khẩn cấp sau đó.</div></div>', unsafe_allow_html=True)
            c1,c2=st.columns(2)
            with c1:
                hp=st.number_input("💰 Giá nhà (₫)",value=3_000_000_000,step=100_000_000,format="%d")
                dpct=st.slider("Trả trước (%)",10,70,30); lyrs=st.slider("Thời hạn vay (năm)",5,25,20)
                rate=st.slider("Lãi suất (%/năm)",7.0,14.0,10.5,0.5)
            with c2:
                dp=hp*dpct/100; loan=hp-dp; r_=rate/100/12; n_=lyrs*12
                pmt_=loan*r_*(1+r_)**n_/((1+r_)**n_-1)
                ndti=(dbt["payment"]+pmt_)/m["total_income"]*100 if m["total_income"]>0 else 0
                nfcf=m["free_cash_flow"]-pmt_; ok_dp=d["assets"]["cash"]>=dp
                items=[("Trả trước cần",fmt(dp),"#0F172A"),("Tiền mặt hiện có",fmt(d["assets"]["cash"]),"#16A34A" if ok_dp else "#DC2626"),
                       ("Dư nợ vay",fmt(loan),"#0F172A"),("Trả góp/tháng",fmt(pmt_),"#0F172A"),
                       (f"DTI mới {'✅' if ndti<=36 else '⚠️' if ndti<=43 else '❌'}",f"{ndti:.1f}%","#16A34A" if ndti<=36 else "#D97706" if ndti<=43 else "#DC2626"),
                       (f"FCF mới {'✅' if nfcf>0 else '❌'}",fmt(nfcf),"#16A34A" if nfcf>0 else "#DC2626")]
                st.markdown('<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:12px;padding:20px;">'+"".join(f'<div class="gr"><div class="gl" style="width:150px;">{i[0]}</div><div style="font-size:13px;font-weight:600;color:{i[2]};">{i[1]}</div></div>' for i in items)+"</div>",unsafe_allow_html=True)
                overall="✅ Khả thi" if (ok_dp and ndti<=43 and nfcf>0) else "⚠️ Cần cân nhắc" if ndti<=50 else "❌ Chưa phù hợp"
                oc="#16A34A" if "✅" in overall else "#D97706" if "⚠️" in overall else "#DC2626"
                st.markdown(f'<div style="background:{oc}11;border:2px solid {oc}44;border-radius:10px;padding:14px;text-align:center;margin-top:12px;"><span style="font-size:16px;font-weight:700;color:{oc};">{overall}</span></div>', unsafe_allow_html=True)
        elif "Mất việc" in sc:
            st.markdown('<div class="eb"><div class="eh">😮 Stress test tài chính khi mất việc</div><div class="ex">Bài kiểm tra "tình huống xấu nhất" — giống như ngân hàng kiểm tra khả năng chịu đựng rủi ro. Biết trước giúp bạn chuẩn bị quỹ khẩn cấp đủ và có kế hoạch B.</div></div>', unsafe_allow_html=True)
            reduct=st.slider("Thu nhập giảm bao nhiêu %?",10,100,50,5)
            ni=m["total_income"]*(1-reduct/100); nf=ni-m["total_expenses"]-dbt["payment"]
            runway=d["assets"]["cash"]/max(abs(nf),m["total_expenses"]) if nf<0 else 999
            c1,c2,c3,c4=st.columns(4)
            for col,lbl,val,clr in [(c1,"Thu nhập còn lại",fmt(ni),"#0F172A"),(c2,"Chi tiêu/tháng",fmt(m["total_expenses"]),"#0F172A"),(c3,"Dòng tiền mới",fmt(nf),"#16A34A" if nf>0 else "#DC2626"),(c4,"Tiền đủ sống",f"{min(runway,999):.1f} tháng","#16A34A" if runway>6 else "#D97706" if runway>3 else "#DC2626")]:
                col.markdown(f'<div class="rc"><div class="rl">{lbl}</div><div class="rv" style="color:{clr};font-size:19px;">{val}</div></div>',unsafe_allow_html=True)
            if nf<0:
                burn=abs(nf)
                st.markdown(f'<div class="ins bad" style="margin-top:16px;"><div class="it">🚨 Thiếu hụt {fmt(burn)}/tháng</div><div class="ix">Thu nhập giảm {reduct}% → cần rút {fmt(burn)}/tháng từ tiết kiệm. Tiền mặt {fmt(d["assets"]["cash"])} đủ cầm cự <strong>{runway:.1f} tháng</strong>.</div><div class="ia">→ Kế hoạch: (1) Cắt chi tiêu không thiết yếu, (2) Kích hoạt quỹ khẩn cấp, (3) Tìm nguồn thu thay thế trong {min(int(runway),3)} tháng đầu</div></div>', unsafe_allow_html=True)
        elif "Sinh thêm" in sc:
            ec=st.number_input("Chi phí thêm hàng tháng ước tính (₫)",value=5_000_000,step=500_000,format="%d",help="Sữa, bỉm, quần áo, khám sức khỏe, giữ trẻ... TB 4-8tr/tháng bé 0-3 tuổi")
            ne=m["total_expenses"]+ec; nf=m["total_income"]-ne-dbt["payment"]; ns=max(0,nf)/max(m["total_income"],1)*100
            c1,c2,c3,c4=st.columns(4)
            for col,lbl,val in [(c1,"Chi tiêu tháng mới",fmt(ne)),(c2,"FCF mới",fmt(nf)),(c3,"Tỷ lệ tiết kiệm mới",pct(ns)),(c4,"Chi phí 18 năm",fmt(ec*12*18))]:
                col.markdown(f'<div class="rc"><div class="rl">{lbl}</div><div class="rv" style="font-size:18px;">{val}</div></div>',unsafe_allow_html=True)
            st.info(f"💡 Nuôi con đến 18 tuổi ước tính **{fmt(ec*12*18)}** (chưa tính lạm phát và học phí đại học).")
        elif "Tăng lương" in sc:
            inc_plus=st.number_input("Thu nhập tăng thêm mỗi tháng (₫)",value=5_000_000,step=500_000,format="%d",help="Nhập thêm nguồn thu hoặc mức tăng lương dự kiến")
            ni=m["total_income"]+inc_plus; nf=ni-m["total_expenses"]-dbt["payment"]; ns=max(0,nf)/ni*100 if ni>0 else 0
            c1,c2,c3=st.columns(3)
            for col,lbl,val,sub in [(c1,"Thu nhập mới",fmt(ni),f"+{fmt(inc_plus)}/tháng"),(c2,"FCF mới",fmt(nf),""),(c3,"Tỷ lệ tiết kiệm mới",pct(ns),"")]:
                col.markdown(f'<div class="rc"><div class="rl">{lbl}</div><div class="rv" style="color:#16A34A;font-size:20px;">{val}</div><div class="rs">{sub}</div></div>',unsafe_allow_html=True)

# ══ P5 ══
elif "Lịch sử" in page:
    st.markdown('<div class="ph"><div class="badge">Lịch sử</div><h1>📁 Lịch sử phân tích</h1><p>Theo dõi tiến trình tài chính theo thời gian. So sánh các kỳ để thấy xu hướng.</p></div>', unsafe_allow_html=True)
    if not st.session_state.sessions:
        st.info("Chưa có phiên nào. Hãy nhập dữ liệu ở **📋 Nhập số liệu**."); st.stop()
    rows=[]
    for s in st.session_state.sessions:
        mm=s["metrics"]; sr_=mm["savings_rate"]; dti_=mm["dti_ratio"]; ef_=mm["ef_months"]
        rows.append({"Kỳ":s["label"],"Ngày":s["date"],"Thu nhập":fmt(mm["total_income"]),"Chi tiêu":fmt(mm["total_expenses"]),"Tiết kiệm":fmt(mm["savings"]),
            "SR":f"{sr_:.1f}% {'🟢' if sr_>=20 else '🟡' if sr_>=10 else '🔴'}",
            "DTI":f"{dti_:.1f}% {'🟢' if dti_<=36 else '🟡' if dti_<=43 else '🔴'}",
            "EF":f"{ef_:.1f}t {'🟢' if ef_>=6 else '🟡' if ef_>=3 else '🔴'}","Tài sản ròng":fmt(mm["net_worth"])})
    import pandas as pd
    st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
    if len(st.session_state.sessions)>=2:
        st.markdown('<div class="sl">Xu hướng theo thời gian</div>', unsafe_allow_html=True)
        lbs2=[s["label"] for s in st.session_state.sessions]
        fig_t=make_subplots(rows=2,cols=2,subplot_titles=("Thu nhập & Chi tiêu (tr ₫)","Tỷ lệ Tiết kiệm (%)","Tài sản ròng (tr ₫)","Quỹ Khẩn cấp (tháng)"),vertical_spacing=.18,horizontal_spacing=.12)
        def al(fig,r,c,x,y,nm,clr,dash="solid"):
            fig.add_trace(go.Scatter(x=x,y=y,mode="lines+markers",name=nm,line=dict(color=clr,width=2,dash=dash),marker=dict(size=5),showlegend=(r==1 and c==1)),row=r,col=c)
        al(fig_t,1,1,lbs2,[s["metrics"]["total_income"]/1e6 for s in st.session_state.sessions],"Thu nhập","#2563EB")
        al(fig_t,1,1,lbs2,[s["metrics"]["total_expenses"]/1e6 for s in st.session_state.sessions],"Chi tiêu","#EF4444","dot")
        al(fig_t,1,2,lbs2,[s["metrics"]["savings_rate"] for s in st.session_state.sessions],"SR%","#10B981")
        fig_t.add_hline(y=20,line_dash="dash",line_color="#D97706",line_width=1,row=1,col=2)
        al(fig_t,2,1,lbs2,[s["metrics"]["net_worth"]/1e6 for s in st.session_state.sessions],"Net Worth","#8B5CF6")
        al(fig_t,2,2,lbs2,[s["metrics"]["ef_months"] for s in st.session_state.sessions],"EF","#F59E0B")
        fig_t.add_hline(y=6,line_dash="dash",line_color="#16A34A",line_width=1,row=2,col=2)
        fig_t.update_layout(height=560,plot_bgcolor="#fff",paper_bgcolor="#fff",font=dict(family="Inter",size=11),margin=dict(t=60,b=30,l=30,r=30),legend=dict(orientation="h",yanchor="bottom",y=1.04,x=0,font=dict(size=11)))
        st.plotly_chart(fig_t,use_container_width=True)
    st.divider()
    import json
    st.download_button("⬇️ Tải xuống toàn bộ lịch sử (JSON)",
        data=json.dumps(st.session_state.sessions,ensure_ascii=False,indent=2),
        file_name="ffip_history.json",mime="application/json")
