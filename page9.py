import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# 生成示例数据
@st.cache_data
def change_data(seed):
    np.random.seed(seed)
    dates = pd.date_range(start='2025-01-01', end='2025-12-31', freq='D')
    values = np.random.randn(len(dates)).cumsum() + 100
    df = pd.DataFrame({'日期': dates, '数值': values})
    return df

df=change_data(3)

if st.button('随机更换数据'):
    seed=np.random.randint(0,5,1)
    df = change_data(seed)

st.title('📈 时间序列分析工具')

# 日期范围选择
st.subheader('选择日期范围')
col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input('开始日期', df['日期'].min())
with col2:
    end_date = st.date_input('结束日期', df['日期'].max())

# 过滤数据
mask = (df['日期'] >= pd.Timestamp(start_date)) & (df['日期'] <= pd.Timestamp(end_date))
filtered_df = df[mask]

# 绘制时间序列折线图
fig = px.line(
    filtered_df, 
    x='日期', 
    y='数值',
    title=f'时间序列数据 ({start_date} 至 {end_date})',
    markers=True
)
fig.update_layout(
    xaxis_title='日期',
    yaxis_title='数值',
    hovermode='x unified'
)
st.plotly_chart(fig, use_container_width=True)

st.subheader('滚动统计')
window = st.slider('滚动窗口大小（天）', min_value=3, max_value=60, value=7)
filtered_df['滚动均值'] = filtered_df['数值'].rolling(window=window).mean()
filtered_df['滚动标准差'] = filtered_df['数值'].rolling(window=window).std()

# 绘制原始数据 + 滚动均值
fig2 = px.line(
    filtered_df,
    x='日期',
    y=['数值', '滚动均值'],
    title=f'原始数据与{window}天滚动均值',
    labels={'value': '数值', 'variable': '类型'}
)
st.plotly_chart(fig2, use_container_width=True)

