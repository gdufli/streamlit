import streamlit as st
import pandas as pd
import numpy as np
import baostock as bs
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

st.set_page_config(layout="wide")

# ---------- 左侧控件 ----------
with st.sidebar:
    st.header("配置")

    index_options = {
        "上证指数": "sh.000001",
        "深证成指": "sz.399001",
        "沪深300": "sh.000300",
        "创业板指": "sz.399006",
    }
    selected_name = st.selectbox("选择指数", list(index_options.keys()))
    symbol = index_options[selected_name]

    st.subheader("技术指标")
    show_rsi = st.checkbox("RSI", value=False)
    show_macd = st.checkbox("MACD", value=False)
    show_boll = st.checkbox("BOLL", value=False)
    show_sma = st.checkbox("SMA", value=False)
    show_ema = st.checkbox("EMA", value=False)

    days = st.slider("数据天数", 60, 500, 200, step=20)

# ---------- Baostock 数据获取 ----------
@st.cache_data(ttl=3600)
def load_data(symbol: str, days: int):
    # 登录
    lg = bs.login()
    if lg.error_code != '0':
        st.error(f"Baostock 登录失败: {lg.error_msg}")
        return pd.DataFrame()

    # 计算日期范围
    end_date = datetime.today().strftime("%Y-%m-%d")
    start_date = (datetime.today() - timedelta(days=days + 30)).strftime("%Y-%m-%d")

    rs = bs.query_history_k_data_plus(
        symbol,
        "date,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="3"   # 3:不复权（指数通常不复权）
    )

    if rs.error_code != '0':
        bs.logout()
        st.error(f"数据查询失败: {rs.error_msg}")
        return pd.DataFrame()

    data_list = []
    while rs.error_code == '0' and rs.next():
        data_list.append(rs.get_row_data())

    bs.logout()

    df = pd.DataFrame(data_list, columns=rs.fields)
    # Baostock 返回全部是字符串，需要转换
    df["date"] = pd.to_datetime(df["date"])
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df['date']=pd.to_datetime(df['date'])    
    #df.set_index('date',inplace=True)
    return df

df = load_data(symbol, days)

if df.empty:
    st.warning("未获取到数据，请检查网络或稍后重试。")
    st.stop()

# ---------- 指标计算（与之前一致，无需改动） ----------
close = df["close"]

if show_sma:
    df["SMA_5"] = close.rolling(5).mean()
    df["SMA_20"] = close.rolling(20).mean()

if show_ema:
    df["EMA_12"] = close.ewm(span=12, adjust=False).mean()
    df["EMA_26"] = close.ewm(span=26, adjust=False).mean()

if show_boll:
    period = 20
    df["BOLL_MID"] = close.rolling(period).mean()
    df["BOLL_STD"] = close.rolling(period).std()
    df["BOLL_UPPER"] = df["BOLL_MID"] + 2 * df["BOLL_STD"]
    df["BOLL_LOWER"] = df["BOLL_MID"] - 2 * df["BOLL_STD"]

if show_rsi:
    delta = close.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(14).mean()
    avg_loss = loss.rolling(14).mean()
    rs_val = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs_val))

if show_macd:
    ema_fast = close.ewm(span=12, adjust=False).mean()
    ema_slow = close.ewm(span=26, adjust=False).mean()
    df["DIF"] = ema_fast - ema_slow
    df["DEA"] = df["DIF"].ewm(span=9, adjust=False).mean()
    df["MACD_BAR"] = (df["DIF"] - df["DEA"]) * 2

# ---------- 绘图
st.header(selected_name)
rows = 1
row_heights = [0.5]
subplot_titles = ["收盘价"]
if show_rsi:
    rows += 1; row_heights.append(0.15); subplot_titles.append("RSI")
if show_macd:
    rows += 1; row_heights.append(0.2); subplot_titles.append("MACD")
total = sum(row_heights)
row_heights = [h / total for h in row_heights]

fig = make_subplots(
    rows=rows, cols=1, shared_xaxes=True,
    vertical_spacing=0.03,
    row_heights=row_heights,
    subplot_titles=subplot_titles,
)

fig.add_trace(
    go.Scatter(x=df["date"], y=df["close"], mode="lines",
               name="收盘价", line=dict(color="lightblue", width=2)),
    row=1, col=1,
)

if show_sma:
    fig.add_trace(go.Scatter(x=df["date"], y=df["SMA_5"], name="SMA5", line=dict(width=1)), row=1, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["SMA_20"], name="SMA20", line=dict(width=1)), row=1, col=1)

if show_ema:
    fig.add_trace(go.Scatter(x=df["date"], y=df["EMA_12"], name="EMA12", line=dict(width=1, dash="dot")), row=1, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["EMA_26"], name="EMA26", line=dict(width=1, dash="dot")), row=1, col=1)

if show_boll:
    fig.add_trace(go.Scatter(x=df["date"], y=df["BOLL_UPPER"], name="BOLL上轨", line=dict(width=1, color="rgba(255,165,0,0.6)")), row=1, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["BOLL_MID"], name="BOLL中轨", line=dict(width=1, color="rgba(255,165,0,0.8)")), row=1, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["BOLL_LOWER"], name="BOLL下轨", line=dict(width=1, color="rgba(255,165,0,0.6)")), row=1, col=1)

current_row = 2

if show_rsi:
    fig.add_trace(go.Scatter(x=df["date"], y=df["RSI"], name="RSI", line=dict(color="purple")), row=current_row, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=current_row, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=current_row, col=1)
    current_row += 1

if show_macd:
    fig.add_trace(go.Bar(x=df["date"], y=df["MACD_BAR"], name="MACD柱",
                         marker_color=np.where(df["MACD_BAR"] >= 0, "red", "green")), row=current_row, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["DIF"], name="DIF", line=dict(color="white", width=1)), row=current_row, col=1)
    fig.add_trace(go.Scatter(x=df["date"], y=df["DEA"], name="DEA", line=dict(color="yellow", width=1)), row=current_row, col=1)

fig.update_layout(
    height=800,
    template="plotly_dark",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    margin=dict(l=40, r=20, t=80, b=20),
)

st.plotly_chart(fig, use_container_width=True)
st.dataframe(df, use_container_width=True)
