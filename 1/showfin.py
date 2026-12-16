import streamlit as st
import pandas as pd
import numpy as np
import baostock as bs
from datetime import datetime, timedelta
import matplotlib.pyplot as plt  # 导入plt
import fintool
import re 
plt.rcParams['font.sans-serif'] = ['SimHei']  # 中文黑体，确保中文显示正常
plt.rcParams['axes.unicode_minus'] = False  # 确保负号显示正常
plt.rcParams['lines.linewidth'] = 1 # 默认线宽1

st.set_page_config(layout="wide")

# 当用户改变了上方的下拉框时，这个函数会最先执行
def clear_stock_code():
    # 将股票代码输入框对应的 session_state 清空
    st.session_state.stock_code = ""

# ---------- 左侧控件 ----------
with st.sidebar:
    st.header("配置")
    index_options = {
        "上证指数": "sh.000001",
        "深证成指": "sz.399001",
        "沪深300": "sh.000300",
        "创业板指": "sz.399006",
    }
    selected_name = st.selectbox("选择指数", list(index_options.keys()),on_change=clear_stock_code)
    symbol = index_options[selected_name]

    stock_code=st.text_input('或输入股票代码(6位)',key="stock_code")
    if stock_code:  # 如果有输入股票代码，则优先下载股票数据
            if not re.match(r"^\d{6}$", stock_code):
                st.error("❌ 格式错误：股票代码必须是 6 位纯数字（例如：600519）")
            else:
                symbol=stock_code 
                selected_name=stock_code

    st.subheader("技术指标")
    col1, col2, col3 = st.columns(3)
    # 将三个复选框分别放入对应的列中
    with col1:
        show_sma5 = st.checkbox("SMA5", value=False)  
    with col2:
        show_sma20 = st.checkbox("SMA20", value=True) 
    with col3:
        show_sma60 = st.checkbox("SMA60", value=False)
  
    show_boll = st.checkbox("BOLL", value=False)
    show_rsi = st.checkbox("RSI", value=False)
    show_macd = st.checkbox("MACD", value=False)
    
    days = st.slider("获取从当前日期往前推 N 天的数据", 60, 500, 200, step=20)  # 60-500， 初始200，步长20

# ---------- Baostock 数据获取 ----------
@st.cache_data(ttl=3600)  # ttl表示缓存有效期3600秒，即1小时
def load_data(symbol: str, days: int):
    # 计算日期范围
    end_date = datetime.today().strftime("%Y-%m-%d")
    start_date = (datetime.today() - timedelta(days=days + 30)).strftime("%Y-%m-%d")
    df = fintool.baostockdown(symbol,start_date, end_date)
    return df

df = load_data(symbol, days)
if df.empty:
    st.warning(f"未获取到数据，请检查股票代码{symbol}是否正确或稍后重试。")
    st.stop()

# ---------- 指标计算
close = df['close']
showcolumns=['close']  # 第1个子图中要绘制折线的列

if show_sma5:
    df["SMA_5"] = close.rolling(5).mean()
    showcolumns.append("SMA_5")
if show_sma20:    
    df["SMA_20"] = close.rolling(20).mean()
    showcolumns.append("SMA_20")
if show_sma60:    
    df["SMA_60"] = close.rolling(50).mean()
    showcolumns.append("SMA_60")


if show_boll:  # 布林线
    period = 20
    df["BOLL_MID"] = close.rolling(period).mean()
    std = close.rolling(period).std()
    df["BOLL_UPPER"] = df["BOLL_MID"] + 2 * std
    df["BOLL_LOWER"] = df["BOLL_MID"] - 2 * std
    showcolumns.extend(["BOLL_UPPER","BOLL_MID","BOLL_LOWER"])

row = 1  # 需要几行对应几个子图
if show_rsi:
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs_val = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs_val))
    row +=1

if show_macd:
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    df["DIF"] = ema_fast - ema_slow
    df["DEA"] = df["DIF"].ewm(span=9, adjust=False).mean()
    df["MACD_BAR"] = (df["DIF"] - df["DEA"]) * 2
    row +=1

# ---------- 绘图
st.subheader(selected_name)
st.write('左侧下边栏可勾选显示不同股票技术指标')

if row==3:
    rations=[3,1,1]  # 子图比例划分
elif row==2:
    rations=[3,1]
else:
    rations=[1]

fig,ax=plt.subplots(row,1,figsize=(10,8),sharex=True,gridspec_kw={'height_ratios': rations})

if row>1:
    df[showcolumns].plot(ax=ax[0])
else:
    df[showcolumns].plot(ax=ax)

rownow=0  # 当前第几个子图
if show_rsi:
    rownow +=1
    df['RSI'].plot(ax=ax[rownow],ylabel='RSI',lw=1)
    ax[rownow].axhline(30,color='red',ls='--',alpha=0.5)  # 超卖线
    ax[rownow].axhline(70,color='red',ls='--',alpha=0.5)  # 超买线
    ax[rownow].set_yticks([30,50,70])

if show_macd:
    rownow +=1
    colors=np.where(df['DIF'] > df['DEA'],'red','green')
    ax[rownow].bar(x=df.index, height=df["MACD_BAR"],color=colors)
    df[['DIF','DEA']].plot(ax=ax[rownow],ylabel='MACD')
    

st.pyplot(fig)  # 显示pyplot画的图
st.subheader('原始数据')
st.dataframe(
    df,
    column_config={
        "date": st.column_config.DateColumn(
            "date", 
            format="YYYY-MM-DD"  # 强制只显示年月日
        )
    }
)  # 显示数据框
