import sqlite3
import pandas as pd
import streamlit as st
import sqlalchemy
#from sqlalchemy import text
#from sqlalchemy import create_engine

# 连接SQLite数据库（文件会自动创建）
def create_db():
    conn = sqlite3.connect('data/myapp.db')
    cursor = conn.cursor()
    # 创建表（如果不存在）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            city TEXT
        )
    ''')
    conn.commit()
    conn.close()     # 关闭连接

create_db()  # 创建数据库

st.write('示例数据库为sqlite3, 对应 data/myapp.db 文件')
engine = sqlalchemy.create_engine("sqlite:///data/myapp.db")

df = pd.read_sql("SELECT * FROM users", engine) # 读取数据
st.table(df)

# 新增记录
with st.form("add_form", enter_to_submit=False):  # 表单
    col1, col2, col3 = st.columns(3)
    with col1:
        name = st.text_input("姓名")
    with col2:
        age = st.number_input("年龄", 0, 120, 20)
    with col3:
        city = st.text_input("城市",value="广州")
    
    if st.form_submit_button("添加"):
        df_new = pd.DataFrame([[name, age, city]], columns=["name", "age", "city"])
        df_new.to_sql("users", engine, if_exists="append", index=False)
        st.success("添加成功！")
        st.rerun()  # 重新运行，刷新数据
   
    userid = st.number_input("待修改记录的ID(修改数据在上面框中输入)",3)    
    if st.form_submit_button("修改"):
        sql = sqlalchemy.text("UPDATE users SET name=:name, age=:age, city=:city WHERE id=:id")
        with engine.connect() as conn:
            result = conn.execute(sql, {"name": name, "age": age, "city": city, "id": userid})
            conn.commit()
            if result.rowcount > 0:
                st.success(f"ID {userid} 修改成功！")
                # 刷新页面重新加载数据
                st.rerun() 
            else:
                st.error(f"未找到 ID 为 {userid} 的记录")        
                 
delete_id = st.number_input("输入要删除的ID", 1)
if st.button("删除"):
    with engine.connect() as conn:
        conn.execute(sqlalchemy.text(f"DELETE FROM users WHERE id = {delete_id}"))  # 新版sqlalchemy必须将字符串用text处理，防止SQL注入
        conn.commit()
    st.success("删除成功！")
    st.rerun()