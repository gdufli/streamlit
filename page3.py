# page3.py
import streamlit as st
import pandas as pd

# 生成示例数据
df = pd.DataFrame({
    "姓名": ["张三", "李四", "王五"],
    "分数": [85, 92, 78]
})
st.write('数据如下：')
st.table(df)

st.subheader('文件下载')

col1,col2=st.columns(2)
with col1:
    csv = df.to_csv(index=False).encode("gbk") # 将DataFrame转为CSV字节串
    st.download_button(
        label="📥 下载CSV文件",
        data=csv,
        file_name="成绩表.csv",
        mime="text/csv"  
    )

with col2:
    from io import BytesIO
    buffer = BytesIO()
    # 将 DataFrame 写入缓冲区
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Sheet1')
    # 关键一步：将指针移回开头，否则下载的是空文件
    buffer.seek(0)
    st.download_button(
        label="📥 下载xlsx文件",
        data=buffer,
        file_name="成绩表.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

st.subheader('文件上传')
uploaded_file = st.file_uploader("请上传CSV或xlsx文件", type=["csv","xlsx"])
if uploaded_file is not None:
    # 读取上传的文件
    if uploaded_file.name[-3:].lower()=='csv': # 扩展名
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)   
    st.dataframe(df)
    
    # 展示文件信息
    st.write(f"文件名: {uploaded_file.name}")
    st.write(f"文件大小: {uploaded_file.size / 1024:.2f} KB")