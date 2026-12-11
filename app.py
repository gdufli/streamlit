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
page9 = st.Page("page9.py", title="时间序列", icon="📈")
page10 = st.Page("page10.py", title="仪表盘", icon="📟")
page11 = st.Page("1/showfin.py", title="示例1(股票指标)", icon="📈")
page12 = st.Page("2/showdata.py", title="示例2(数据上传并展示)", icon="📉")
page13 = st.Page("chatbot.py", title="示例3(聊天机器人)", icon="🤖")
page14 = st.Page("supervised.py", title="示例4(有监督学习)", icon="🏢")
page15 = st.Page("unsupervised.py", title="示例5(无监督学习)", icon="🔍")
page16 = st.Page("workagent.py", title="示例6(workbuddy智能体)", icon="🤖")

# 创建导航
pg = st.navigation([page1, page2, page3, page4, page5, page6,
                    page7,page8,page9,page10,page11,page12,
                    page13,  # 聊天, 需要 deepseek 的 API_KEY
                    page14,page15,
                    page16, # 智能体, 需要 workbuddy的API_KEY
                    ])
st.set_page_config(page_title="streamlit展示", layout="wide")

pg.run()