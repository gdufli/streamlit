import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import os
import io
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, classification_report,
                             roc_auc_score, roc_curve)

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont


if 'font_prop' in st.session_state:
    font_prop =st.session_state['font_prop'] # 在首页page1中注册了字体文件
else:
    font_prop=None

# 页面配置
st.title("🏢 有监督分类模型演示")
st.markdown("上传数据，选择一个字段作为分类目标，其余字段作为特征，训练逻辑回归、决策树和随机森林三种模型并评估效果。")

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
        st.dataframe(df.head())

    # ---------- 2. 选择 y 字段与预处理 ----------
    st.header("2. 选择分类目标与数据预处理")

    candidate_y = []
    for c in df.columns:
        n_unique = df[c].nunique(dropna=True)
        if 2 <= n_unique <= 20:
            candidate_y.append(c)

    if len(candidate_y) == 0:
        st.error("数据中没有找到适合作为分类目标的字段（需为 2~20 个类别的离散字段）。")
        st.stop()

    y_col = st.selectbox(
        "选择作为 y（分类目标）的字段",
        options=candidate_y,
        help="候选字段为取值类别数在 2~20 之间的列"
    )

    
    st.caption(f"当前目标字段 `{y_col}` 的取值分布：")
    fig,ax=plt.subplots()
    s=df[y_col].value_counts()
    bars = plt.bar(s.index, s,width=0.3)
    ax.bar_label(bars,label_type='edge', padding=3)
    plt.xticks(s.index)
    st.pyplot(fig, width=600)
    
    # 其余数值字段都作为 X 变量
    all_features = [c for c in df.columns if c != y_col]
    numeric_features = df[all_features].select_dtypes(include=[np.number]).columns.tolist()

    st.subheader("特征选择")
    selected_features = st.multiselect(
        "选择用于建模的特征（默认已选数值型字段）",
        options=all_features,
        default=numeric_features[:min(10, len(numeric_features))]
    )

    if len(selected_features) == 0:
        st.warning("请至少选择一个特征")
        st.stop()

    st.subheader("缺失值处理")
    missing_method = st.radio(
        "选择缺失值填充方式（仅对数值特征生效）",
        ["均值填充", "中位数填充", "删除含缺失值的行"],
        horizontal=True
    )

    df_model = df[selected_features + [y_col]].copy()

    if missing_method == "删除含缺失值的行":
        df_model = df_model.dropna()
        st.info(f"删除缺失值后剩余 {len(df_model)} 行")
    else:
        for col in selected_features:
            if df_model[col].dtype in [np.float64, np.int64]:
                if missing_method == "均值填充":
                    df_model[col] = df_model[col].fillna(df_model[col].mean())
                else:
                    df_model[col] = df_model[col].fillna(df_model[col].median())
        st.info("已完成数值特征缺失值填充")

    # 目标字段编码为 0..n-1（兼容字符串标签与多分类）
    label_encoder = LabelEncoder()
    y_encoded = label_encoder.fit_transform(df_model[y_col])
    y_labels = label_encoder.classes_.tolist()          # 原始标签值，按编码顺序
    n_classes = len(y_labels)

    st.subheader("特征相关性热力图")
    if len(selected_features) <= 20:
        fig, ax = plt.subplots(figsize=(10, 6))
        dftmp = df_model[selected_features + [y_col]].corr(numeric_only=True)
        sns.heatmap(dftmp, annot=True, fmt=".2f", cmap="RdBu_r", ax=ax, center=0)
        ax.set_xticklabels(dftmp.columns.tolist(), rotation=45, ha='right',fontproperties=font_prop)
        ax.set_yticklabels(dftmp.index.tolist(), rotation=0,fontproperties=font_prop)
        st.pyplot(fig,width=600)
    else:
        st.info("特征数量过多（>20），跳过热力图绘制")

    # ---------- 3. 分割数据集 ----------
    st.header("3. 分割训练集与测试集")

    test_size = st.slider("测试集比例", 0.1, 0.5, 0.2, 0.05)
    random_state = st.number_input("随机种子", value=42, step=1)

    X = df_model[selected_features]

    # 分层抽样要求每类至少 2 条，否则退回普通分割
    min_class_count = pd.Series(y_encoded).value_counts().min()
    use_stratify = y_encoded if min_class_count >= 2 else None

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_encoded, test_size=test_size, random_state=int(random_state),
        stratify=use_stratify
    )

    st.write(f"训练集：{X_train.shape[0]} 条 | 测试集：{X_test.shape[0]} 条 | 类别数：{n_classes}")

    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)

    # ---------- 4. 模型训练与保存 ----------
    st.header("4. 模型训练与保存")

    if st.button("🚀 开始训练三个模型", type="primary"):
        models = {
            "逻辑回归": LogisticRegression(max_iter=1000, random_state=int(random_state)),
            "决策树": DecisionTreeClassifier(random_state=int(random_state)),
            "随机森林": RandomForestClassifier(random_state=int(random_state), n_estimators=100)
        }

        results = {}
        os.makedirs("models", exist_ok=True)

        progress = st.progress(0)
        for i, (name, model) in enumerate(models.items()):
            if name == "逻辑回归":
                model.fit(X_train_scaled, y_train)  # 逻辑回归才需要做数据标准化
                y_pred = model.predict(X_test_scaled)
                y_proba = model.predict_proba(X_test_scaled)
            else:
                model.fit(X_train, y_train)
                y_pred = model.predict(X_test)
                y_proba = model.predict_proba(X_test)

            model_path = f"models/{name}.pkl"
            joblib.dump(model, model_path)  # 将模型保存为本地文件

            if n_classes == 2:
                auc_val = roc_auc_score(y_test, y_proba[:, 1])  # 二分类
                precision_val = precision_score(y_test, y_pred, zero_division=0)
                recall_val = recall_score(y_test, y_pred, zero_division=0)
                f1_val = f1_score(y_test, y_pred, zero_division=0)
            else:
                auc_val = roc_auc_score(y_test, y_proba, multi_class="ovr", average="macro")  # 多分类
                precision_val = precision_score(y_test, y_pred, average="macro", zero_division=0)
                recall_val = recall_score(y_test, y_pred, average="macro", zero_division=0)
                f1_val = f1_score(y_test, y_pred, average="macro", zero_division=0)

            results[name] = {
                "model": model,
                "y_pred": y_pred,
                "y_proba": y_proba,
                "accuracy": accuracy_score(y_test, y_pred),
                "precision": precision_val,
                "recall": recall_val,
                "f1": f1_val,
                "auc": auc_val,
                "cm": confusion_matrix(y_test, y_pred),
                "path": model_path
            }
            progress.progress((i + 1) / len(models))

        st.success("三个模型训练完成，已保存至 `models/` 目录")
        st.session_state["results"] = results  # results是字典，内含三个模型
        st.session_state["X_train"] = X_train
        st.session_state["X_test"] = X_test
        st.session_state["y_train"] = y_train
        st.session_state["y_test"] = y_test
        st.session_state["scaler"] = scaler
        st.session_state["feature_names"] = selected_features
        st.session_state["df_model"] = df_model
        st.session_state["y_col"] = y_col
        st.session_state["y_labels"] = y_labels
        st.session_state["n_classes"] = n_classes
        st.session_state["label_encoder"] = label_encoder
        st.session_state["test_size"] = test_size
        st.session_state["random_state"] = int(random_state)

    # ---------- 5. 测试与评估 ----------
    st.header("5. 模型测试与分类效果")

    if "results" not in st.session_state:
        st.info("请先点击上方按钮训练模型。")
        st.stop()

    results = st.session_state["results"]
    X_test = st.session_state["X_test"]
    y_test = st.session_state["y_test"]
    X_train = st.session_state["X_train"]
    df_model = st.session_state["df_model"]
    selected_features = st.session_state["feature_names"]
    y_col = st.session_state["y_col"]
    y_labels = st.session_state["y_labels"]
    n_classes = st.session_state["n_classes"]
    label_encoder = st.session_state["label_encoder"]
    test_size = st.session_state["test_size"]
    random_state = st.session_state["random_state"]

    is_binary = (n_classes == 2)
    metric_suffix = "（宏平均）" if not is_binary else ""

    st.subheader("模型性能对比")
    comparison = pd.DataFrame({
        "模型": list(results.keys()),
        "准确率": [results[m]["accuracy"] for m in results],
        f"精确率{metric_suffix}": [results[m]["precision"] for m in results],
        f"召回率{metric_suffix}": [results[m]["recall"] for m in results],
        f"F1{metric_suffix}": [results[m]["f1"] for m in results],
        "AUC": [results[m]["auc"] for m in results]
    })
    st.dataframe(comparison.style.highlight_max(axis=0), use_container_width=True)
    if not is_binary:
        st.caption("多分类场景下精确率、召回率、F1 为宏平均；AUC 为 OvR 宏平均。")

    selected_model = st.selectbox("选择模型查看详细评估", list(results.keys()))
    res = results[selected_model]

    col_a, col_b, col_c, col_d = st.columns(4)
    col_a.metric("准确率", f"{res['accuracy']:.3f}")
    col_b.metric("精确率", f"{res['precision']:.3f}")
    col_c.metric("召回率", f"{res['recall']:.3f}")
    col_d.metric("F1 分数", f"{res['f1']:.3f}")

    col_left, col_right = st.columns(2)
    with col_left:
        st.subheader("混淆矩阵")
        fig_cm, ax_cm = plt.subplots(figsize=(6, 5))
        sns.heatmap(res["cm"], annot=True, fmt="d", cmap="Blues",
                    xticklabels=[f"{str(l)}" for l in y_labels],
                    yticklabels=[f"{str(l)}" for l in y_labels], ax=ax_cm)
        ax_cm.set_ylabel("实际",fontproperties=font_prop)
        ax_cm.set_xlabel("预测",fontproperties=font_prop)
        st.pyplot(fig_cm,width=600)

    with col_right:
        st.subheader("分类报告")
        report = classification_report(
            y_test, res["y_pred"],
            labels=list(range(n_classes)),
            target_names=[str(l) for l in y_labels],
            output_dict=True, zero_division=0
        )
        st.dataframe(pd.DataFrame(report).transpose())

    # ROC 曲线：二分类画单条；多分类对每个类别画 OvR 曲线
    st.subheader("ROC 曲线")
    if is_binary:
        fig_roc, ax_roc = plt.subplots(figsize=(6, 5))
        for name in results:
            fpr, tpr, _ = roc_curve(y_test, results[name]["y_proba"][:, 1])
            ax_roc.plot(fpr, tpr, label=f"{name} (AUC={results[name]['auc']:.3f})")
        ax_roc.plot([0, 1], [0, 1], "k--", label="随机猜测")
        ax_roc.set_xlabel("假正率 (FPR)",fontproperties=font_prop)
        ax_roc.set_ylabel("真正率 (TPR)",fontproperties=font_prop)
        ax_roc.legend(prop=font_prop)
        st.pyplot(fig_roc,width=600)
    else:
        st.caption("多分类 ROC：以选中模型为例，对每个类别绘制“该类 vs 其余”曲线。")
        fig_roc, ax_roc = plt.subplots(figsize=(7, 6))
        for idx, label in enumerate(y_labels):
            y_bin = (y_test == idx).astype(int)
            fpr, tpr, _ = roc_curve(y_bin, res["y_proba"][:, idx])
            ax_roc.plot(fpr, tpr, label=f"类别 {label}")
        ax_roc.plot([0, 1], [0, 1], "k--", label="随机猜测")
        ax_roc.set_xlabel("假正率 (FPR)",fontproperties=font_prop)
        ax_roc.set_ylabel("真正率 (TPR)",fontproperties=font_prop)
        ax_roc.legend(prop=font_prop)
        st.pyplot(fig_roc,width=600)

    # 单样本预测
    st.subheader("查看单个测试样本的预测结果")
    X_test_df = X_test.reset_index(drop=True)
    y_test_series = pd.Series(y_test).reset_index(drop=True)

    sample_idx = st.selectbox(
        "选择测试集中的一个样本",
        options=range(len(X_test_df)),
        format_func=lambda i: f"样本 #{i} (实际: {label_encoder.inverse_transform([y_test_series.iloc[i]])[0]})"
    )

    sample = X_test_df.iloc[[sample_idx]]

    if selected_model == "逻辑回归":
        sample_input = st.session_state["scaler"].transform(sample)
    else:
        sample_input = sample

    pred_encoded = res["model"].predict(sample_input)[0]
    pred_label = label_encoder.inverse_transform([pred_encoded])[0]
    proba_arr = res["model"].predict_proba(sample_input)[0]
    actual_label = label_encoder.inverse_transform([y_test_series.iloc[sample_idx]])[0]

    st.write(f"**实际标签**：{actual_label}")
    st.write(f"**模型预测**：{pred_label}")

    proba_df = pd.DataFrame({
        "类别": [str(l) for l in label_encoder.classes_],
        "预测概率": [f"{p:.2%}" for p in proba_arr]
    })
    st.dataframe(proba_df, use_container_width=True)

    if pred_encoded == y_test_series.iloc[sample_idx]:
        st.success("✅ 预测正确")
    else:
        st.error("❌ 预测错误")

    with st.expander("查看该样本的特征值"):
        st.dataframe(sample.T)

    # ---------- 6. PDF 报告导出 ----------
    st.header("6. 导出 PDF 报告")

    if st.button("📄 生成 PDF 报告"):
        pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer, pagesize=A4,
            leftMargin=2 * cm, rightMargin=2 * cm,
            topMargin=2 * cm, bottomMargin=2 * cm
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "CNTitle", parent=styles["Title"],
            fontName="STSong-Light", fontSize=18, leading=24
        )
        h2_style = ParagraphStyle(
            "CNH2", parent=styles["Heading2"],
            fontName="STSong-Light", fontSize=13, leading=18, spaceBefore=12
        )
        body_style = ParagraphStyle(
            "CNBody", parent=styles["BodyText"],
            fontName="STSong-Light", fontSize=10, leading=15
        )

        story = []
        story.append(Paragraph("分类预测报告", title_style))
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph("一、数据概况", h2_style))
        n_total = len(df_model)
        label_counts = df_model[y_col].value_counts().to_dict()
        label_desc = "，".join([f"{k}: {v} 条" for k, v in label_counts.items()])
        story.append(Paragraph(
            f"建模样本共 {n_total} 条。目标字段为 `{y_col}`，类别数 {n_classes}，"
            f"类别分布：{label_desc}。选用特征 {len(selected_features)} 个："
            f"{'、'.join(selected_features)}。", body_style))
        story.append(Paragraph(
            f"训练集 {len(X_train)} 条，测试集 {len(X_test)} 条，"
            f"测试集比例 {test_size:.0%}，随机种子 {random_state}。", body_style))
        story.append(Spacer(1, 0.3 * cm))

        story.append(Paragraph("二、模型性能对比", h2_style))
        header = ["模型", "准确率", "精确率" + ("(宏)" if not is_binary else ""),
                  "召回率" + ("(宏)" if not is_binary else ""),
                  "F1" + ("(宏)" if not is_binary else ""), "AUC"]
        table_data = [header]
        for name in results:
            r = results[name]
            table_data.append([
                name,
                f"{r['accuracy']:.3f}", f"{r['precision']:.3f}",
                f"{r['recall']:.3f}", f"{r['f1']:.3f}", f"{r['auc']:.3f}"
            ])
        perf_table = Table(table_data, colWidths=[3 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm])
        perf_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F2F2F2")]),
        ]))
        story.append(perf_table)
        story.append(Spacer(1, 0.5 * cm))

        story.append(Paragraph("三、混淆矩阵", h2_style))
        for name in results:
            r = results[name]
            story.append(Paragraph(f"{name}", body_style))
            fig_cm, ax_cm = plt.subplots(figsize=(5, 4))
            sns.heatmap(r["cm"], annot=True, fmt="d", cmap="Blues",
                        xticklabels=[f"预测{str(l)}" for l in y_labels],
                        yticklabels=[f"实际{str(l)}" for l in y_labels], ax=ax_cm)
            ax_cm.set_ylabel("实际",fontproperties=font_prop)
            ax_cm.set_xlabel("预测",fontproperties=font_prop)
            img_cm = io.BytesIO()
            fig_cm.savefig(img_cm, format="png", dpi=120, bbox_inches="tight")
            plt.close(fig_cm)
            img_cm.seek(0)
            story.append(Image(img_cm, width=8 * cm, height=6.4 * cm))
            story.append(Spacer(1, 0.3 * cm))

        story.append(Paragraph("四、选中模型的分类报告", h2_style))
        story.append(Paragraph(f"当前选中模型：{selected_model}", body_style))
        report = classification_report(
            y_test, res["y_pred"],
            labels=list(range(n_classes)),
            target_names=[str(l) for l in y_labels],
            output_dict=True, zero_division=0
        )
        report_data = [["类别", "精确率", "召回率", "F1", "样本数"]]
        for label in y_labels:
            key = str(label)
            report_data.append([
                key,
                f"{report[key]['precision']:.3f}",
                f"{report[key]['recall']:.3f}",
                f"{report[key]['f1-score']:.3f}",
                f"{int(report[key]['support'])}"
            ])
        report_data.append([
            "宏平均",
            f"{report['macro avg']['precision']:.3f}",
            f"{report['macro avg']['recall']:.3f}",
            f"{report['macro avg']['f1-score']:.3f}",
            f"{int(report['macro avg']['support'])}"
        ])
        report_table = Table(report_data, colWidths=[2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm, 2.5 * cm])
        report_table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, -1), "STSong-Light"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4472C4")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        story.append(report_table)

        doc.build(story)
        buffer.seek(0)

        st.success("PDF 报告生成完成")
        st.download_button(
            label="⬇️ 下载 PDF 报告",
            data=buffer,
            file_name="分类预测报告.pdf",
            mime="application/pdf"
        )