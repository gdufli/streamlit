import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import time

# 模拟数据
revenue_current = 1285000
revenue_previous = 1150000
growth_rate = (revenue_current - revenue_previous) / revenue_previous * 100

# 三列布局展示KPI
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="总营收",
        value=f"¥{revenue_current:,.0f}",
        delta=f"{growth_rate:.1f}%"
    )

with col2:
    st.metric(
        label="活跃用户",
        value="12,847",
        delta="5.2%"
    )

with col3:
    st.metric(
        label="转化率",
        value="3.42%",
        delta="-0.18%",
        delta_color="inverse"  # 下降用红色
    )


# 创建两列布局
left_col, right_col = st.columns([2, 1])

with left_col:
    st.subheader("月度趋势")
    # 模拟趋势数据
    dates = pd.date_range("2024-01-01", periods=12, freq="ME")
    values = np.random.randint(100, 500, 12)
    trend_df = pd.DataFrame({"日期": dates, "销售额": values})
    st.line_chart(trend_df.set_index("日期"))

with right_col:
    st.subheader("品类占比")
    # 模拟饼图数据
    categories = ["电子产品", "服装", "食品", "其他"]
    shares = [45, 25, 20, 10]
    pie_df = pd.DataFrame({"品类": categories, "占比": shares})
    st.bar_chart(pie_df.set_index("品类"))


st.header("筛选条件")
df=pd.read_excel('data/商品.xlsx')
df['日期']=df['日期'].dt.strftime('%Y-%m-%d')
st.table(df.head())

# 日期范围
start_date = st.date_input("开始日期", pd.to_datetime("2023-10-01")) #返回的是一个 datetime.date 对象
end_date = st.date_input("结束日期", pd.to_datetime("2023-10-31"))


start_date=start_date.strftime('%Y-%m-%d')
end_date=end_date.strftime('%Y-%m-%d')

# 品类多选
selected_categories = st.multiselect(
    "选择品类",
    options=['手机', '电脑', '平板', '耳机'],
    default=["手机", "平板"]
)

# 销售额范围
revenue_range = st.slider(
    "销售额范围（万）",
    min_value=0,
    max_value=500,
    value=(5, 300)
)

# 根据筛选条件过滤数据
if not selected_categories:
    #st.write('品类空')
    selected_categories = list(df['品类'].unique())

filtered_data = df[
    (df["日期"] >= start_date) & 
    (df["日期"] <= end_date) &
    (df["品类"].isin(selected_categories)) &
    (df["销售额"] >= revenue_range[0] * 10000) &
    (df["销售额"] <= revenue_range[1] * 10000)
]

# 展示过滤后的数据
st.dataframe(filtered_data)


# 创建一个占位容器
placeholder = st.empty()
# 模拟实时数据流
for i in range(3):
    with placeholder.container():
        # 生成随机数据
        current_time = datetime.now().strftime("%H:%M:%S")
        random_value = np.random.randint(80, 120)
        
        st.metric(
            label="模拟实时指标",
            value=random_value,
            delta=f"更新于 {current_time}"
        )
        
        # 简单折线图
        chart_data = pd.DataFrame(
            np.random.randn(20, 1),
            columns=["数值"]
        )
        st.line_chart(chart_data)
    
    time.sleep(1)  # 每2秒刷新一次