# File: backtesting/run_backtest.py (最终升级版)

import os
import pandas as pd
from google.cloud import bigquery
from google.cloud.bigquery import QueryJobConfig, ScalarQueryParameter
from tqdm import tqdm

# --- 配置 ---
PROJECT_ID = "YOUR_PROJECT_ID"
DATASET_ID = "historical_mirror_mvp"
RESULTS_TABLE_ID = "backtest_results"
SQL_TEMPLATE_PATH = os.path.join("sql", "04_inference", "01_master_inference_query.sql")

# --- 主分析逻辑 ---
def run_historical_simulation():
    """
    通过为2023年的每一周运行主推理查询，来编排整个回测过程。
    """
    print("--- 开始执行历史模拟 (回测) ---")

    # 1. 初始化BigQuery客户端
    try:
        client = bigquery.Client(project=PROJECT_ID)
        print(f"成功连接到BigQuery项目: {PROJECT_ID}")
    except Exception as e:
        print(f"连接BigQuery时出错: {e}")
        return

    # 2. 定义验证周期 (我们的“考试日期”)
    validation_dates = pd.date_range(start="2023-01-01", end="2023-12-31", freq="W-MON")
    print(f"验证周期已设定: 从 {validation_dates.min().date()} 到 {validation_dates.max().date()}。总共需要测试 {len(validation_dates)} 周。")

    # 3. 加载主SQL查询模板
    try:
        with open(SQL_TEMPLATE_PATH, "r") as f:
            master_query_template = f.read()
        print("成功加载主推理SQL模板。")
    except FileNotFoundError:
        print(f"错误: 在 {SQL_TEMPLATE_PATH} 未找到SQL模板。")
        return

    # 4. 循环遍历每个验证日期，执行查询并收集结果
    all_results = []
    for target_date in tqdm(validation_dates, desc="正在处理周度数据"):
        
        # ★ 核心升级: 使用参数化查询，而不是字符串替换
        # 这可以防止SQL注入，并且能正确处理数据类型。
        job_config = QueryJobConfig(
            query_parameters=[
                ScalarQueryParameter("target_date_param", "DATE", target_date.date())
            ]
        )


        try:
            # 将模板和配置一起传递给 aPI
            query_job = client.query(master_query_template, job_config=job_config)
            results_df = query_job.to_dataframe()
            
            all_results.append(results_df)

        except Exception as e:
            print(f"\n为日期 {target_date.date()} 运行查询时出错: {e}")
            # 即使某一周失败，也继续处理下一周
            continue
    
    if not all_results:
        print("未能生成任何结果。程序退出。")
        return

    # 5. 将所有周的结果合并成一个DataFrame
    final_results_df = pd.concat(all_results, ignore_index=True)
    print(f"\n--- 模拟完成。共生成 {len(final_results_df)} 条结果。 ---")

    # 6. 将最终结果加载到BigQuery表中以供分析
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{RESULTS_TABLE_ID}"
    job_config = bigquery.LoadJobConfig(
        write_disposition="WRITE_TRUNCATE",  # 如果表已存在，则覆盖它
        autodetect=True,
    )

    try:
        print(f"正在将结果加载到BigQuery表: {table_ref}...")
        # Pandas DataFrame的日期列需要转换为object类型以避免时区问题
        for col in final_results_df.select_dtypes(['dbdate']).columns:
            final_results_df[col] = final_results_df[col].astype(object)

        client.load_table_from_dataframe(final_results_df, table_ref, job_config=job_config).result()
        print("--- 结果已成功加载到BigQuery。 ---")
        print(f"Next: run 'analyze_results.py' to evaluate the results.")
    except Exception as e:
        print(f"加载结果到BigQuery时出错: {e}")


if __name__ == "__main__":
    run_historical_simulation()