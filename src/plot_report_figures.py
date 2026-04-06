import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import statsmodels.api as sm
from matplotlib.dates import DateFormatter

# 设置绘图风格
plt.style.use('seaborn-v0_8')
sns.set_palette('deep')
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS'] # 中文兼容
plt.rcParams['axes.unicode_minus'] = False # 负号兼容

# 创建输出目录
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data', 'raw')
OUT_DIR = os.path.join(BASE_DIR, 'output', 'figures')
os.makedirs(OUT_DIR, exist_ok=True)

# 加载数据函数
def load_data():
    nvda = pd.read_csv(os.path.join(DATA_DIR, 'nvda_stock.csv'), index_col=0, parse_dates=True).dropna()
    mkt = pd.read_csv(os.path.join(DATA_DIR, 'nasdaq100.csv'), index_col=0, parse_dates=True).dropna()
    cost = pd.read_csv(os.path.join(DATA_DIR, 'ai_cost_template.csv'), parse_dates=['date'])
    rev = pd.read_csv(os.path.join(DATA_DIR, 'nvda_revenue_template.csv'), parse_dates=['quarter_end'])
    gdp = pd.read_csv(os.path.join(DATA_DIR, 'us_gdp.csv'), index_col=0, parse_dates=True)
    return nvda, mkt, cost, rev, gdp

nvda, mkt, cost, rev, gdp = load_data()

# ==========================================
# 1. 股价与事件窗口图
# ==========================================
def plot_stock_event():
    start_date = '2024-06-01'
    end_date = '2025-03-01'
    nvda_sub = nvda.loc[start_date:end_date]
    mkt_sub = mkt.loc[start_date:end_date]
    
    fig, ax1 = plt.subplots(figsize=(12, 6))
    ax1.plot(nvda_sub.index, nvda_sub['Close'], color='tab:blue', label='NVDA 收盘价', linewidth=2)
    ax1.set_xlabel('日期', fontsize=12)
    ax1.set_ylabel('NVDA 股价 (USD)', color='tab:blue', fontsize=12)
    ax1.tick_params(axis='y', labelcolor='tab:blue')
    
    ax2 = ax1.twinx()
    # 归一化纳指
    mkt_norm = mkt_sub['Close'] / mkt_sub['Close'].iloc[0] * nvda_sub['Close'].iloc[0]
    ax2.plot(mkt_sub.index, mkt_norm, color='tab:orange', label='NASDAQ 100 (起始点归一化)', alpha=0.7)
    ax2.set_ylabel('NASDAQ 100 相对走势', color='tab:orange', fontsize=12)
    ax2.tick_params(axis='y', labelcolor='tab:orange')
    
    # 标注事件
    dl_date = pd.to_datetime('2025-01-20')
    plt.axvline(dl_date, color='grey', linestyle='--', label='DeepSeek-R1 发布 (01-20)')
    ax1.axvspan(pd.to_datetime('2025-01-23'), pd.to_datetime('2025-01-28'), color='red', alpha=0.2, label='事件发酵窗口 (01.23-01.28)')
    
    # 标注跌幅
    drop_date = pd.to_datetime('2025-01-27')
    if drop_date in nvda_sub.index:
        drop_price = nvda_sub.loc[drop_date, 'Close']
        ax1.annotate('单日暴跌 -17%', xy=(drop_date, drop_price), xytext=(drop_date - pd.Timedelta(days=20), drop_price + 30),
                     arrowprops=dict(facecolor='red', shrink=0.05, width=2, headwidth=8),
                     fontsize=11, color='red', fontweight='bold')
    
    fig.legend(loc='upper left', bbox_to_anchor=(0.1, 0.9), bbox_transform=ax1.transAxes)
    plt.title('DeepSeek事件前后英伟达股价与大盘宏观走势对比', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '1_stock_event_window.png'), dpi=300)
    plt.close()

