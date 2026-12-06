# page4.py
import streamlit as st

from PIL import Image, ImageFilter
import io

st.subheader('显示图片')
col1,col2 = st.columns(2)
with col1:
    # 方式一：从本地文件加载
    st.image("data/cat.jpg", caption="小猫", width=350)
with col2:
    # 方式二：从PIL Image对象加载
    img = Image.open("data/fengjing.jpeg")
    st.image(img, caption="PIL图片", width=200)


st.subheader("🖼️ 图片滤镜工具")
uploaded_img = st.file_uploader("上传图片", type=["png", "jpg", "jpeg"])

col3,col4 = st.columns(2)
if uploaded_img is not None:
    # 打开图片
    with col3:
        img = Image.open(uploaded_img)
        st.image(img, caption="原图", width=250)
    
    # 选择滤镜
    filter_option = st.selectbox(
        "选择滤镜效果",
        ["原图", "模糊", "轮廓", "浮雕", "边缘增强"]
    )
    
    # 应用滤镜
    if filter_option == "模糊":
        processed = img.filter(ImageFilter.BLUR)
    elif filter_option == "轮廓":
        processed = img.filter(ImageFilter.CONTOUR)
    elif filter_option == "浮雕":
        processed = img.filter(ImageFilter.EMBOSS)
    elif filter_option == "边缘增强":
        processed = img.filter(ImageFilter.EDGE_ENHANCE)
    else:
        processed = img
    
    with col4:
        st.image(processed, caption=f"效果: {filter_option}", width=250)
    
    # 准备下载
    buf = io.BytesIO()
    processed.save(buf, format="PNG")
    byte_im = buf.getvalue()
    
    st.download_button(
        label="💾 下载处理后的图片",
        data=byte_im,
        file_name=f"filtered_{uploaded_img.name}",
        mime="image/png"
    )


# 音频播放
st.write('wav波形文件')
audio_file = open("data/Ring10.wav", "rb")
audio_bytes = audio_file.read()
st.audio(audio_bytes, format="audio/wav", start_time=10,width=500)

st.write("播放视频")
st.video("https://www.w3schools.com/html/mov_bbb.mp4",width=600)


camera_on = st.checkbox(":blue[开启摄像头]", value=False)
if camera_on:
    picture = st.camera_input("请按下面的【Take Photo】按钮拍照...",width=600)
    if picture:
        st.image(picture,width=600)