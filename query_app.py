import streamlit as st
import pandas as pd
from io import BytesIO

# 页面配置
st.set_page_config(page_title="世界杯盘口查询系统", layout="wide")
st.title("⚽ 世界杯盘口查询系统")
st.caption("根据初盘/终盘盘口和赔率查询比赛数据")

# 读取数据
@st.cache_data
def load_data():
    df = pd.read_csv(r"C:\Users\46909\Desktop\worldcup_2006_2022_crow_compare.csv", encoding="utf-8")
    # 转换数值列
    for col in ['初盘_左值', '初盘_右值', '终盘_左值', '终盘_右值']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

df = load_data()

# ========== 侧边栏：查询条件 ==========
st.sidebar.header("🔍 查询条件")

# 选择盘口类型
type_filter = st.sidebar.selectbox("盘口类型", ["全部", "亚盘", "大小球"])

# 年份筛选
years = ["全部"] + sorted(df["年份"].unique())
year_filter = st.sidebar.selectbox("年份", years)

st.sidebar.markdown("---")
st.sidebar.subheader("🎯 盘口条件 (同时满足则取交集)")

# 初盘条件
st.sidebar.markdown("**初盘条件**")
handicap_start = st.sidebar.text_input("初盘盘口", placeholder="如: 半球, 平手/半球, 2.5", key="start_handicap")
left_start_min = st.sidebar.number_input("初盘左值最小值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="start_left_min")
left_start_max = st.sidebar.number_input("初盘左值最大值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="start_left_max")
right_start_min = st.sidebar.number_input("初盘右值最小值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="start_right_min")
right_start_max = st.sidebar.number_input("初盘右值最大值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="start_right_max")

st.sidebar.markdown("---")

# 终盘条件
st.sidebar.markdown("**终盘条件**")
handicap_end = st.sidebar.text_input("终盘盘口", placeholder="如: 半球, 平手/半球, 2.5", key="end_handicap")
left_end_min = st.sidebar.number_input("终盘左值最小值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="end_left_min")
left_end_max = st.sidebar.number_input("终盘左值最大值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="end_left_max")
right_end_min = st.sidebar.number_input("终盘右值最小值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="end_right_min")
right_end_max = st.sidebar.number_input("终盘右值最大值", value=None, placeholder="赔率", step=0.01, format="%.2f", key="end_right_max")

# 球队筛选
st.sidebar.markdown("---")
st.sidebar.subheader("🏆 球队筛选")
team_filter = st.sidebar.selectbox("选择球队角色", ["全部", "主队", "客队"])
team_name = st.sidebar.text_input("球队名称", placeholder="如: 德国, 巴西")

# ========== 执行查询 ==========
query = df.copy()

# 盘口类型筛选
if type_filter != "全部":
    query = query[query["类型"] == type_filter]

# 年份筛选
if year_filter != "全部":
    query = query[query["年份"] == year_filter]

# 初盘盘口文本匹配（模糊匹配）
if handicap_start:
    query = query[query["初盘_盘口"].astype(str).str.contains(handicap_start, na=False)]

# 初盘左值范围
if left_start_min is not None:
    query = query[query["初盘_左值"] >= left_start_min]
if left_start_max is not None:
    query = query[query["初盘_左值"] <= left_start_max]

# 初盘右值范围
if right_start_min is not None:
    query = query[query["初盘_右值"] >= right_start_min]
if right_start_max is not None:
    query = query[query["初盘_右值"] <= right_start_max]

# 终盘盘口文本匹配
if handicap_end:
    query = query[query["终盘_盘口"].astype(str).str.contains(handicap_end, na=False)]

# 终盘左值范围
if left_end_min is not None:
    query = query[query["终盘_左值"] >= left_end_min]
if left_end_max is not None:
    query = query[query["终盘_左值"] <= left_end_max]

# 终盘右值范围
if right_end_min is not None:
    query = query[query["终盘_右值"] >= right_end_min]
if right_end_max is not None:
    query = query[query["终盘_右值"] <= right_end_max]

# 球队筛选
if team_name:
    if team_filter == "主队" or team_filter == "全部":
        query = query[query["主队"].astype(str).str.contains(team_name, na=False)]
    if team_filter == "客队" or team_filter == "全部":
        query = query[query["客队"].astype(str).str.contains(team_name, na=False)]

# ========== 显示结果 ==========
st.subheader(f"📊 查询结果 (共 {len(query)} 条)")

# 显示数据表格
st.dataframe(
    query,
    column_config={
        "年份": st.column_config.NumberColumn("年份"),
        "时间": st.column_config.DatetimeColumn("时间"),
        "主队": "主队",
        "客队": "客队",
        "比分": "比分",
        "类型": "类型",
        "初盘_左值": st.column_config.NumberColumn("初盘左值", format="%.2f"),
        "初盘_盘口": "初盘盘口",
        "初盘_右值": st.column_config.NumberColumn("初盘右值", format="%.2f"),
        "终盘_左值": st.column_config.NumberColumn("终盘左值", format="%.2f"),
        "终盘_盘口": "终盘盘口",
        "终盘_右值": st.column_config.NumberColumn("终盘右值", format="%.2f"),
        "详情页URL": st.column_config.LinkColumn("详情链接"),
    },
    use_container_width=True,
    height=500
)

# ========== 导出为 Excel (XLSX) ==========
if len(query) > 0:
    # 将数据转换为 Excel 格式
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        query.to_excel(writer, index=False, sheet_name='盘口查询结果')
    
    # 提供下载按钮
    st.download_button(
        label="📥 导出结果为 Excel (XLSX)",
        data=output.getvalue(),
        file_name="盘口查询结果.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

# 如果无结果
if len(query) == 0:
    st.info("没有找到匹配的数据，请调整查询条件")