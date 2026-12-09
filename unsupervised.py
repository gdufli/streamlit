import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import io
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans, DBSCAN
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
import os

# 页面配置
st.title("🔍 无监督学习演示 (聚类与降维)")
st.markdown("上传数据，选择特征，体验 K-Means、DBSCAN 聚类和 PCA 降维可视化。")

# 设置中文字体，防止图表乱码（针对 Windows/Linux 常见字体）
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False


# 上传的 .ttc 字体文件路径
import matplotlib.font_manager as fm
font_path = "wqy-microhei.ttc"
font_prop = fm.FontProperties(fname=font_path)
if not os.path.exists(font_path):
    st.write('缺少Linux平台上使用的 wqy-microhei.ttc中文字体文件')

# ---------- 1. 文件上传 ----------
st.header("1. 上传数据文件")
uploaded_file = st.file_uploader("选择 CSV 或 Excel 文件", type=["csv", "xlsx"])

if uploaded_file is not None:
    if uploaded_file.name.endswith(".csv"):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    st.success(f"数据加载成功：{df.shape[0]} 行，{df.shape[1]} 列")
    
    with st.expander("查看原始数据预览"):
        st.dataframe(df.head(10))

    # ---------- 2. 特征选择与预处理 ----------
    st.header("2. 特征选择与预处理")
    
    # 无监督算法通常只接受数值型特征
    numeric_features = df.select_dtypes(include=[np.number]).columns.tolist()
    
    if len(numeric_features) < 2:
        st.error("数据中数值型特征少于 2 个，无法进行聚类和降维。")
        st.stop()
        
    selected_features = st.multiselect(
        "选择用于聚类的数值特征（建议选择 2 个以上）",
        options=numeric_features,
        default=numeric_features[:min(5, len(numeric_features))]
    )
    
    if len(selected_features) < 2:
        st.warning("请至少选择 2 个特征。")
        st.stop()

    # 缺失值处理
    missing_method = st.radio("缺失值填充方式", ["均值填充", "中位数填充", "删除含缺失值的行"], horizontal=True)
    df_model = df[selected_features].copy()
    
    if missing_method == "删除含缺失值的行":
        df_model = df_model.dropna()
        st.info(f"删除缺失值后剩余 {len(df_model)} 行")
    else:
        for col in selected_features:
            if missing_method == "均值填充":
                df_model[col] = df_model[col].fillna(df_model[col].mean())
            else:
                df_model[col] = df_model[col].fillna(df_model[col].median())
        st.info("已完成缺失值填充")

    # 标准化（无监督算法必需步骤）
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_model)

    # ---------- 3. 算法选择与参数设置 ----------
    st.header("3. 选择算法与参数")
    
    algo = st.selectbox("选择聚类算法", ["K-Means 聚类", "DBSCAN 聚类"])
    
    if algo == "K-Means 聚类":
        n_clusters = st.slider("选择簇的数量 (K)", min_value=2, max_value=10, value=3)
        st.caption("💡 提示：可以通过下方的『肘部法则』辅助选择最佳 K 值。")
    else:
        col1, col2 = st.columns(2)
        with col1:
            eps = st.slider("邻域半径 (eps)", min_value=0.1, max_value=2.0, value=0.5, step=0.1)
        with col2:
            min_samples = st.slider("核心点最小样本数 (min_samples)", min_value=2, max_value=20, value=5)

    # ---------- 4. 模型训练与可视化 ----------
    st.header("4. 模型训练与可视化")
    
    if st.button("🚀 运行聚类分析", type="primary"):
        # 执行聚类
        if algo == "K-Means 聚类":
            model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            labels = model.fit_predict(X_scaled)
            centers = model.cluster_centers_
        else:
            model = DBSCAN(eps=eps, min_samples=min_samples)
            labels = model.fit_predict(X_scaled)
            centers = None

        df_model["Cluster"] = labels
        
        # 计算轮廓系数（如果聚类数量合理）
        n_found_clusters = len(set(labels)) - (1 if -1 in labels else 0)
        if n_found_clusters > 1:
            sil_score = silhouette_score(X_scaled, labels)
            st.metric("轮廓系数 (Silhouette Score)", f"{sil_score:.3f}", help="越接近 1 表示聚类效果越好；若为负，说明聚类效果差。")
        else:
            st.warning("当前参数下未能形成有效聚类（或只有 1 个簇），无法计算轮廓系数。")

        # PCA 降维可视化
        st.subheader("PCA 降维散点图")
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(X_scaled)
        
        fig_pca, ax_pca = plt.subplots(figsize=(6, 4))
        scatter = sns.scatterplot(
            x=X_pca[:, 0], y=X_pca[:, 1], 
            hue=labels, palette="tab10", 
            style=(labels == -1), markers={True: 'X', False: 'o'},
            s=100, ax=ax_pca
        )
        
        # 如果是 K-Means，把聚类中心也画上去
        if centers is not None:
            centers_pca = pca.transform(centers)
            ax_pca.scatter(centers_pca[:, 0], centers_pca[:, 1], c='black', marker='*', s=250, label='Cluster Center')
            
        ax_pca.set_xlabel(f"主成分 1 (解释方差 {pca.explained_variance_ratio_[0]:.1%})",fontproperties=font_prop)
        ax_pca.set_ylabel(f"主成分 2 (解释方差 {pca.explained_variance_ratio_[1]:.1%})",fontproperties=font_prop)
        ax_pca.set_title(f"{algo} 聚类结果 (PCA 降维)",fontproperties=font_prop)
        
        # 处理图例（只保留一份）
        handles, labels_legend = ax_pca.get_legend_handles_labels()
        unique_labels = dict(zip(labels_legend, handles))
        ax_pca.legend(unique_labels.values(), unique_labels.keys(), title="Cluster")
        
        st.pyplot(fig_pca,width=600)

        # 聚类结果展示
        st.subheader("带有聚类标签的数据预览")
        st.dataframe(df_model.head(20))
        
        # 提供下载
        csv_buffer = io.StringIO()
        df_model.to_csv(csv_buffer, index=False, encoding="utf-8-sig")
        st.download_button(
            label="⬇️ 下载带聚类标签的数据 (CSV)",
            data=csv_buffer.getvalue(),
            file_name="clustered_data.csv",
            mime="text/csv"
        )

        # 附加功能：K-Means 肘部法则
        if algo == "K-Means 聚类":
            st.subheader("💡 附加参考：肘部法则 (Elbow Method)")
            st.markdown("观察 SSE（误差平方和）随 K 值增加的变化，寻找拐点。")
            
            sse = []
            k_range = range(1, 11)
            for k in k_range:
                km = KMeans(n_clusters=k, random_state=42, n_init=10)
                km.fit(X_scaled)
                sse.append(km.inertia_)
                
            fig_elbow, ax_elbow = plt.subplots()
            ax_elbow.plot(k_range, sse, marker='o', linestyle='-', color='b')
            ax_elbow.set_xlabel("簇的数量 (K)",fontproperties=font_prop)
            ax_elbow.set_ylabel("SSE (误差平方和)",fontproperties=font_prop)
            ax_elbow.set_title("K-Means 肘部法则",fontproperties=font_prop)
            ax_elbow.grid(True)
            st.pyplot(fig_elbow,width=600)