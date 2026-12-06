import streamlit as st
import pandas as pd
import numpy as np
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
import joblib
import os


st.header("关于鸢尾花数据集")
st.write("""
该数据集包含 150 个样本，分为 3 个品种：
- **Setosa** (山鸢尾)
- **Versicolor** (变色鸢尾)
- **Virginica** (维吉尼亚鸢尾)

每个样本有 4 个特征：花萼长度、花萼宽度、花瓣长度、花瓣宽度。
""")

# 展示数据集预览
iris = load_iris()
df = pd.DataFrame(iris.data, columns=iris.feature_names)
df['target'] = [iris.target_names[i] for i in iris.target]
np.random.seed(42)
idx = np.random.randint(0,150,5)
st.dataframe(df.iloc[idx])

# ==========================================
# 1. 定义数据加载和训练函数（只有在模型文件不存在时才执行）
# ==========================================
def train_and_save_model():
    # 加载数据集
    iris = load_iris()
    X, y = iris.data, iris.target
    
    # 训练模型
    model = RandomForestClassifier(random_state=42)
    model.fit(X, y)
    
    # 使用 joblib 保存模型
    joblib.dump(model, MODEL_PATH)
    return model, iris.target_names

MODEL_PATH = "data/iris_rfcmodel.joblib"  # 模型文件
@st.cache_resource
def get_model():
    """
    尝试加载本地模型，如果不存在则训练并保存。
    使用 st.cache_resource 保证模型在内存中只加载一次。
    """
    if os.path.exists(MODEL_PATH):
        # 加载已有模型
        model = joblib.load(MODEL_PATH)
        st.success(f"✅ 成功加载本地已有模型{MODEL_PATH}")
    else:
        # 训练并保存新模型
        with st.spinner("首次运行，正在训练并保存模型..."):
            model, _ = train_and_save_model()
        st.info(f"✨ 模型已训练完成并保存到本地{MODEL_PATH}")
        
    # 返回模型和目标类别名称
    iris = load_iris()
    return model, iris.target_names

# 获取模型
model, target_names = get_model()

# ==========================================
# 2. 页面 UI 设计
# ==========================================
st.title("🌸 鸢尾花 (Iris) 分类预测模型")
st.write("请输入鸢尾花的各项特征尺寸，模型将预测其所属品种。")

# 使用表单收集输入
with st.form(key='iris_pred_form', enter_to_submit=False):
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("花萼 (Sepal)")
        sepal_length = st.slider("花萼长度 (cm)", min_value=4.0, max_value=8.0, value=5.1, step=0.1)
        sepal_width = st.slider("花萼宽度 (cm)", min_value=2.0, max_value=4.5, value=3.5, step=0.1)
        
    with col2:
        st.subheader("花瓣 (Petal)")
        petal_length = st.slider("花瓣长度 (cm)", min_value=1.0, max_value=7.0, value=1.4, step=0.1)
        petal_width = st.slider("花瓣宽度 (cm)", min_value=0.1, max_value=2.5, value=0.2, step=0.1)
        
    # 强制点击提交按钮
    submitted = st.form_submit_button("开始预测")

# ==========================================
# 3. 预测逻辑
# ==========================================
if submitted:
    # 将输入数据组合成模型需要的格式 (1行4列)
    input_data = [[sepal_length, sepal_width, petal_length, petal_width]]
    
    # 预测类别和概率
    prediction = model.predict(input_data)[0]
    probabilities = model.predict_proba(input_data)[0]
    predicted_name = target_names[prediction]
    
    # 展示结果
    st.success(f"**预测结果：** 该鸢尾花属于 **{predicted_name}**")
    
    # 展示各品种的预测概率（可视化）
    st.write("### 各品种预测概率：")
    
    # 将概率转换为 DataFrame 方便用进度条展示
    prob_df = pd.DataFrame({
        "品种": target_names,
        "概率": probabilities
    })
    
    for index, row in prob_df.iterrows():
        st.write(f"**{row['品种']}**: {row['概率']*100:.1f}%")
        st.progress(float(row['概率']))

