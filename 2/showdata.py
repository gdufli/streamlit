import streamlit as st
import pandas as pd
import numpy as np

from pathlib import Path
import sys
# 将当前文件所在的目录加入搜索路径,以便找到本目录中的eda_utils，plot_utils
sys.path.append(str(Path(__file__).parent))

from eda_utils import  basic_stats, missing_analysis
from plot_utils import plot_distribution, plot_correlation

st.title("📊 数据探索分析平台")
st.write('请先在侧边栏上传数据CSV文件')
uploaded_file = st.sidebar.file_uploader("上传CSV文件", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"读取文件失败: {e}")
        st.stop()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("统计摘要")
        st.dataframe(basic_stats(df))
        
    with col2:
        st.subheader("缺失值分析")
        missing_df = missing_analysis(df)
        if len(missing_df) > 0:
            st.dataframe(missing_df)
        else:
            st.success("数据集无缺失值！")
    
    st.subheader("单变量分布")
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    selected_col = st.selectbox("选择变量", num_cols)
    st.plotly_chart(plot_distribution(df, selected_col), use_container_width=True)
    
    st.subheader("相关性分析")
    if len(num_cols) >= 2:
        st.plotly_chart(plot_correlation(df), use_container_width=True)
    else:
        st.warning("数值型变量不足2个，无法生成相关性热力图")