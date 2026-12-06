# plot_utils.py
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def plot_distribution(df, column):
    fig = px.histogram(df, x=column, marginal="box", 
                       title=f"{column} 分布图",
                       color_discrete_sequence=["#4A90D9"])
    fig.update_layout(bargap=0.05)
    return fig

def plot_correlation(df):
    num_df = df.select_dtypes(include=["float64", "int64"])
    corr = num_df.corr().round(3)
    fig = px.imshow(corr, text_auto=True, aspect="auto",
                    color_continuous_scale="RdBu_r",
                    title="相关性热力图")
    return fig