# ==========================================
# 2. 事件窗口附近的超额收益图
# ==========================================
def plot_excess_return():
    idx = nvda.index.intersection(mkt.index)
    df_ret = pd.DataFrame(index=idx)
    df_ret['NVDA_Ret'] = np.log(nvda.loc[idx, 'Close'] / nvda.loc[idx, 'Close'].shift(1))
    df_ret['Mkt_Ret'] = np.log(mkt.loc[idx, 'Close'] / mkt.loc[idx, 'Close'].shift(1))
    df_ret = df_ret.dropna()
    
    # 模型1计算出来的Beta系数大致是1.68
    beta = 1.6867 
    df_ret['Excess_Ret'] = df_ret['NVDA_Ret'] - beta * df_ret['Mkt_Ret']
    
    # 聚焦时间窗口
    start_dt = '2025-01-14'
    end_dt = '2025-02-05'
    sub_ret = df_ret.loc[start_dt:end_dt].copy()
    sub_ret['CAR'] = sub_ret['Excess_Ret'].cumsum()
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    colors = ['tab:red' if x < 0 else 'tab:green' for x in sub_ret['Excess_Ret']]
    ax1.bar(sub_ret.index, sub_ret['Excess_Ret'] * 100, color=colors, alpha=0.7, label='日超额收益率 (%)')
    ax1.set_ylabel('单日超额收益率 (%)', fontsize=12)
    ax1.axhline(0, color='black', linewidth=1)
    
    ax2 = ax1.twinx()
    ax2.plot(sub_ret.index, sub_ret['CAR'] * 100, color='tab:blue', marker='o', linewidth=2.5, label='累计超额收益 (CAR)')
    ax2.set_ylabel('累计超额收益 CAR (%)', color='tab:blue', fontsize=12)
    
    # 填充事件窗口
    ax1.axvspan(pd.to_datetime('2025-01-23'), pd.to_datetime('2025-01-28'), color='yellow', alpha=0.3, label='事件发酵期')
    
    # 图例合并
    lines_1, labels_1 = ax1.get_legend_handles_labels()
    lines_2, labels_2 = ax2.get_legend_handles_labels()
    ax1.legend(lines_1 + lines_2, labels_1 + labels_2, loc='upper right')
    
    ax1.xaxis.set_major_formatter(DateFormatter('%m-%d'))
    plt.title('事件窗口附近的异常波动：超额收益与 CAR 累计趋势', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '2_excess_return_window.png'), dpi=300)
    plt.close()

