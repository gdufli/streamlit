import streamlit as st
from openai import OpenAI

# 1. 先在deepseek 注册，获取API_KEY
# 2. 安装deepseek 的接口，  pip install openai
# 3. 在 .streamlit/.secrets.toml 文件中写入配置信息，详情问 deepseek
#  运行后如报错，可能需要升级库，如右所示 pip install "brotli>=1.2.0"

with st.sidebar:
    if st.button("清空聊天"):
        st.session_state.messages = []
        st.rerun()

st.subheader("💬 我的聊天机器人(deepseek)")
# 初始化 OpenAI 客户端（从 secrets 读取配置）
client = OpenAI(
    api_key=st.secrets["LLM_API_KEY"],   # 你的deepseek 的API_KEY
    base_url=st.secrets["LLM_BASE_URL"],
)

# 1. 初始化会话历史：Streamlit 每次交互都会重跑脚本，必须用 session_state 保存
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": "你是一个乐于助人的助手。"}
    ]

# 2. 遍历并展示所有历史消息
for msg in st.session_state.messages:
    # 跳过 system 消息，不需要展示给用户
    if msg["role"] == "system":
        continue
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 3. 接收用户输入并处理
if prompt := st.chat_input("说点什么吧..."):
    # 把用户消息加入历史
    st.session_state.messages.append({"role": "user", "content": prompt})
    # 在界面上立即显示用户消息
    with st.chat_message("user"):
        st.markdown(prompt)

    # 4. 调用大模型生成回复（使用流式输出让体验更好）
    with st.chat_message("assistant"):
        # st.write_stream 会自动处理流式数据并逐字显示
        stream = client.chat.completions.create(
            model=st.secrets["LLM_MODEL"],
            messages=st.session_state.messages,
            stream=True,
        )
        response = st.write_stream(stream)

    # 把助手的完整回复也加入历史，这样下次对话时模型能记住上下文
    st.session_state.messages.append({"role": "assistant", "content": response})
