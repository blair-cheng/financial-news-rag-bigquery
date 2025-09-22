#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Recalculate Win Rate - Provide data support for V1 version documentation
Based on analyze_results.py logic, but only calculates win rate without saving data tables
"""

import pandas as pd
import numpy as np
import json
import re
from google.cloud import bigquery

# --- Configuration ---
PROJECT_ID = "YOUR_PROJECT_ID"  # Replace with your actual project ID
DATASET_ID = "historical_mirror_mvp"
RESULTS_TABLE_ID = "backtest_results"
PRICES_TABLE_ID = "raw_prices"

def parse_llm_json_output(text):
    """解析LLM JSON输出"""
    if not isinstance(text, str): 
        return None
    try:
        match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
        if match: 
            text = match.group(1)
        else:
            start, end = text.find('{'), text.rfind('}')
            if start != -1 and end != -1 and end > start: 
                text = text[start:end+1]
        return json.loads(text)
    except Exception as e:
        print(f"警告: 解析JSON失败。错误: {e}")
        return None

def get_signal_from_parsed_json(parsed_json, confidence_threshold=0.5):
    """从解析的JSON中提取信号"""
    if not parsed_json or 'quantitativeSummary' not in parsed_json: 
        return 0, {}
    
    summary = parsed_json.get('quantitativeSummary', {})
    decision_params = {
        'good': summary.get('goodOutcomeCount', 0),
        'normal': summary.get('normalOutcomeCount', 0),
        'bad': summary.get('badOutcomeCount', 0),
        'confidence': summary.get('confidenceScore', 0.0)
    }
    
    confidence = decision_params['confidence']
    good_count, bad_count = decision_params['good'], decision_params['bad']
    total_outcomes = good_count + decision_params['normal'] + bad_count
    
    if total_outcomes == 0 or not isinstance(confidence, (int, float)) or confidence < confidence_threshold:
        signal = 0
    elif good_count > bad_count:
        signal = 1
    elif bad_count > good_count:
        signal = -1
    else:
        signal = 0
    
    return signal, decision_params

def calculate_win_rate():
    """计算胜率"""
    print("🎯 开始计算V1版本胜率...")
    client = bigquery.Client(project=PROJECT_ID)

    try:
        # 加载数据
        print("📊 加载回测结果和价格数据...")
        results_query = f"SELECT * FROM `{PROJECT_ID}.{DATASET_ID}.{RESULTS_TABLE_ID}` ORDER BY target_date"
        results_df = client.query(results_query).to_dataframe()
        
        prices_query = f"SELECT date, sp500_close FROM `{PROJECT_ID}.{DATASET_ID}.{PRICES_TABLE_ID}` WHERE date BETWEEN '2023-01-01' AND '2024-01-31' ORDER BY date ASC"
        prices_df = client.query(prices_query).to_dataframe()
        
        print(f"✅ 已加载 {len(results_df)} 条回测结果和 {len(prices_df)} 条价格数据")
        
    except Exception as e:
        print(f"❌ 从BigQuery加载数据时出错: {e}")
        return

    # 数据处理
    results_df['target_date'] = pd.to_datetime(results_df['target_date'])
    prices_df['date'] = pd.to_datetime(prices_df['date'])
    results_df = results_df.sort_values('target_date').drop_duplicates('target_date', keep='last').reset_index(drop=True)
    prices_df = prices_df.sort_values('date').drop_duplicates('date', keep='last').reset_index(drop=True)

    # 确定LLM结果列
    if 'ml_generate_text_llm_result' in results_df.columns:
        llm_result_column = 'ml_generate_text_llm_result'
    elif 'ml_generate_text_result' in results_df.columns:
        llm_result_column = 'ml_generate_text_result'
    else:
        print("❌ 回测结果表中未找到有效的LLM输出列")
        return

    # 解析LLM输出并生成信号
    print("🔍 解析LLM输出并生成信号...")
    results_df['parsed_llm_result'] = results_df[llm_result_column].fillna('').apply(parse_llm_json_output)
    
    signal_info = results_df['parsed_llm_result'].apply(lambda x: get_signal_from_parsed_json(x, confidence_threshold=0.5))
    results_df[['original_signal', 'decision_params']] = pd.DataFrame(signal_info.tolist(), index=results_df.index)
    
    # 合并价格数据
    merged_df = pd.merge_asof(results_df, prices_df, left_on='target_date', right_on='date', direction='forward')
    
    # 计算实际30日回报
    prices_indexed = prices_df.set_index('date').sort_index()
    merged_df['actual_return_30d'] = merged_df['date'].apply(
        lambda d: prices_indexed['sp500_close'].pct_change(periods=21).shift(-21).get(d)
    )
    
    # 过滤有效数据
    valid_data = merged_df.dropna(subset=['original_signal', 'actual_return_30d'])
    print(f"📈 有效数据点: {len(valid_data)} 个")
    
    # 计算胜率
    print("\n🎯 胜率分析:")
    
    # 总体胜率
    correct_predictions = 0
    total_predictions = len(valid_data)
    
    for _, row in valid_data.iterrows():
        signal = row['original_signal']
        actual_return = row['actual_return_30d']
        
        # 判断预测是否正确
        if signal == 1 and actual_return > 0:  # 看多且实际上涨
            correct_predictions += 1
        elif signal == -1 and actual_return < 0:  # 看空且实际下跌
            correct_predictions += 1
        elif signal == 0:  # 观望信号，不计算胜率
            total_predictions -= 1
    
    overall_win_rate = (correct_predictions / total_predictions * 100) if total_predictions > 0 else 0
    
    # 各信号分布和表现
    signal_analysis = {}
    for signal in [-1, 0, 1]:
        signal_data = valid_data[valid_data['original_signal'] == signal]
        if len(signal_data) > 0:
            avg_return = signal_data['actual_return_30d'].mean()
            signal_analysis[signal] = {
                'count': len(signal_data),
                'avg_return_pct': avg_return * 100,
                'percentage': len(signal_data) / len(valid_data) * 100
            }
    
    # 输出结果
    print(f"\n📊 V1版本胜率统计:")
    print(f"   - 总预测数: {len(valid_data)}")
    print(f"   - 有效预测数: {total_predictions}")
    print(f"   - 正确预测数: {correct_predictions}")
    print(f"   - 总体胜率: {overall_win_rate:.1f}%")
    
    print(f"\n📈 各信号表现:")
    signal_names = {-1: '空头', 0: '观望', 1: '多头'}
    for signal, analysis in signal_analysis.items():
        name = signal_names[signal]
        print(f"   - {name}({signal}): {analysis['count']}次, 平均回报 {analysis['avg_return_pct']:.2f}%, 占比 {analysis['percentage']:.1f}%")
    
    # 保存结果到文件
    result_summary = {
        'total_predictions': len(valid_data),
        'valid_predictions': total_predictions,
        'correct_predictions': correct_predictions,
        'overall_win_rate_pct': overall_win_rate,
        'signal_analysis': signal_analysis,
        'analysis_date': pd.Timestamp.now().isoformat()
    }
    
    with open('backtesting/v1_win_rate_analysis.json', 'w', encoding='utf-8') as f:
        json.dump(result_summary, f, ensure_ascii=False, indent=2, default=str)
    
    print(f"\n✅ 胜率分析完成！结果已保存到: backtesting/v1_win_rate_analysis.json")
    
    return result_summary

def main():
    """主函数"""
    print("🎯 历史之镜 - V1版本胜率计算")
    print("=" * 50)
    print("为V1版本文档提供数据支撑")
    print("=" * 50)
    
    calculate_win_rate()

if __name__ == "__main__":
    main()