# ==========================================
# 3. AI推理成本指数趋势图
# ==========================================
def plot_ai_cost_trend():
    cost_data = cost.copy()
    cost_data = cost_data.sort_values('date')
    
    plt.figure(figsize=(10, 6))
    plt.plot(cost_data['date'], cost_data['cost_input_1m'], marker='o', markersize=8, linestyle='-', linewidth=2.5, color='tab:purple')
    plt.yscale('log')
    plt.ylabel('输入侧推理成本 (美元 / 1M Tokens, 本对数坐标)', fontsize=12)
    plt.xlabel('发布时间', fontsize=12)
    
    for i, row in cost_data.iterrows():
        # 添加模型名称标注，错开展示防止重叠
        plt.annotate(row['ai_model'], 
                     xy=(row['date'], row['cost_input_1m']), 
                     xytext=(10, 5) if i % 2 == 0 else (10, -15), textcoords='offset points', fontsize=10, fontweight='bold')
        
    plt.axvline(pd.to_datetime('2025-01-20'), color='red', linestyle='--', alpha=0.7)
    plt.text(pd.to_datetime('2025-01-20') - pd.Timedelta(days=5), 10, 'DeepSeek-R1 开源发布', color='red', ha='right', va='center', fontsize=11)

    plt.title('代表性AI大模型推理成本断崖式下降趋势 (2023-2025)', fontsize=14)
    plt.grid(True, which="both", ls="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '3_ai_cost_trend.png'), dpi=300)
    plt.close()

# ==========================================
# 4. & 5. 数据处理及长距制图
# ==========================================
def preprocess_model2_data():
    df_cost = cost.copy()
    df_cost.set_index('date', inplace=True)
    df_cost_q = df_cost['cost_input_1m'].resample('QE').mean()
    
    df_rev = rev.copy()
    df_rev.set_index('quarter_end', inplace=True)
    df_rev = df_rev.resample('QE').mean()
    
    df_gdp = gdp.copy().resample('QE').mean()
    
    df_m = pd.merge(df_rev, pd.DataFrame(df_cost_q).rename(columns={'cost_input_1m': 'AI_Cost'}), left_index=True, right_index=True, how='inner')
    df_m = pd.merge(df_m, df_gdp, left_index=True, right_index=True, how='left')
    df_m['AI_Cost'] = df_m['AI_Cost'].interpolate(method='linear').bfill()
    df_m.dropna(inplace=True)
    
    df_m['Trend'] = np.arange(1, len(df_m) + 1)
    df_m['ln_Rev'] = np.log(df_m['revenue_data_center_mil_usd'])
    df_m['ln_Cost'] = np.log(df_m['AI_Cost'])
    df_m['ln_GDP'] = np.log(df_m['GDP'])
    
    X2 = df_m[['ln_Cost', 'ln_GDP', 'Trend']]
    X2 = sm.add_constant(X2)
    y2 = df_m['ln_Rev']
    model2 = sm.OLS(y2, X2).fit()
    df_m['Predicted_ln_Rev'] = model2.predict(X2)
    df_m['Predicted_Rev'] = np.exp(df_m['Predicted_ln_Rev'])
    
    return df_m, model2

def plot_scatter_and_fit():
    df_m, model2 = preprocess_model2_data()
    
    # --- 图4: 营收与成本关系散点图 ---
    plt.figure(figsize=(10, 6))
    sc = plt.scatter(df_m['ln_Cost'], df_m['ln_Rev'], c=df_m['Trend'], cmap='plasma', s=150, alpha=0.8, edgecolors='white', linewidth=1)
    cbar = plt.colorbar(sc)
    cbar.set_label('时间演进 (季度顺序)', rotation=270, labelpad=15)
    
    # 绘制基础线性拟合线以呈现相关方向
    sns.regplot(x='ln_Cost', y='ln_Rev', data=df_m, scatter=False, color='gray', line_kws={'linestyle':'--', 'alpha':0.6}, label='简单线性拟合趋势')
    
    plt.xlabel('ln(AI单次推理成本)', fontsize=12)
    plt.ylabel('ln(英伟达数据中心营收)', fontsize=12)
    plt.title('长期视角：推理成本下降周期中的英伟达营收增长', fontsize=14)
    for idx, row in df_m.iterrows():
        plt.annotate(f"{idx.year}Q{idx.quarter}", (row['ln_Cost'], row['ln_Rev']), xytext=(7, 7), textcoords='offset points', fontsize=9)
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '4_revenue_vs_cost_scatter.png'), dpi=300)
    plt.close()
    
    # --- 图5: 模型2拟合效果对比 ---
    plt.figure(figsize=(10, 6))
    bar_width = 15
    plt.bar(df_m.index - pd.Timedelta(days=8), df_m['revenue_data_center_mil_usd'], width=bar_width, label='真实财报营收', color='tab:blue', alpha=0.7)
    plt.bar(df_m.index + pd.Timedelta(days=8), df_m['Predicted_Rev'], width=bar_width, label='OLS模型理论预测值', color='tab:orange', alpha=0.7)
    plt.plot(df_m.index, df_m['revenue_data_center_mil_usd'], marker='o', color='blue', alpha=0.5, linestyle=':')
    
    plt.title('需求弹性模型 (长距) 拟合优度对比', fontsize=14)
    plt.ylabel('季度营收 (百万美元)', fontsize=12)
    plt.xlabel('财报季时间', fontsize=12)
    plt.xticks(df_m.index, [f"{x.year}Q{x.quarter}" for x in df_m.index], rotation=45)
    plt.legend()
    plt.grid(axis='y', alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '5_actual_vs_predicted.png'), dpi=300)
    plt.close()

