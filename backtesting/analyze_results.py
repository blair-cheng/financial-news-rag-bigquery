# 文件: backtesting/analyze_results.py (增加“保存中间结果”功能)

import pandas as pd
import os; print("RUNNING:", __file__)

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from google.cloud import bigquery
import json
import re
from tqdm import tqdm
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Heiti TC' # 黑体 for macOS

# --- 配置 ---
PROJECT_ID = "YOUR_PROJECT_ID"
DATASET_ID = "historical_mirror_mvp"
RESULTS_TABLE_ID = "backtest_results"
PRICES_TABLE_ID = "raw_prices"
INTERMEDIATE_TABLE_ID = "backtest_analysis_intermediate" # ★ 新增：中间结果表名

# --- 函数定义 (无变化) ---
def parse_llm_json_output(text):
    if not isinstance(text, str): return None
    try:
        match = re.search(r'```json\s*(\{.*?\})\s*```', text, re.DOTALL)
        if match: text = match.group(1)
        else:
            start, end = text.find('{'), text.rfind('}')
            if start!= -1 and end!= -1 and end > start: text = text[start:end+1]
        return json.loads(text)
    except Exception as e:
        print(f"警告: 解析JSON失败。错误: {e}. 原始文本: '{text[:100]}...'")
        return None

def get_signal_from_parsed_json(parsed_json, confidence_threshold=0.5):
    if not parsed_json or 'quantitativeSummary' not in parsed_json: return 0, {}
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

# --- 主分析逻辑 ---
def analyze_and_save_results():
    print("--- 开始执行高级回测分析与中间结果保存 ---")
    client = bigquery.Client(project=PROJECT_ID)

    try:
        results_query = f"SELECT * FROM `{PROJECT_ID}.{DATASET_ID}.{RESULTS_TABLE_ID}` ORDER BY target_date"
        results_df = client.query(results_query).to_dataframe()
        prices_query = f"SELECT date, sp500_close FROM `{PROJECT_ID}.{DATASET_ID}.{PRICES_TABLE_ID}` WHERE date BETWEEN '2023-01-01' AND '2024-01-31' ORDER BY date ASC"
        prices_df = client.query(prices_query).to_dataframe()
        print(f"已加载 {len(results_df)} 条回测结果和 {len(prices_df)} 条价格数据。")
    except Exception as e:
        print(f"从BigQuery加载数据时出错: {e}")
        return

    # --- 数据处理与信号生成 (无变化) ---
    results_df['target_date'] = pd.to_datetime(results_df['target_date']).astype('datetime64[ns]')
    prices_df['date'] = pd.to_datetime(prices_df['date']).astype('datetime64[ns]')
    results_df = results_df.sort_values('target_date').drop_duplicates('target_date', keep='last').reset_index(drop=True)
    prices_df = prices_df.sort_values('date').drop_duplicates('date', keep='last').reset_index(drop=True)

    if 'ml_generate_text_llm_result' in results_df.columns:
        llm_result_column = 'ml_generate_text_llm_result'
    elif 'ml_generate_text_result' in results_df.columns:
        llm_result_column = 'ml_generate_text_result'
    else:
        raise KeyError("回测结果表中未找到有效的LLM输出列。")

    tqdm.pandas(desc="解析LLM JSON输出")
    results_df['parsed_llm_result'] = results_df[llm_result_column].fillna('').progress_apply(parse_llm_json_output)
    
    signal_info = results_df['parsed_llm_result'].apply(lambda x: get_signal_from_parsed_json(x, confidence_threshold=0.5))
    results_df[['original_signal', 'decision_params']] = pd.DataFrame(signal_info.tolist(), index=results_df.index)
    
    merged_df = pd.merge_asof(results_df, prices_df, left_on='target_date', right_on='date', direction='forward')
    
    prices_indexed = prices_df.set_index('date').sort_index()
    merged_df['actual_return_30d'] = merged_df['date'].apply(lambda d: prices_indexed['sp500_close'].pct_change(periods=21).shift(-21).get(d))
    # —— 从 parsed_llm_result 抽结构化字段，固化为中间表需要的列 ——
    def _pick(d, *ks, default=None):
        try:
            for k in ks: d = d[k]
            return d
        except Exception:
            return default

    merged_df['exp_ret_pct']      = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'quantitativeSummary','expectedReturnWeightedAvg_pct', default=np.nan))
    merged_df['confidence_score'] = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'quantitativeSummary','confidenceScore', default=np.nan))
    merged_df['good_count']       = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'quantitativeSummary','goodOutcomeCount', default=0))
    merged_df['normal_count']     = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'quantitativeSummary','normalOutcomeCount', default=0))
    merged_df['bad_count']        = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'quantitativeSummary','badOutcomeCount', default=0))
    merged_df['confidence_level'] = merged_df['parsed_llm_result'].apply(lambda x: _pick(x,'investmentSuggestion','confidenceLevel', default=''))

    # merge_asof 对齐出来的交易日改名，便于后续策略对齐
    merged_df.rename(columns={'date':'trade_date'}, inplace=True)

    # BigQuery 不存 Python dict，转成 JSON 字符串（你已有）
    merged_df['decision_params_json'] = merged_df['decision_params'].apply(lambda x: json.dumps(x) if x else None)

    # 选列并保存
    columns_to_save = [
        'target_date','trade_date','sp500_close',
        'original_signal','exp_ret_pct','confidence_score',
        'good_count','normal_count','bad_count','confidence_level',
        'decision_params_json','actual_return_30d'
    ]
    final_df_to_save = merged_df.reindex(columns=columns_to_save)

    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{INTERMEDIATE_TABLE_ID}"
    job_config = bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
    print(f"\n正在将 {len(final_df_to_save)} 条中间结果保存到: {table_ref}...")
    client.load_table_from_dataframe(final_df_to_save, table_ref, job_config=job_config).result()
    print("--- 中间结果已成功保存到BigQuery。 ---")
    print("现在执行：python backtesting/compare_strategies.py")

    # ★ 新增：为储存准备数据
    # BigQuery无法直接储存Python字典，我们将其转换为JSON字符串
    merged_df['decision_params_json'] = merged_df['decision_params'].apply(lambda x: json.dumps(x) if x else None)
    
    # 选择要保存的列，并丢弃原始的、难以处理的列
    columns_to_save = [
        'target_date', 'original_signal', 'decision_params_json', 
        'actual_return_30d', 'sp500_close'
    ]
    # 确保所有需要的列都存在
    for col in ['sp500_close']:
        if col not in merged_df.columns:
            merged_df[col] = np.nan

    final_df_to_save = merged_df[columns_to_save].copy()

    # ★ 新增：将处理好的中间结果保存到BigQuery
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{INTERMEDIATE_TABLE_ID}"
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE", # 每次运行时都覆盖旧表
    )
    try:
        print(f"\n正在将 {len(final_df_to_save)} 条中间结果保存到: {table_ref}...")
        client.load_table_from_dataframe(final_df_to_save, table_ref, job_config=job_config).result()
        print("--- 中间结果已成功保存到BigQuery。 ---")
        print(f"Next: run 'compare_strategies.py' to compare strategies.")
    except Exception as e:
        print(f"保存中间结果到BigQuery时出错: {e}")

if __name__ == "__main__":
    analyze_and_save_results()