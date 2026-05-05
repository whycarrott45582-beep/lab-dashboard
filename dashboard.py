import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    layout="wide",
    page_title="Lab Dashboard",
    page_icon="🧪"
)

# ==================== ตั้งค่า Font ภาษาไทย ====================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sarabun:wght@300;400;600;700&display=swap');
html, body, [class*="css"], .stMarkdown, .stMetric, .stDataFrame, .plotly-graph-div {
    font-family: 'Sarabun', sans-serif !important;
}
.metric-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    border-radius: 12px;
    padding: 20px;
    color: white;
    text-align: center;
    margin-bottom: 10px;
}
.metric-card h3 { font-size: 14px; opacity: 0.85; margin-bottom: 8px; }
.metric-card h1 { font-size: 28px; font-weight: 700; margin: 0; }
.metric-card-green {
    background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
}
.metric-card-orange {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}
.metric-card-blue {
    background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}
</style>
""", unsafe_allow_html=True)

# ==================== อ่านข้อมูล ====================
@st.cache_data
def load_data(filepath):
    raw = pd.read_csv(filepath, encoding='utf-8-sig', header=None)

    # แถวข้อมูลเริ่มที่ row 12 (index 11 = header, 12+ = data, จนถึง row 38)
    header_row = 11
    data_rows = raw.iloc[12:39].copy()

    data_rows.columns = range(raw.shape[1])
    df = data_rows[[3, 4, 5, 6, 7]].copy()
    df.columns = ['หน่วยงาน', 'จำนวนตัวอย่าง', 'จำนวนเงิน_บาท', 'เปอร์เซ็นต์', 'จำนวนเงินที่ปันค่าใช้จ่าย']

    # ทำความสะอาดตัวเลข
    for col in ['จำนวนตัวอย่าง', 'จำนวนเงิน_บาท', 'เปอร์เซ็นต์', 'จำนวนเงินที่ปันค่าใช้จ่าย']:
        df[col] = pd.to_numeric(
            df[col].astype(str).str.replace(',', '').str.strip(),
            errors='coerce'
        ).fillna(0)

    df['หน่วยงาน'] = df['หน่วยงาน'].astype(str).str.strip()
    df = df[df['หน่วยงาน'].notna() & (df['หน่วยงาน'] != 'nan')]

    # แยกรหัสออกจากชื่อหน่วยงาน เพื่อชื่อสั้นกว่า
    df['ชื่อย่อ'] = df['หน่วยงาน'].str.replace(r'\s*\(\d+\)', '', regex=True).str.strip()

    return df


# ==================== โหลดไฟล์ ====================
st.title("🧪 Dashboard ค่าใช้จ่ายการตรวจวิเคราะห์เชื้อจุลินทรีย์")
st.markdown("**ประจำเดือน เมษายน 2569**  |  ฝ่ายห้องปฏิบัติการ")
st.markdown("---")

uploaded = st.sidebar.file_uploader(
    "📂 อัปโหลดไฟล์ CSV (ถ้าต้องการเปลี่ยนข้อมูล)",
    type=['csv']
)

import os
DEFAULT_FILE = os.path.join(os.path.dirname(__file__), 'ค_าใช_จ_าย_เด_อน_4_2569.csv')

try:
    if uploaded:
        df = load_data(uploaded)
    elif os.path.exists(DEFAULT_FILE):
        df = load_data(DEFAULT_FILE)
    else:
        st.warning("⚠️ ไม่พบไฟล์ข้อมูล กรุณาอัปโหลดไฟล์ CSV ทางด้านซ้าย")
        st.stop()
except Exception as e:
    st.error(f"❌ เกิดข้อผิดพลาด: {e}")
    st.stop()

# ==================== Sidebar Filter ====================
st.sidebar.markdown("## 🔍 กรองข้อมูล")
min_sample = st.sidebar.slider(
    "จำนวนตัวอย่างขั้นต่ำ",
    min_value=0,
    max_value=int(df['จำนวนตัวอย่าง'].max()),
    value=0
)
df_filtered = df[df['จำนวนตัวอย่าง'] >= min_sample]

top_n = st.sidebar.slider("แสดงกราฟแท่ง Top N หน่วยงาน", 5, len(df_filtered), min(15, len(df_filtered)))

# ==================== KPI Metrics ====================
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.markdown(f"""
    <div class="metric-card metric-card-blue">
        <h3>จำนวนหน่วยงาน</h3>
        <h1>{len(df_filtered):,}</h1>
    </div>""", unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card">
        <h3>จำนวนตัวอย่างรวม</h3>
        <h1>{int(df_filtered['จำนวนตัวอย่าง'].sum()):,}</h1>
    </div>""", unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="metric-card metric-card-orange">
        <h3>จำนวนเงินรวม (บาท)</h3>
        <h1>{df_filtered['จำนวนเงิน_บาท'].sum():,.0f}</h1>
    </div>""", unsafe_allow_html=True)

with col4:
    st.markdown(f"""
    <div class="metric-card metric-card-green">
        <h3>เงินที่ปันค่าใช้จ่าย (บาท)</h3>
        <h1>{df_filtered['จำนวนเงินที่ปันค่าใช้จ่าย'].sum():,.0f}</h1>
    </div>""", unsafe_allow_html=True)

st.markdown("---")

# ==================== กราฟ ====================
col_left, col_right = st.columns([1.2, 1])

with col_left:
    st.subheader("📊 จำนวนเงินรายหน่วยงาน (Top {})".format(top_n))
    df_top = df_filtered.nlargest(top_n, 'จำนวนเงิน_บาท').sort_values('จำนวนเงิน_บาท')
    fig_bar = px.bar(
        df_top,
        x='จำนวนเงิน_บาท',
        y='ชื่อย่อ',
        orientation='h',
        color='จำนวนเงิน_บาท',
        color_continuous_scale='Blues',
        text=df_top['จำนวนเงิน_บาท'].apply(lambda x: f"{x:,.0f}"),
        labels={'จำนวนเงิน_บาท': 'จำนวนเงิน (บาท)', 'ชื่อย่อ': 'หน่วยงาน'}
    )
    fig_bar.update_traces(textposition='outside')
    fig_bar.update_layout(
        font_family='Sarabun',
        coloraxis_showscale=False,
        margin=dict(l=10, r=80, t=20, b=10),
        height=420,
        yaxis=dict(tickfont=dict(size=11))
    )
    st.plotly_chart(fig_bar, use_container_width=True)

with col_right:
    st.subheader("🥧 สัดส่วนค่าใช้จ่าย")
    # รวมหน่วยงานเล็กเป็น "อื่นๆ"
    df_pie = df_filtered.copy()
    threshold = df_pie['จำนวนเงิน_บาท'].sum() * 0.02
    df_pie_main = df_pie[df_pie['จำนวนเงิน_บาท'] >= threshold]
    df_pie_other = df_pie[df_pie['จำนวนเงิน_บาท'] < threshold]
    if not df_pie_other.empty:
        other_row = pd.DataFrame([{
            'ชื่อย่อ': 'อื่นๆ',
            'จำนวนเงิน_บาท': df_pie_other['จำนวนเงิน_บาท'].sum()
        }])
        df_pie_combined = pd.concat([df_pie_main[['ชื่อย่อ', 'จำนวนเงิน_บาท']], other_row], ignore_index=True)
    else:
        df_pie_combined = df_pie_main[['ชื่อย่อ', 'จำนวนเงิน_บาท']]

    fig_pie = px.pie(
        df_pie_combined,
        values='จำนวนเงิน_บาท',
        names='ชื่อย่อ',
        hole=0.45,
        color_discrete_sequence=px.colors.sequential.Blues_r
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label', textfont_size=11)
    fig_pie.update_layout(
        font_family='Sarabun',
        showlegend=False,
        margin=dict(l=10, r=10, t=20, b=10),
        height=420
    )
    st.plotly_chart(fig_pie, use_container_width=True)

# ==================== กราฟ scatter: ตัวอย่าง vs เงิน ====================
st.subheader("🔵 ความสัมพันธ์ระหว่างจำนวนตัวอย่างกับค่าใช้จ่าย")
fig_scatter = px.scatter(
    df_filtered,
    x='จำนวนตัวอย่าง',
    y='จำนวนเงิน_บาท',
    size='จำนวนเงิน_บาท',
    hover_name='ชื่อย่อ',
    color='เปอร์เซ็นต์',
    color_continuous_scale='Viridis',
    labels={
        'จำนวนตัวอย่าง': 'จำนวนตัวอย่าง',
        'จำนวนเงิน_บาท': 'จำนวนเงิน (บาท)',
        'เปอร์เซ็นต์': 'สัดส่วน (%)'
    },
    size_max=60
)
fig_scatter.update_layout(font_family='Sarabun', height=380)
st.plotly_chart(fig_scatter, use_container_width=True)

# ==================== ตารางข้อมูล ====================
st.markdown("---")
st.subheader("📋 ตารางข้อมูลรายหน่วยงาน")

df_display = df_filtered[['หน่วยงาน', 'จำนวนตัวอย่าง', 'จำนวนเงิน_บาท', 'เปอร์เซ็นต์', 'จำนวนเงินที่ปันค่าใช้จ่าย']].copy()
df_display.columns = ['หน่วยงาน', 'จำนวนตัวอย่าง', 'จำนวนเงิน (บาท)', 'สัดส่วน (%)', 'เงินที่ปันค่าใช้จ่าย (บาท)']
df_display = df_display.sort_values('จำนวนเงิน (บาท)', ascending=False).reset_index(drop=True)
df_display.index += 1

st.dataframe(
    df_display.style.format({
        'จำนวนตัวอย่าง': '{:,.0f}',
        'จำนวนเงิน (บาท)': '{:,.2f}',
        'สัดส่วน (%)': '{:.2f}%',
        'เงินที่ปันค่าใช้จ่าย (บาท)': '{:,.2f}'
    }).background_gradient(subset=['จำนวนเงิน (บาท)'], cmap='Blues'),
    use_container_width=True,
    height=500
)

st.markdown("---")
st.caption("📌 ข้อมูลจากฝ่ายห้องปฏิบัติการ | เดือนเมษายน 2569")