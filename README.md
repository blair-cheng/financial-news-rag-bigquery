# Mirror of History

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![BigQuery](https://img.shields.io/badge/BigQuery-4285F4?style=flat&logo=google-cloud&logoColor=white)](https://cloud.google.com/bigquery)

> **What if AI could look at today's market and tell you what happened in similar situations throughout history?**

Mirror of History is an AI-powered financial analysis system that uses historical market patterns to generate strategic insights. Instead of predicting the future, it shows you what happened in the past when conditions were similar - helping you make better-informed decisions.

**🎯 Perfect for**: Financial analysts, researchers, and anyone interested in data-driven market analysis.

## ⚡ In 60 Seconds

**What it does**: Analyzes current market conditions and finds similar historical periods to show you what happened next.

**How it works**: 
- Takes today's market data (prices, volatility, news sentiment)
- Uses AI to find the most similar weeks in history (2015-2023)
- Shows you 3 scenarios: what went well, what went poorly, and mixed outcomes
- Gives you historical context to make better decisions

**Why it's different**: No crystal ball predictions - just historical facts to inform your intuition.

### 📄 Sample Output
```
📊 Historical Mirror Report - March 16, 2020
Current Context: High VIX (82.69), Fed rate cuts, COVID uncertainty

🔍 Most Similar Historical Periods:
• 2008-10-06 (Financial Crisis): Similar volatility, rate cuts, crisis sentiment
• 1987-10-19 (Black Monday): Extreme volatility, market panic
• 1998-08-31 (LTCM Crisis): Emerging market stress, volatility spike

📈 Three Scenarios Based on History:
✅ GOOD: Recovery within 3-6 months (40% of similar periods)
⚖️  NEUTRAL: Sideways movement for 6+ months (35% of similar periods)  
❌ BAD: Further decline before recovery (25% of similar periods)
```

## 🚀 Quick Start

### 5-Minute Quick Verification
```bash
# 1. Clone the project
git clone https://github.com/your-org/mirror-of-history.git
cd mirror-of-history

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

Imagine you're a financial analyst in March 2020. The market is crashing, volatility is extreme, and you need to understand what might happen next. 

**Mirror of History** answers this question by:

1. **🔍 Finding Historical Twins**: Uses AI to find periods in history when market conditions were most similar to today
2. **📊 Generating Scenarios**: Shows you what actually happened in those similar periods - the good, bad, and neutral outcomes
3. **🧠 Training Intuition**: Helps you develop better decision-making instincts by seeing patterns across decades of market data

### Real Example
```
Today's Market (March 2020): High VIX, Fed cutting rates, COVID uncertainty
↓ AI finds similar periods ↓
Historical Analogs: 2008 Financial Crisis, 1987 Black Monday, 1998 LTCM Crisis
↓ Shows what happened next ↓
Scenarios: Recovery patterns, further declines, sideways movements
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
mirror-of-history/
├─ README.md
├─ config/
│  ├─ database.yaml.template
│  └─ model_params.yaml
├─ backtesting/
│  ├─ run_backtest.py
│  ├─ analyze_results.py
│  ├─ compare_strategies.py
│  └─ README.md
├─ data/                  # Preprocessed sample data and vectors, see data/README.md
                        # Large datasets (raw_news_whitelisted, fused_narratives_history) 
                        # Uploaded to public GCS: gs://dataset_for_mirror_of_history/
├─ reports/               # Sample advisory reports and visualizations
├─ sql/
│  ├─ 01_raw_ingest/
│  │  └─ 01_load_raw_prices.sql
│  ├─ 02_feature_engineering/
│  │  └─ 01_create_fused_narratives_history.sql
│  ├─ 03_embedding_generation/
│  │  ├─ 01_create_embedding_model.sql
│  │  └─ 02_generate_narrative_vectors.sql
│  ├─ 04_inference/
│  │  ├─ 01_master_inference_query Epigraph/
│  │  │  └─ Philosophy Edition).sql
│  │  └─ 01_master_inference_query_specialist.sql
│  └─ 05_output/
│     └─ 01_export_mirror_results.py
├─ requirements.txt
├─ results.json (sample output)
└─ v3_results.json and other sample result files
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
-- Use sql/04_inference/01_master_inference_query Epigraph/Philosophy Edition).sql
```

> 🔧 **Detailed Configuration**: See [docs/setup.md](docs/setup.md)

## Evaluation Framework
Under the new paradigm, we focus on "analogy quality" rather than return curves:
- **Narrative Coherence and Contextual Relevance**: Manual review (1-5 point scale)
- **Scenario Diversity Index**: Whether positive/neutral/negative scenario distribution is balanced
- **Anomaly Event Recognition Rate**: Ability to capture crisis or black swan samples

Detailed processes and statistical metrics can be found in `backtesting/README.md`.

## Data and Models
- Embedding model defaults to `text-embedding-004`, generation model uses `gemini-2.5-pro`, parameters in `config/model_params.yaml`
- Cost information is centralized in the "Costs and Budget" section of `docs/setup.md` to avoid duplication

## Output Examples
The `reports/` directory provides weekly reports (Markdown) and comparison charts (PNG) that can serve as templates to validate the generation format.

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
- 🐛 **Report Issues**: [GitHub Issues](https://github.com/your-org/mirror-of-history/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-org/mirror-of-history/discussions)

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details

## ⚠️ Disclaimer

This project is intended for research and educational purposes only and does not constitute any investment advice. Users assume full risk when using this system for investment decisions.

---

*Mirror of History —— Let AI be your historical advisor.*