# ==========================================
# 6. 需求弹性与杰文斯悖论模拟图
# ==========================================
def plot_elasticity_simulation():
    actual_elasticity = -0.0289  # 模型实证系数
    jevons_elasticity = -1.5     # 满足杰文斯悖论的假设临界值
    
    cost_drop_pct = np.linspace(0, 0.95, 100) # 模拟成本下降 0%~95%
    price_ratio = 1 - cost_drop_pct
    price_ratio = np.clip(price_ratio, 1e-5, 1) # 避免log0
    
    demand_ratio_actual = price_ratio ** actual_elasticity
    demand_ratio_jevons = price_ratio ** jevons_elasticity
    
    revenue_change_actual = (price_ratio * demand_ratio_actual - 1) * 100
    revenue_change_jevons = (price_ratio * demand_ratio_jevons - 1) * 100
    
    plt.figure(figsize=(10, 6))
    
    plt.plot(cost_drop_pct * 100, revenue_change_actual, color='tab:blue', linewidth=3, 
             label=f'实际估计弹性 ({actual_elasticity})')
    plt.plot(cost_drop_pct * 100, revenue_change_jevons, color='tab:red', linestyle='--', linewidth=3, 
             label=f'杰文斯悖论生效弹性界限 (-1.5)')
    
    plt.axhline(0, color='black', linewidth=1.5)
    plt.xlim(0, 95)
    
    # 设置Y轴范围以美观
    plt.ylim(min(revenue_change_actual.min(), -100) - 10, max(revenue_change_jevons.max(), 150) + 10)
    
    plt.xlabel('算力单价下降幅度 (%)', fontsize=12)
    plt.ylabel('产业总营收 / 支出 变化预测 (%)', fontsize=12)
    plt.title('DeepSeek效应对算力产业总需求长远影响：弹性论域推化', fontsize=14)
    
    # 填充颜色区域标注
    plt.fill_between(cost_drop_pct * 100, 0, revenue_change_actual, color='tab:blue', alpha=0.1)
    plt.fill_between(cost_drop_pct * 100, 0, revenue_change_jevons, color='tab:red', alpha=0.1)
    
    plt.text(45, 50, '【杰文斯悖论：需求爆发区】\n降价带来超额增量，做大总盘子', color='darkred', fontsize=11, bbox=dict(facecolor='white', alpha=0.7))
    plt.text(45, -50, '【实证模拟区：通缩受损区】\n缺乏弹性导致业务盘子跟价缩水', color='darkblue', fontsize=11, bbox=dict(facecolor='white', alpha=0.7))
    
    plt.legend(loc='upper left')
    plt.grid(True, alpha=0.4, linestyle=':')
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, '6_jevons_paradox_simulation.png'), dpi=300)
    plt.close()

if __name__ == '__main__':
    print("正在生成所有结课报告可视化图表...")
    print("-" * 30)
    plot_stock_event()
    print("✅ 已生成: 1_stock_event_window.png (事件前后走势)")
    plot_excess_return()
    print("✅ 已生成: 2_excess_return_window.png (超额收益率变化)")
    plot_ai_cost_trend()
    print("✅ 已生成: 3_ai_cost_trend.png (AI大模型成本历史)")
    plot_scatter_and_fit()
    print("✅ 已生成: 4_revenue_vs_cost_scatter.png (营收与成本散点图)")
    print("✅ 已生成: 5_actual_vs_predicted.png (模型长距拟合对比)")
    plot_elasticity_simulation()
    print("✅ 已生成: 6_jevons_paradox_simulation.png (杰文斯悖论检验模拟)")
    print("-" * 30)
    print(f"全部出图完毕！请前往 {OUT_DIR} 提取。")
