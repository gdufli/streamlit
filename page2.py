# page2.py
import streamlit as st
import pandas as pd
import numpy as np

with st.container(horizontal=True):
    if st.button("气球效果"):
        st.balloons()
    if st.button("雪花效果"):
        st.snow()

col1,col2=st.columns(2)  # 分为两列
choice = col1.radio(
    "单选按钮(选择你喜欢的水果)",
    ["苹果", "香蕉", "橘子", "葡萄"],
    horizontal=True,
)
if choice:
    col1.write(f'你选择了{choice}')

multiselect = col2.multiselect(
"多选框控件", ["Option 1", "Option 2", "Option 3"]
)
col2.write(f"选中的选项: {multiselect}")


toggle = col1.toggle("触发器")
col1.write(f"触发器的值: {toggle}")

select_slider = col2.slider("滑动条控件",value=(0, 10),)
col2.write(f"滑动条控件的值: {select_slider}")

show_data = col1.checkbox("显示数据", key='showdata')  # 切换页面时记住原状态
df= pd.DataFrame(np.random.randint(1,20,(3,2)),columns=['A','B'])
if show_data:
    col1.table(df)

if col2.button("点我试试"):
    col2.write("你点了我！")
else:
    col2.write("还没点呢...")

st.divider()  # 分割线

col3,col4=st.columns(2)

date = col3.date_input("日期控件")
col3.write(f"输入日期为: {date}，类型:{type(date)}")
t = col4.time_input("时间控件")
col4.write(f"输入时间为: {t}，类型:{type(t)}")

text_area = col3.text_area("多行文本输入")
col3.write(f"输入内容: {text_area}")
col4.write('聊天窗口')
chat_input = col4.chat_input("chat...")
col4.write(f"聊天内容: {chat_input}")

st.divider()  # 分割线

import time
with st.spinner('正在模拟加载数据，请稍候...'):
    time.sleep(1)   # 这里放你的耗时操作
    st.success('数据导入成功！共导入 1,234 条记录')


import time
# 创建一个进度条
st.subheader('进度条及占位符展示')
progress_bar = st.progress(0)
msg = st.empty()  # 占位符
for i in range(0,101,10):
    msg.text(f'正在处理：{i}%')  # 更新占位符
    time.sleep(0.05)
    progress_bar.progress(i, width=400)
