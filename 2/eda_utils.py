# eda_utils.py
import pandas as pd
import numpy as np

def basic_stats(df):
    num_cols = df.select_dtypes(include=[np.number]).columns
    stats = []
    for col in num_cols:
        s = df[col].dropna()
        stats.append({
            "变量": col,
            "样本量": len(s),
            "均值": round(s.mean(), 2),
            "标准差": round(s.std(), 2),
            "最小值": round(s.min(), 2),
            "25%分位": round(s.quantile(0.25), 2),
            "中位数": round(s.median(), 2),
            "75%分位": round(s.quantile(0.75), 2),
            "最大值": round(s.max(), 2),
            "偏度": round(s.skew(), 3),
            "峰度": round(s.kurtosis(), 3)
        })
    return pd.DataFrame(stats)

def missing_analysis(df):
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    result = pd.DataFrame({
        "列名": df.columns,
        "缺失数量": missing.values,
        "缺失比例(%)": missing_pct.values
    })
    return result[result["缺失数量"] > 0].sort_values("缺失比例(%)", ascending=False)