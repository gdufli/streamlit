# 自定义金融函数库

import numpy as np
import baostock as bs
import pandas as pd

def  baostockdown(code,start_date='2026-1-1',end_date='2026-06-30',adjustflag='3',isround=True):  # baostock下载股票日线数据
    ''' 
    功能：使用baostock接口下载股票的日K线数据。
    如下载指数的K线需自行加上正确的前缀,如 上证综指(sh.000001)，深证成指(sz.399001)，深证综指(sz.399106),创业板指(sz.399006)
    沪深300 (sh.000300)，中证500 (sh.000905)，中证1000 (sh.000852)
    
    参数: code:股票6位代码 或上面的指数代码
    adjustflag='1' 后复权；adjustflag='2' 前复权； adjustflag='3' 不复权(默认)
    isround: True 价格默认四舍五入2位小数
    '''
    
    bs.login()       # 登录
    if len(code)==6:
        if code[0] in ('0','3'):
            code='sz.'+code  # 0和3开头的股票为深圳市场的股票，加上'sz.'前缀
        elif code[0] in ('4','9'):
            code='bj.'+code  # 4和9开头的股票为北交所的股票，加上'bj.'前缀
        elif code[0] in ('6'):
            code='sh.'+code  # 6开头为上海市场股票，加上'sh.'前缀
        
    rs=bs.query_history_k_data_plus(code=code,
                         fields='date,code,open,high,low,close,preclose,volume,amount,adjustflag,turn,tradestatus,pctChg,isST',
                         start_date=start_date, end_date=end_date,
                         frequency='d', adjustflag=adjustflag)
    data_list=[]
    while (rs.error_code == '0') & rs.next():     # 当无错误且有下一行数据
        data_list.append(rs.get_row_data())     # 将每行数据添加到列表中
        
    df = pd.DataFrame(data_list, columns=rs.fields) # 将列表转为数据框
    bs.logout() # 登出系统
    if len(df)>0:
        df['date'] = pd.to_datetime(df['date'])
        df.set_index('date',inplace=True)         # 设置'date'为索引
        for col in df.columns: 
            if col not in ['code', 'tradestatus']: # 除了指定的2列，其余列均转为数值
                df[col] = pd.to_numeric(df[col], errors='coerce') #  'coerce'表示遇到无法转换的值时，不报错，将其变成 NaN（缺失值）
                
        if isround:
            df.loc[:,['open','high','low','close','preclose']]=df.loc[:,['open','high','low','close','preclose']].round(2)
    return df

def  bao_to_ak_fmt(data):
    '''将baostock格式的日k数据转为akshare格式, 以便适配教材的代码
    参数: data:baostock格式的数据框，列名为英文
    返回: akshare格式的数据框,列名为中文
    '''
    df = data.copy()
    df.reset_index(inplace=True)  # 'date'变为数据列
    df['涨跌额']=df['close'] - df['preclose']
    df['振幅']=np.round((df['high']-df['low'])/df['preclose']*100, 2)
    df = df[['date','open','close','high','low','volume','amount','振幅','pctChg','涨跌额','turn']]
    df.columns=['日期','开盘','收盘','最高','最低','成交量','成交额','振幅','涨跌幅','涨跌额','换手率']
    return df

def get_all_codes():
    """获取目前上市的全部A股代码"""
    bs.login()
    rs = bs.query_stock_basic()
    codes = []
    while (rs.error_code == '0') & rs.next():
        row = rs.get_row_data()
        # type=1 股票, status=1 上市
        if row[4] == '1' and row[5] == '1':
            codes.append([row[0],row[1],row[2]])
    bs.logout() 
    
    df = pd.DataFrame(codes)
    df.columns=['代码','名称','上市日期']
    return df

# 获取沪深300成分股
def get_hs300_stocks():
    bs.login()
    rs=bs.query_hs300_stocks()
    hs300_stocks = []
    while (rs.error_code == '0') & rs.next():
        hs300_stocks.append(rs.get_row_data())

    df = pd.DataFrame(hs300_stocks, columns=rs.fields)
    bs.logout()
    return df

