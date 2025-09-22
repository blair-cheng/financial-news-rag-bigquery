# 文件: backtesting/compare_strategies.py (新文件)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from google.cloud import bigquery

# --- 配置 ---
PROJECT_ID = "YOUR_PROJECT_ID"
DATASET_ID = "historical_mirror_mvp"
INTERMEDIATE_TABLE_ID = "backtest_analysis_intermediate"
PRICES_TABLE_ID = "raw_prices"
INITIAL_CAPITAL = 240000.0
MONTHLY_ADJUSTMENT = 10000.0

# --- 主分析逻辑 ---
def compare_investment_strategies():
    print("--- 开始执行策略对比分析 ---")
    client = bigquery.Client(project=PROJECT_ID)

    # 1. 加载预处理好的决策数据和每日价格数据
    try:
        decision_query = f"SELECT * FROM `{PROJECT_ID}.{DATASET_ID}.{INTERMEDIATE_TABLE_ID}` ORDER BY target_date"
        decision_df = client.query(decision_query).to_dataframe()
        
        prices_query = f"SELECT date, sp500_close FROM `{PROJECT_ID}.{DATASET_ID}.{PRICES_TABLE_ID}` WHERE date BETWEEN '2023-01-01' AND '2023-12-31' ORDER BY date"
        prices_df = client.query(prices_query).to_dataframe()
        
        print(f"已加载 {len(decision_df)} 条决策数据和 {len(prices_df)} 条价格数据。")
    except Exception as e:
        print(f"从BigQuery加载数据时出错: {e}")
        return

    prices_df['date'] = pd.to_datetime(prices_df['date'])
    decision_df['target_date'] = pd.to_datetime(decision_df['target_date'])
    prices_df   = prices_df.sort_values('date').reset_index(drop=True)
    decision_df = decision_df.sort_values('target_date').reset_index(drop=True)
        
    # --- 策略1: 买入并持有 ---
    buy_hold_df = prices_df.copy()
    initial_price = buy_hold_df['sp500_close'].iloc[0]
    buy_hold_df['portfolio_value'] = INITIAL_CAPITAL * (buy_hold_df['sp500_close'] / initial_price)
    # --- 策略2: AI辅助的月度动态调仓 ---
    strategy_df = prices_df.copy().set_index('date')
    strategy_df['equity_value'] = 0.0
    strategy_df['cash_value']   = 0.0

    current_equity = INITIAL_CAPITAL
    current_cash   = 0.0

    # 每四周一个决策点；按你的要求，最后两个月不操作 → 截到 10 月底
    decision_points = pd.date_range(start="2023-01-01", end="2023-10-31", freq="4W-MON")
    last_date = strategy_df.index.min()

    for decision_date in decision_points:
        # 选用“决策日前最近一条周信号”
        prev = decision_df[decision_df['target_date'] < decision_date]
        if prev.empty:
            last_date = decision_date
            continue
        signal = int(prev.iloc[-1]['original_signal'])

        # 先把上一段 [last_date, decision_date) 的净值推进
        period = strategy_df.loc[(strategy_df.index >= last_date) & (strategy_df.index < decision_date)]
        if not period.empty:
            growth_factor = period['sp500_close'] / period['sp500_close'].iloc[0]
            strategy_df.loc[period.index, 'equity_value'] = current_equity * growth_factor
            strategy_df.loc[period.index, 'cash_value']   = current_cash
            # 段末把“当前股票价值”更新到最后价格
            current_equity = current_equity * (period['sp500_close'].iloc[-1] / period['sp500_close'].iloc[0])

        # 决策日调仓
        if signal == -1:
            sell_amount   = min(MONTHLY_ADJUSTMENT, current_equity)
            current_equity -= sell_amount
            current_cash   += sell_amount
            action = f"卖出 ${sell_amount:,.0f}"
        else:
            action = "不操作"

        print(f"决策日 {decision_date.date()} | 信号 {signal:+d} | 股票 ${current_equity:,.0f} | 现金 ${current_cash:,.0f} | {action}")
        last_date = decision_date

    # 收尾：最后一段到 12-31
    tail = strategy_df.loc[str(last_date): '2023-12-31']
    if not tail.empty:
        growth_factor = tail['sp500_close'] / tail['sp500_close'].iloc[0]
        strategy_df.loc[tail.index, 'equity_value'] = current_equity * growth_factor
        strategy_df.loc[tail.index, 'cash_value']   = current_cash

    strategy_df['portfolio_value'] = strategy_df['equity_value'] + strategy_df['cash_value']

    # --- 结果对比 ---
    final_buy_hold_value = buy_hold_df['portfolio_value'].iloc[-1]
    final_strategy_value = strategy_df['portfolio_value'].iloc[-1]
    
    buy_hold_return = (final_buy_hold_value / INITIAL_CAPITAL - 1) * 100
    strategy_return = (final_strategy_value / INITIAL_CAPITAL - 1) * 100

    print("\n--- 最终策略对比 ---")
    print(f"初始资本: ${INITIAL_CAPITAL:,.2f}")
    print("\n策略1: 买入并持有")
    print(f"  - 年终资产: ${final_buy_hold_value:,.2f}")
    print(f"  - 收益率: {buy_hold_return:.2f}%")
    
    print("\n策略2: AI辅助月度调仓")
    print(f"  - 年终资产: ${final_strategy_value:,.2f}")
    print(f"  - 收益率: {strategy_return:.2f}%")
    
    # --- 生成图表 ---
    plt.style.use('seaborn-v0_8-darkgrid')
    plt.rcParams['font.family'] = 'Heiti TC'
    fig, ax = plt.subplots(figsize=(14, 7))
    
    ax.plot(buy_hold_df['date'], buy_hold_df['portfolio_value'], label=f'策略1: 买入并持有 (最终: ${final_buy_hold_value:,.0f})', color='grey', linestyle='--')
    ax.plot(strategy_df.index, strategy_df['portfolio_value'], label=f'策略2: AI辅助调仓 (最终: ${final_strategy_value:,.0f})', color='royalblue', linewidth=2)
    
    ax.set_title('两种投资策略表现对比 (2023年)', fontsize=16)
    ax.set_xlabel('日期', fontsize=12)
    ax.set_ylabel('投资组合价值 ($)', fontsize=12)
    ax.legend(fontsize=10)
    ax.grid(True)
    
    chart_filename = "strategy_comparison_chart.png"
    plt.savefig(chart_filename)
    print(f"\n--- 对比图表已保存为 '{chart_filename}' ---")

if __name__ == "__main__":
    compare_investment_strategies()