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
# --- 定义买入和卖出的金额 ---
SELL_AMOUNT = 10000.0
BUY_AMOUNT = 20000.0


# --- 主分析逻辑 ---
def compare_investment_strategies():
    """
    主函数，用于执行、对比并可视化两种投资策略的表现。
    """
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

    # 数据预处理
    prices_df['date'] = pd.to_datetime(prices_df['date'])
    decision_df['target_date'] = pd.to_datetime(decision_df['target_date'])
    prices_df = prices_df.sort_values('date').reset_index(drop=True)
    decision_df = decision_df.sort_values('target_date').reset_index(drop=True)

    # --- 策略1: 买入并持有 (Buy and Hold) ---
    buy_hold_df = prices_df.copy()
    initial_price = buy_hold_df['sp500_close'].iloc[0]
    buy_hold_df['portfolio_value'] = INITIAL_CAPITAL * (buy_hold_df['sp500_close'] / initial_price)
    
    # --- 策略2: AI辅助的月度动态调仓 ---
    strategy_df = prices_df.copy().set_index('date')
    strategy_df['equity_value'] = 0.0
    strategy_df['cash_value'] = 0.0
    
    # 初始状态：24万全部为股票，现金为0
    current_equity = INITIAL_CAPITAL
    current_cash = 0.0

    # 每四周一个决策点；按要求，最后两个月不操作 → 截到 10 月底
    decision_points = pd.date_range(start="2023-01-01", end="2023-10-31", freq="4W-MON")
    last_date = strategy_df.index.min()
    
    print("\n--- 策略2详情: AI辅助月度调仓 ---")
    # 遍历决策点，执行策略
    for i, decision_date in enumerate(decision_points):
        prev_signals = decision_df[decision_df['target_date'] < decision_date]
        if prev_signals.empty:
            last_date = decision_date
            continue
        signal = int(prev_signals.iloc[-1]['original_signal'])

        future_return_pct = np.nan
        try:
            start_price_date = strategy_df.index.asof(decision_date)
            start_price = strategy_df.loc[start_price_date, 'sp500_close']
            
            if i + 1 < len(decision_points):
                end_date_for_return = decision_points[i+1]
            else:
                end_date_for_return = strategy_df.index.max()
            
            end_price_date = strategy_df.index.asof(end_date_for_return)
            end_price = strategy_df.loc[end_price_date, 'sp500_close']
            
            future_return_pct = (end_price / start_price - 1) * 100
        except (KeyError, IndexError):
            print(f"无法为日期 {decision_date.date()} 计算未来涨跌幅，跳过。")

        # 先把上一段 [last_date, decision_date) 的净值推进
        period = strategy_df.loc[(strategy_df.index >= last_date) & (strategy_df.index < decision_date)]
        if not period.empty:
            # ★★ 修正点 1: 恢复使用 period.iloc[0] 获取区间第一个有效价格 ★★
            base_price = period['sp500_close'].iloc[0]
            growth_factor = period['sp500_close'] / base_price

            strategy_df.loc[period.index, 'equity_value'] = current_equity * growth_factor
            strategy_df.loc[period.index, 'cash_value'] = current_cash
            
            current_equity *= (period['sp500_close'].iloc[-1] / base_price)

        # 在决策日根据新策略进行调仓
        action = "不操作"
        if signal == 1 and current_cash > 0:
            buy_amount = min(BUY_AMOUNT, current_cash)
            current_equity += buy_amount
            current_cash -= buy_amount
            action = f"买入 ${buy_amount:,.0f}"
        elif signal == -1:
            sell_amount = min(SELL_AMOUNT, current_equity)
            current_equity -= sell_amount
            current_cash += sell_amount
            action = f"卖出 ${sell_amount:,.0f}"
        elif signal == 0 and current_cash >= BUY_AMOUNT:
            buy_amount = BUY_AMOUNT
            current_equity += buy_amount
            current_cash -= buy_amount
            action = f"买入 ${buy_amount:,.0f} (信号0加仓)"

        print(f"决策日 {decision_date.date()} | 信号 {signal:+d} | 未来约一月S&P500涨跌 {future_return_pct:+.2f}% | 股票 ${current_equity:,.0f} | 现金 ${current_cash:,.0f} | {action}")
        last_date = decision_date

    # 收尾：处理从最后一个决策点到年底的资产变化
    tail_period = strategy_df.loc[last_date: '2023-12-31']
    if not tail_period.empty:
        # ★★ 修正点 2: 此处同样恢复使用 .iloc[0] ★★
        base_price = tail_period['sp500_close'].iloc[0]
        growth_factor = tail_period['sp500_close'] / base_price

        strategy_df.loc[tail_period.index, 'equity_value'] = current_equity * growth_factor
        strategy_df.loc[tail_period.index, 'cash_value'] = current_cash

    # 计算策略2每日的总投资组合价值
    strategy_df['portfolio_value'] = (strategy_df['equity_value'] + strategy_df['cash_value']).fillna(method='ffill')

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

    print("\n策略2: AI辅助月度调仓 (涨或中性则加仓，跌则减仓)")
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
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))

    chart_filename = "strategy_comparison_chart.png"
    plt.savefig(chart_filename)
    print(f"\n--- 对比图表已保存为 '{chart_filename}' ---")

if __name__ == "__main__":
    compare_investment_strategies()