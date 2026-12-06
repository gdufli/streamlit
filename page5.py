import streamlit as st
import pandas as pd
import fintool

st.write('streamlit的数据缓存方法主要两种：@st.cache_data 和 @st.cache_resource')
with st.echo():
    @st.cache_data
    def load_data(stockcode):
        """加载数据文件，结果会被缓存"""
        df = fintool.baostockdown(stockcode)
        return df

    # 首次执行会从网络下载数据，后续再执行则从缓存读取
    df = load_data('600519')  # 贵州茅台2026上半年数据
    st.dataframe(df.head())


import joblib
with st.echo():
    @st.cache_resource
    def load_model(model_path):
        """加载机器学习模型，结果在内存中缓存"""
        with open(model_path, 'rb') as f:
            model = joblib.load(f)
        return model

    # 模型只加载一次，后续再请求将直接从缓存中获取
    model = load_model('data/iris_rfcmodel.joblib')

    # 鸢尾花预测
    input_data = [[5.1, 3.5, 1.4, 0.2]]
    prediction = model.predict(input_data)
    st.write(f'预测结果：{prediction[0]}')