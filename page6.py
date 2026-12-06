import streamlit as st
from datetime import datetime

st.write('streamlit用st.session_state字典保存会话数据，所有页面均能访问。')

if "count" not in st.session_state:
    st.session_state.count = 0
if st.button('计数加1'):
    st.session_state.count +=1
    st.write(f':blue[点击{st.session_state.count}次]')


if "user" not in st.session_state:
    st.session_state.user = None # 初始用户信息为空
username = st.text_input("用户名",value="admin")
password = st.text_input("密码(默认123)", type="password")
if st.button("登录跳转page1"):
    # 模拟登录验证
    st.session_state.user = {
            "username": username,
            "login_time": datetime.now()
        }
    if username == "admin" and password == "123":
        st.success("登录成功！")
        st.switch_page("page1.py")   # 跳转到page1
    else:
        st.error("用户名或密码错误")

st.write('会话状态及回调函数')
if "num" not in st.session_state:
    st.session_state.num = 0
def change_count(kind, change_by):
    if kind == "increase":
        st.session_state.num += change_by
    elif kind == "decrease":
        st.session_state.num -= change_by

with st.container(horizontal=True):
    st.button(
        "加5",
        on_click=change_count,  # 回调函数
        args=("increase", 5),
    )
    st.button(
        "减2",
        on_click=change_count,
        kwargs=dict(kind="decrease", change_by=2),
    )

st.write("session_state中 num的值: ", st.session_state.num)

# 重置所有状态
if st.button("清空st.session_state"):
    st.write('清空前:',st.session_state)
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.write('已清空',st.session_state)