# app.py
import streamlit as st

# 定义页面
page1 = st.Page("page1.py", title="数据展示", icon="📊")
page2 = st.Page("page2.py", title="交互控件", icon="⚙️")
page3 = st.Page("page3.py", title="上传下载", icon="📂")
page4 = st.Page("page4.py", title="多媒体", icon="🖼️")
page5 = st.Page("page5.py", title="数据缓存", icon="⚡")
page6 = st.Page("page6.py", title="会话状态", icon="🔄")
page7 = st.Page("page7.py", title="数据库", icon="🗄️")
page8 = st.Page("page8.py", title="机器学习模型", icon="🤖")
page10 = st.Page("page10.py", title="仪表盘", icon="📟")

html1 = st.Page("static1.py", title="1财报透视", icon="📟")
html2 = st.Page("static2.py", title="2收益与风险", icon="📟")
html3 = st.Page("static3.py", title="3可信风控", icon="📟")


page11 = st.Page("1/showfin.py", title="例1(股票指标)", icon="📈")
page12 = st.Page("2/showdata.py", title="例2(数据上传并展示)", icon="📉")
page13 = st.Page("chatbot.py", title="例3(聊天机器人)", icon="🤖")
page14 = st.Page("supervised.py", title="例4(有监督学习)", icon="🏢")
page15 = st.Page("unsupervised.py", title="例5(无监督学习)", icon="🔍")
page16 = st.Page("workagent.py", title="例6(WorkBuddy智能体)", icon="🤖")

# 创建导航

# 用字典分组：键名会作为左侧导航的分组标题显示
pages = {
    "Python/Streamlit设计": [
        page1, page2, page3, page4, page5, page6,
        page7, page8, page10,
    ],

 "AI融合教学项目": [
        html1, html2, html3,
    ],

    "示例项目": [
        page11, page12, page13, page14, page15, page16,
    ],
}

# 创建导航
pg = st.navigation(pages)
st.set_page_config(page_title="streamlit展示", layout="wide")

pg.run()