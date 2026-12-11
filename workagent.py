import asyncio
import sys
import nest_asyncio
import os

# 必须在 import streamlit 之前执行
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
nest_asyncio.apply()

import streamlit as st
from codebuddy_agent_sdk import (
    query, 
    CodeBuddyAgentOptions,
    AssistantMessage, 
    TextBlock,
    ResultMessage
)

st.title("🤖 WorkBuddy 智能体")

# ========== 配置 Options（基于你之前的配置） ==========
# 从 secrets 读取密钥，避免硬编码
api_key = st.secrets.get("CODEBUDDY_API_KEY", "")
internet_env = st.secrets.get("CODEBUDDY_INTERNET_ENVIRONMENT", "internal")

if not api_key:
    st.error("未在 secrets 中配置 CODEBUDDY_API_KEY")
    st.stop()

options = CodeBuddyAgentOptions(
    env={
        "CODEBUDDY_API_KEY": api_key,
        "CODEBUDDY_INTERNET_ENVIRONMENT": internet_env,  # 中国版必须
    },
    permission_mode="bypassPermissions",  # 简单场景下跳过权限确认
)

# ========== 异步调用封装 ==========
async def ask_agent(prompt: str) -> dict:
    """调用 WorkBuddy Agent，返回文本和统计信息"""
    full_text = ""
    result_info = {}
    
    async for message in query(prompt=prompt, options=options):
        # 收集助手回复的文本块
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    full_text += block.text
        
        # 收集执行结果（耗时、费用等）
        if isinstance(message, ResultMessage):
            if message.subtype == "success":
                result_info = {
                    "duration_ms": message.duration_ms,
                    "cost_usd": message.total_cost_usd,
                }
    
    return {"text": full_text, "result": result_info}

# ========== Streamlit 界面 ==========
user_input = st.text_area(
    "输入你的问题：", 
    placeholder="例如：请用 Python 写一个快速排序",
    height=100
)

if st.button("发送", type="primary") and user_input.strip():
    with st.spinner("Agent 思考中..."):
        try:
            # 在 Streamlit 同步环境中运行异步函数
            response = asyncio.run(ask_agent(user_input.strip()))
            
            st.markdown("### 回复")
            st.markdown(response["text"] or "（Agent 未返回文本内容）")
            
            # 展示统计信息（可选）
            if response["result"]:
                with st.expander("执行统计"):
                    st.caption(
                        f"耗时：{response['result'].get('duration_ms', 'N/A')} ms | "
                        f"费用：${response['result'].get('cost_usd', 0):.4f} USD"
                    )
        
        except Exception as e:
            st.error(f"调用失败：{e}")
            st.exception(e)  # 开发时显示完整 traceback，生产可移除