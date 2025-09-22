# 历史之镜 (Mirror of History) - 数据文件说明

> 成本与运行注意事项请参考 `docs/setup.md` 的费用章节。

## 数据文件清单

### 1. 市场数据
- **`raw_prices.csv`** (41KB)
  - S&P 500 日线价格与成交量
  - 时间范围：2015-09-17 至 2023-12-29
  - 字段：date, sp500_close, volume

### 2. 宏观数据
- **`raw_vix_fred.csv`** (35KB) — VIX 波动率指数，字段：date, value
- **`raw_ffr_fred.csv`** (47KB) — 联邦基金利率，字段：date, value
- **`raw_cpi_fred.csv`** (1.9KB) — CPI 月度通胀数据，字段：date, value

### 3. AI 向量语料
- **`narrative_vectors_history.json`** (8.8MB)
  - 373 条、768 维周度叙事向量（JSON Lines）
  - 字段：week_start_date, narrative_text, embedding
  - 可直接导入 BigQuery 表 `historical_mirror_mvp.narrative_vectors_history`

### 4. 回测结果
- **`backtest_results.csv`** (496KB)
  - 2023 年 52 周的推理输出
  - 字段：target_date, current_context, historical_mirror_dates, ml_generate_text_llm_result

## 导入 BigQuery 示例
```bash
# 创建数据集
bq mk --dataset <YOUR_PROJECT_ID>:historical_mirror_mvp

# 导入价格数据
bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.raw_prices \
  data/raw_prices.csv \
  date:DATE,sp500_close:FLOAT,volume:FLOAT

# 导入宏观数据
for name in raw_vix_fred raw_ffr_fred raw_cpi_fred; do
  bq load --source_format=CSV --skip_leading_rows=1 \
    <YOUR_PROJECT_ID>:historical_mirror_mvp.${name} \
    data/${name}.csv \
    date:DATE,value:FLOAT
done

# 导入周度向量
bq load --source_format=NEWLINE_DELIMITED_JSON \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.narrative_vectors_history \
  data/narrative_vectors_history.json

# 可选：导入仓库提供的回测结果
bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.backtest_results \
  data/backtest_results.csv
```

## 数据校验
```sql
SELECT COUNT(*) FROM `<YOUR_PROJECT_ID>.historical_mirror_mvp.raw_prices`;          -- 2086
SELECT COUNT(*) FROM `<YOUR_PROJECT_ID>.historical_mirror_mvp.narrative_vectors_history`; -- 373
```

## 其他说明
- 所有数据源均来自公开渠道，可用于研究/教学。
- 如需重新生成向量或推理，请结合 `docs/setup.md` 中的流水线步骤。
