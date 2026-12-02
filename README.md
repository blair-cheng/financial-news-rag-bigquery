# Financial News RAG

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![BigQuery](https://img.shields.io/badge/BigQuery-4285F4?style=flat&logo=google-cloud&logoColor=white)](https://cloud.google.com/bigquery)

A RAG pipeline that helps investors read the current market through similar weeks in history. Built on BigQuery and Vertex AI with Gemini, it retrieves the 2015-2022 weeks whose news and macro conditions best match a target week and generates a strategy report from what happened next.

Built as *Mirror of History* for Kaggle's **BigQuery AI - Building the Future of Data** hackathon, September 2025. [Read the Kaggle writeup](https://www.kaggle.com/competitions/bigquery-ai-hackathon/writeups/mirror-of-history-for-financial-events-in-stock-ma)

The same historical-retrieval idea was then applied to Kaggle's Hull Tactical Market Prediction competition and ranked **top 6.5%, 240 of 3,677**: [hull-tactical-market-prediction](https://github.com/blair-cheng/hull-tactical-market-prediction)

## Highlights
- **BigQuery-native LLM pipeline**: ingestion, feature engineering, embedding with `text-embedding-004`, `VECTOR_SEARCH` retrieval, and report generation with `gemini-2.5-pro`, all written in SQL.
- **Evaluation rubric** with four dimensions: factual grounding, logical consistency, creative value, and strategic utility.
- **Key finding**: the model drew useful analogies from outside its knowledge base in 72% of cases, which led to *Creative Alignment*, an evaluation framework that goes beyond faithfulness metrics.

## ⚡ In 60 Seconds

**What it does**: Analyzes current market conditions and finds similar historical periods to show you what happened next.

**How it works**: 
- Takes today's market data (prices, volatility, news sentiment)
- Uses AI to find the most similar weeks in history (2015-2023)
- Shows you 3 scenarios: what went well, what went poorly, and mixed outcomes
- Gives you historical context to make better decisions

**Why it's different**: No crystal ball predictions - just historical facts to inform your intuition.

### 📄 Report Format
For each target week in 2023, the inference query generates a five-part report:
```
Part 1  Target Week Summary: current week vs. its closest historical weeks
Part 2  Quantitative Dashboard: VIX, FFR, CPI, S&P 500 distance from 52-week high
Part 3  Historical Mirrors: matched 2015-2022 weeks sorted by 30-day return,
        then good / neutral / bad scenario projection
Part 4  Socratic Strategy Questions
Part 5  Extreme Risk Watchlist: risks and triggers only, no trading advice
```

## 🚀 Quick Start

### 5-Minute Quick Verification
```bash
# 1. Clone the project
git clone https://github.com/blair-cheng/financial-news-rag-bigquery.git
cd financial-news-rag-bigquery

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify environment
python verify_setup.py

# 4. Run example
python run_mirror.py --show-dates
```

> 📖 **Detailed Installation Guide**: See [docs/setup.md](docs/setup.md)  
> 🎯 **Project Philosophy**: See [docs/philosophy.md](docs/philosophy.md)

## 📋 What is Mirror of History?

Imagine you're a financial analyst in early 2023. Regional banks are under stress, the Fed is still hiking, and you need to understand what might happen next.

**Mirror of History** answers this question by:

1. **🔍 Finding Historical Twins**: Uses AI to find weeks in the 2015-2022 history whose market conditions and news were most similar to the target week
2. **📊 Generating Scenarios**: Shows you what actually happened after those similar weeks - the good, bad, and neutral outcomes
3. **🧠 Training Intuition**: Helps you develop better decision-making instincts by seeing patterns across eight years of market and news data

### How a Query Flows
```
Target week (2023): S&P 500, VIX, FFR, CPI + that week's news headlines
↓ embed as a weekly "context fingerprint" ↓
VECTOR_SEARCH over 2015-2022 weekly fingerprints
↓ look up what happened in the 30 days after each match ↓
Gemini writes the five-part report: good / neutral / bad scenarios
```

**Key Insight**: Instead of predicting "what will happen," we show "what has happened in similar situations."

### Core Values
- **Historical Analogy Analysis**: Uses vector embedding technology to find historical periods most similar to current market conditions
- **Multi-scenario Prediction**: Generates "good", "neutral", and "bad" market scenarios based on historical data
- **Decision Intuition Training**: Helps train decision intuition rather than providing direct buy/sell signals
- **Fully Traceable**: All reports point to specific dates and original data sources

### Technical Features
- Maps market situations to "holistic context fingerprints" and finds highly similar weekly segments in historical databases
- All core pipelines (feature engineering, vector generation, inference) are implemented in SQL on BigQuery
- Supports batch backtesting and interactive inference

## 🏗️ System Architecture

### Technology Stack
- **Data Layer**: BigQuery + Google Cloud Storage
- **AI Layer**: BigQuery ML (text-embedding-004 + gemini-2.5-pro)
- **Application Layer**: SQL Query Engine + Python Processing Scripts

### Core Workflow
1. **Data Ingestion** → Load market, macroeconomic, and news data into `historical_mirror_mvp` dataset
2. **Feature Engineering** → Aggregate weekly metrics and concatenate narrative titles to form "holistic context fingerprints"
3. **Vector Generation** → Call `ML.GENERATE_EMBEDDING` to build 768-dimensional vector library
4. **Historical Retrieval** → Use `VECTOR_SEARCH` to retrieve most similar historical periods
5. **Intelligent Inference** → Call `ML.GENERATE_TEXT` to generate five-part advisory reports
6. **Backtesting & Evaluation** → Batch run inference with "analogy quality and scenario diversity" as core metrics

> 📊 **Architecture Details**: See [docs/setup.md](docs/setup.md)

## Repository Structure
```
financial-news-rag-bigquery/
├─ README.md
├─ LICENSE
├─ requirements.txt
├─ env.template
├─ run_mirror.py                 # Entry point: runs inference and exports reports
├─ verify_setup.py               # Environment check
├─ config/
│  ├─ database.yaml.template
│  └─ model_params.yaml
├─ data/                         # See data/README.md; large datasets live in
│                                # public GCS: gs://dataset_for_mirror_of_history/
├─ docs/
│  ├─ setup.md
│  └─ philosophy.md
├─ sql/
│  ├─ 01_raw_ingest/
│  │  └─ 01_load_raw_prices.sql
│  ├─ 02_feature_engineering/
│  │  └─ 01_create_fused_narratives_history.sql
│  ├─ 03_embedding_generation/
│  │  ├─ 01_create_embedding_model.sql
│  │  └─ 02_generate_narrative_vectors.sql
│  ├─ 04_inference/
│  │  ├─ 01_master_inference_query.sql      # V4, five-part report
│  │  └─ legacy/
│  │     └─ 01_master_inference_query_v3_specialist.sql
│  └─ 05_output/
│     ├─ 01_export_mirror_results.py
│     └─ 01_export_mirror_results_enhanced.py
└─ backtesting/
   ├─ run_backtest.py
   ├─ analyze_results.py
   ├─ calculate_win_rate.py
   ├─ compare_strategies.py
   ├─ compare_strategies_with_table.py
   ├─ config.yaml
   └─ README.md
```

## 📚 Usage Guide

### Environment Setup
```bash
# 1. Install Google Cloud SDK (if not installed)
curl https://sdk.cloud.google.com | bash
exec -l "$SHELL"

# 2. Configure Google Cloud authentication
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
gcloud auth application-default login

# 3. Create configuration files
cp config/database.yaml.template config/database.yaml
cp env.template .env
# Edit configuration files and enter actual project ID
```

### Data Preparation
The project contains two types of data:
- **Local Data** (`data/` folder): Market data, vector library, backtest results (~11MB)
- **Cloud Data** (GCS): Large datasets uploaded to public bucket

#### Option 1: Use Local Data (Recommended for Beginners)
```bash
# Create dataset and import local data
bq mk --dataset YOUR_PROJECT_ID:historical_mirror_mvp

# Import sample data
bq load --source_format=CSV --skip_leading_rows=1 \
  YOUR_PROJECT_ID:historical_mirror_mvp.raw_prices \
  data/raw_prices.csv \
  date:DATE,sp500_close:FLOAT,volume:FLOAT

bq load --source_format=NEWLINE_DELIMITED_JSON \
  YOUR_PROJECT_ID:historical_mirror_mvp.narrative_vectors_history \
  data/narrative_vectors_history.json
```

#### Option 2: Use Cloud Data (Complete Dataset)
```bash
# Large dataset locations
gs://dataset_for_mirror_of_history/raw_news_whitelisted/     # 8.95 GiB
gs://dataset_for_mirror_of_history/fused_narratives_history/ # 3.37 GiB
gs://dataset_for_mirror_of_history/raw_prices                # Market data
gs://dataset_for_mirror_of_history/domain_whitelist          # Domain whitelist
```

### Running Examples

#### Method 1: One-Click Run (Recommended)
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

#### Method 2: Manual SQL Queries
```sql
-- 1. Create external table pointing to GCS data
CREATE OR REPLACE EXTERNAL TABLE `YOUR_PROJECT_ID.historical_mirror_mvp.raw_news_whitelisted`
OPTIONS (
  format = 'CSV',
  uris = ['gs://dataset_for_mirror_of_history/raw_news_whitelisted/*']
);

-- 2. Run inference query
-- Use sql/04_inference/01_master_inference_query.sql
```

> 🔧 **Detailed Configuration**: See [docs/setup.md](docs/setup.md)

## Evaluation Framework
Generated reports are scored by manual review on a four-dimension rubric:
- **Factual Grounding**: claims trace back to retrieved dates and source data
- **Logical Consistency**: scenarios follow from the historical mirrors without contradiction
- **Creative Value**: the report surfaces useful analogies beyond the literal retrieved context
- **Strategic Utility**: the questions and risk triggers help a decision-maker think

In 72% of cases the model drew useful analogies from outside its knowledge base. Faithfulness metrics would count these as failures, so the project proposes *Creative Alignment* to score them separately.

Backtest-level checks such as scenario diversity are described in `backtesting/README.md`.

## Data and Models
- Embedding model defaults to `text-embedding-004`, generation model uses `gemini-2.5-pro`, parameters in `config/model_params.yaml`
- Cost information is centralized in the "Costs and Budget" section of `docs/setup.md` to avoid duplication

## Output Examples
`run_mirror.py` writes each weekly report and its input prompt as Markdown to `reports/output/` (created on first run).

## 🛠️ Troubleshooting

### Common Issues

#### 1. BigQuery Connection Issues
```bash
❌ Error: google.cloud.exceptions.Forbidden: 403 Forbidden
✅ Solution: 
gcloud auth application-default login
gcloud config set project YOUR_PROJECT_ID
```

#### 2. Permission Issues
```bash
❌ Error: Permission denied on dataset
✅ Solution: Ensure project has BigQuery and Vertex AI permissions
```

#### 3. Dependency Installation Issues
```bash
❌ Error: ModuleNotFoundError: No module named 'google.cloud'
✅ Solution: 
pip install -r requirements.txt
# Or use conda environment
conda create -n mirror-history python=3.9
conda activate mirror-history
pip install -r requirements.txt
```

#### 4. Configuration File Issues
```bash
❌ Error: PROJECT_ID not found
✅ Solution: 
cp env.template .env
# Edit .env file and set correct PROJECT_ID
```

#### 5. Data Access Issues
```bash
❌ Error: Table not found
✅ Solution: Check if external tables are created or local data is imported
```

### Environment Diagnosis
```bash
# Run automatic diagnosis script
python verify_setup.py
```

### Getting Help
- 🔍 **Environment Diagnosis**: Run `python verify_setup.py`
- 📖 **Detailed Documentation**: [docs/setup.md](docs/setup.md)
- 🐛 **Report Issues**: [GitHub Issues](https://github.com/blair-cheng/financial-news-rag-bigquery/issues)

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

## ⚠️ Disclaimer

This project is intended for research and educational purposes only and does not constitute any investment advice. Users assume full risk when using this system for investment decisions.

---

*Mirror of History —— Let AI be your historical advisor.*
