# page1.py
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['font.sans-serif'] = ['SimHei']  
plt.rcParams['axes.unicode_minus'] = False  

import platform
import os
import matplotlib.font_manager as fm

font_prop=None
if platform.system() != 'Windows':
    font_path = "wqy-microhei.ttc"  # streamlit云平台无中文字体，需自行在本地配置此中文字体文件,用于plt图形中的中文输出
    font_prop = fm.FontProperties(fname=font_path)
    st.session_state['font_prop']=font_prop
else:
    st.session_state['font_prop']=None  # 如是windows平台，则无需配置
    

st.write('''
:rainbow[Streamlit 是一个专为数据科学家和 AI 工程师设计的开源 Python 框架，它允许你不写一行前端代码（无需 HTML/CSS/JS），
只用纯 Python 就能快速构建交互式的数据应用或 Web 仪表盘。]
''')

st.markdown('''##### Streamlit非常适合Python展示数据。''')
#st.markdown("[本示例云网址](https://app-gaumyfk7kz7zptbvzq4p6m.streamlit.app/)")

st.subheader("安装和启动")
code='''
安装: pip  install  streamlit 
启动: 在命令行进入app.py程序所在目录，执行下面命令将启动一个本地web服务器，展示st页面
streamlit run app.py
'''
st.code(code)


code='''
# app.py 程序
import streamlit as st
with st.echo():
    st.write('Hello, streamlit!')
'''

st.code(code)

st.subheader("1.信息输出")
with st.echo():  
    st.title('标题')  #st.echo() 可在网页上同时展示源码及其执行效果
    st.header('header格式')
    st.subheader('subheader格式')  
    st.write("你好，Streamlit！")
    st.caption("这是一段说明文字（Caption），字体较小且为灰色。")

with st.echo():
    st.markdown("""
    ## 二级标题
    ### 三级标题
    - 列表项1
    - 列表项2  

    **加粗文字** 和 *斜体文字*  

    数学公式：$E = mc^2$
    """)

with st.echo():
    st.write('不同的信息显示方式')
    st.success('数据导入成功！')
    st.info('当前使用的是缓存数据，如需刷新请点击「重新加载」') # 信息提示
    st.warning('数据量较大（超过 10 万行），渲染可能需要几秒钟') # 警告 
    st.error('文件格式不正确，请上传 CSV 或 Excel 文件') # 错误

with st.echo():
    with st.expander("折叠信息(点击查看)", expanded=False):
        st.write("这里是折叠起来的内容，只有展开后才能看到。")
        st.image("https://static.streamlit.io/examples/dice.jpg")

st.subheader("2.表格输出的三种方式")
with st.echo(): 
    # 显示 DataFrame
    df = pd.DataFrame({"姓名": ["张三", "李四", "小明"], "分数": [88, 92, 78]})
    st.table(df)       # 静态表格
    st.dataframe(df)   # 可排序表格
    edited_df = st.data_editor(df)  # 可编辑表格


st.subheader("3.图形输出")
with st.echo():
    st.bar_chart([2,5,4], width=600, use_container_width=False)     # st原生的简单柱状图
    
st.write('matplotlib、seaborn或plotly的图形均可在streamlit中输出')   
with st.echo():
    products = pd.DataFrame({
        '产品': ['手机', '电脑', '平板'],
        '销量': [320, 280, 190, ],
    }).set_index('产品')

    plt.style.use('seaborn-v0_8')                # 设置seaborn绘图风格
    plt.rcParams['font.family'] = ['SimHei']     # 每次plt.style.use后要重设中文字体
    figure, ax=plt.subplots()     # 要先获取figure
    ax.bar(products.index,products['销量'],color=['red','green','blue'],alpha=0.5,width=0.3)
    ax.set_xticks(range(len(products.index)), products.index, fontproperties=font_prop)
    st.pyplot(figure, width=600)  # 用pyplot显示figure

st.subheader("4.布局")
st.write('(1)多列布局')  
with st.echo():
    col1, col2, col3 = st.columns(3) # 分列显示数值
    with col1:
        st.metric("今日访问量", 1234, delta="+12%")
    with col2:
        st.metric("转化率", "3.2%", delta="-0.5%")
    with col3:
        st.metric("平均响应时间", "45ms", delta="5ms")

st.write('(2)tab布局')  
with st.echo():
    from random import randint
    data = {"value": [randint(0, 10) for _ in range(6)]}
    tab1, tab2 = st.tabs(["Chart", "Data"])  # tab 布局
    with tab1:
        st.write("Here's a chart")
        st.line_chart(data, width=600)
    with tab2:
        st.write("Here's the data")
        st.dataframe(data, width=600)
st.write('(3)水平布局') 
with st.echo(): 
    with st.container(horizontal=True):
        st.button("按钮一")
        st.button("按钮二")
        st.button("按钮三")

