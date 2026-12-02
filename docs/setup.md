# Mirror of History Setup Guide

This guide outlines the minimal steps required to run the project, replacing the old `SETUP.md`.

## 0. Costs and Resources
- **BigQuery Vector Generation** (`ML.GENERATE_EMBEDDING`): Approximately $0.0001 / 1K tokens. Using vectors provided in the repository's `data/` folder can avoid duplicate costs.
- **BigQuery Text Generation** (`ML.GENERATE_TEXT`): Approximately $0.0015 / 1K tokens, single inference costs around $0.01 – $0.05.
- **Query Costs**: Utilize the monthly 1 TB free quota, recommend using sample data during development.

## 1. Google Cloud Setup
```bash
# Install and initialize gcloud CLI
curl https://sdk.cloud.google.com | bash
exec -l "$SHELL"

# Login and select project
gcloud auth login
gcloud config set project <YOUR_PROJECT_ID>
gcloud auth application-default login
```
Ensure the account has BigQuery and Vertex AI remote model invocation permissions.

## 2. Local Python Environment (Optional)
```bash
conda create -n mirror-history python=3.9
conda activate mirror-history
pip install -r requirements.txt
```
Python scripts are used for batch backtesting and result export; pure SQL workflows can be completed directly in the BigQuery console.

> 💡 **Recommended**: Use `python verify_setup.py` to verify environment configuration

## 3. Configuration Files
1. Copy templates:
   ```bash
   cp config/database.yaml.template config/database.yaml
   cp env.template .env
   ```
2. Enter the actual `project_id` in `config/database.yaml` and `.env`.
3. If you need to replace placeholders in SQL/py files, manually find `YOUR_PROJECT_ID` and replace with the real project ID.

## 4. Load Sample Data (Recommended)
The repository's `data/` directory contains preprocessed data and embeddings that can be directly imported into BigQuery:
```bash
# Create dataset
bq mk --dataset <YOUR_PROJECT_ID>:historical_mirror_mvp

# Import price / macroeconomic data
bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.raw_prices \
  data/raw_prices.csv \
  date:DATE,sp500_close:FLOAT,volume:FLOAT

bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.raw_vix_fred \
  data/raw_vix_fred.csv \
  date:DATE,value:FLOAT

bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.raw_ffr_fred \
  data/raw_ffr_fred.csv \
  date:DATE,value:FLOAT

bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.raw_cpi_fred \
  data/raw_cpi_fred.csv \
  date:DATE,value:FLOAT

# Import weekly vectors (JSON Lines)
bq load --source_format=NEWLINE_DELIMITED_JSON \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.narrative_vectors_history \
  data/narrative_vectors_history.json

# Optionally load repository-provided backtest results
bq load --source_format=CSV --skip_leading_rows=1 \
  <YOUR_PROJECT_ID>:historical_mirror_mvp.backtest_results \
  data/backtest_results.csv
```
> If you plan to fully reproduce vector generation, you can re-run the SQL in step 5.

## 5. BigQuery SQL Pipeline
Run SQL files in the following order (ensure `YOUR_PROJECT_ID` in statements has been replaced):
1. `sql/01_raw_ingest/01_load_raw_prices.sql`
2. `sql/02_feature_engineering/01_create_fused_narratives_history.sql`
3. `sql/03_embedding_generation/01_create_embedding_model.sql`
4. `sql/03_embedding_generation/02_generate_narrative_vectors.sql`

Step 1 creates the dataset and raw tables, subsequent scripts generate features and vectors based on these tables.

## 6. Inference and Reporting

### Method 1: One-Click Run (Recommended)
```bash
# Run directly (using default date)
python run_mirror.py

# Specify date
python run_mirror.py --target-date 2023-02-20

# Multi-date processing
python run_mirror.py --date-range "2023-02-20,2023-02-27,2023-03-06"

# View available dates
python run_mirror.py --show-dates
```

### Method 2: Manual SQL Queries
- **Single Inference**:
  - Preferred: `sql/04_inference/01_master_inference_query.sql`; if shorter prompts are needed, use `sql/04_inference/legacy/01_master_inference_query_v3_specialist.sql`.
  - Set target week in `DECLARE target_date_param DATE` at the top, after execution the table will contain `input_prompt` and `counsellor_report`.
  - Use `sql/05_output/01_export_mirror_results.py` to convert results to Markdown / JSON.

- **Batch Backtesting**:
  ```bash
  python backtesting/run_backtest.py
  ```
  The script will read the master SQL template and run it once for each week of 2023, writing results to BigQuery table `backtest_results`.
  Subsequently run `python backtesting/analyze_results.py` to view analogy quality statistics.

## 7. Common Issues

### Environment Diagnosis
```bash
# Run automatic diagnosis script
python verify_setup.py
```

### Common Errors and Solutions

1. **BigQuery Connection Issues**
   ```bash
   ❌ Error: google.cloud.exceptions.Forbidden: 403 Forbidden
   ✅ Solution: 
   gcloud auth application-default login
   gcloud config set project YOUR_PROJECT_ID
   ```

2. **Permission Issues**
   ```bash
   ❌ Error: Permission denied on dataset
   ✅ Solution: Ensure project has BigQuery and Vertex AI permissions
   ```

3. **Dependency Installation Issues**
   ```bash
   ❌ Error: ModuleNotFoundError: No module named 'google.cloud'
   ✅ Solution: 
   pip install -r requirements.txt
   # Or use conda environment
   conda create -n mirror-history python=3.9
   conda activate mirror-history
   pip install -r requirements.txt
   ```

4. **Vertex AI Invocation Failure**: Confirm BigQuery has enabled `bq_llm_connection` and ensure project region matches the script.
5. **Cost Spike**: Prioritize using repository-provided vectors or limit SQL to a small number of dates for testing.

### Getting Help
- 🔍 **Environment Diagnosis**: Run `python verify_setup.py`
- 📖 **Detailed Documentation**: See troubleshooting section in main [README.md](../README.md)
- 🐛 **Report Issues**: [GitHub Issues](https://github.com/blair-cheng/financial-news-rag-bigquery/issues)

If there are updates to the organized documentation, this file and `README.md` take precedence.
