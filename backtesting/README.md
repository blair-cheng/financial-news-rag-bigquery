# Backtesting Framework for Historical Analogy System

> For paradigm background see `../docs/philosophy.md`; setup与运行流程请参照 `../docs/setup.md`。


## 🎯 New Philosophy: From Financial Returns to Analogy Quality

### ❌ What We No Longer Test:
- **Financial Performance**: Sharpe ratio, cumulative returns, drawdowns
- **Trading Signals**: Buy/sell/hold signal accuracy
- **Prediction Accuracy**: Direction prediction success rate

### ✅ What We Now Test:

#### 1. Historical Analogy Quality
- **Narrative Coherence**: Do the historical mirrors make logical sense as analogies?
- **Contextual Relevance**: Are the key drivers (macro, news themes) truly relevant?
- **Similarity Validation**: How similar are the retrieved historical periods?

#### 2. Scenario Diversity Analysis
- **Balanced Output**: Does the system produce "good/neutral/bad" scenarios evenly?
- **Avoid Bias**: Prevents the system from falling into single-pattern thinking
- **Multi-perspective Value**: Ensures users get diverse viewpoints

#### 3. Anomaly Detection Capability
- **Black Swan Events**: Can the system identify high-volatility historical precedents?
- **Crisis Recognition**: Does it find crisis-like patterns when they exist?
- **Dramatic Possibilities**: Can it surface "huge dramatic possibilities"?

## 📊 New Evaluation Metrics

### Qualitative Assessment (Human-in-the-Loop)
```
Expert Review Score (1-5 scale):
├── Narrative Coherence: Does the analogy story make sense?
├── Contextual Relevance: Are the drivers truly relevant?
└── Strategic Value: Does it broaden decision-maker's perspective?
```

### Quantitative Analysis
```
Scenario Diversity Index:
├── Good Scenario Frequency: ~33% (historical positive outcomes)
├── Neutral Scenario Frequency: ~33% (historical mixed outcomes)
└── Bad Scenario Frequency: ~33% (historical negative outcomes)

Anomaly Detection Rate:
├── High Volatility Events: SVB crisis, COVID crash, etc.
├── Crisis Pattern Recognition: Market stress indicators
└── Dramatic Possibility Surfacing: Low-probability, high-impact events
```

## 🔄 Revised Backtesting Process

### Step 1: Historical Validation Period
- **Timeframe**: 2023-01-01 to 2023-12-29 (52 weeks)
- **Focus**: Analogy quality, not financial returns

### Step 2: Weekly Analysis
- **Input**: Each Monday's market context
- **Process**: Generate historical mirrors and scenarios
- **Output**: Multi-scenario analysis report

### Step 3: Expert Review
- **Method**: Structured expert review sessions
- **Criteria**: Narrative coherence, contextual relevance
- **Scoring**: 1-5 scale for each analogy

### Step 4: Statistical Analysis
- **Scenario Distribution**: Check for balanced output
- **Anomaly Detection**: Verify crisis pattern recognition
- **Quality Trends**: Track analogy quality over time

## 💡 Key Insights from Previous Testing

### The 62% Accuracy Paradox
- **Prediction Accuracy**: 62% direction prediction success
- **Financial Outcome**: Negative returns despite high accuracy
- **Key Learning**: "Being right about the future ≠ Beating the market"

### Why Financial Metrics Failed
- **Tactical vs Strategic**: Trading signals vs strategic insights
- **Time Scale Mismatch**: Short-term execution vs long-term perspective
- **Cost Sensitivity**: Transaction costs erode small advantages

## 🎯 Success Criteria for New Framework

### Primary Goals:
1. **High-Quality Analogies**: Expert review scores > 4.0
2. **Balanced Scenarios**: 30-40% distribution across good/neutral/bad
3. **Anomaly Detection**: Successfully identify 80%+ of known crisis events

### Secondary Goals:
1. **Narrative Richness**: Provide compelling historical stories
2. **Strategic Value**: Help users broaden their perspective
3. **Transparency**: Fully traceable historical references

## 📝 Implementation Notes

### Data Requirements:
- **Historical Mirrors**: Top-K similar historical periods
- **Scenario Classification**: Good/neutral/bad outcome categories
- **Expert Reviews**: Human evaluation of analogy quality

### Technical Considerations:
- **Cost Management**: Use existing data, avoid re-generating vectors
- **Sample Size**: Focus on quality over quantity
- **Validation Method**: Expert review + statistical analysis

---

*This framework aligns with the project's new philosophy: training intuition through historical analogy rather than generating trading signals.*




