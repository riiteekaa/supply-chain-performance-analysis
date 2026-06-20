# 🚚 Supply Chain Performance Analysis

An end-to-end data analytics project analysing **180,519 supply chain orders** to uncover delivery performance issues, regional inefficiencies, and revenue trends — built with Python, SQL, and Power BI.

---

## 📊 Key Findings

| Metric | Value |
|--------|-------|
| Total Orders Analysed | 65,752 unique orders |
| On-Time Delivery Rate | **42.7%** — less than half of orders arrive on time |
| Late Shipment Risk | **54.8%** of orders flagged as high risk |
| Avg Delivery Delay | 0.57 days |
| Gross Margin | 10.8% |
| Total Revenue | $36.8M (2015–2018) |

### 🔴 Critical Insights
- **First Class shipping has 0% on-time rate** — the most expensive mode is paradoxically the worst performer
- **Standard Class outperforms all premium tiers** with 60.2% on-time delivery
- **Second Class + Central Asia** is the worst region-mode combination — only 9.4% on-time, 2.21 days avg delay
- Revenue was consistent at ~$1M/month from 2015–2017 before a sharp decline in late 2017

---

## 🗂️ Project Structure

```
supply-chain-performance-analysis/
│
├── supply_chain_eda.py          # Phase 1: Python EDA & visualisation
├── supply_chain_sql.py          # Phase 2: SQLite analysis with window functions
│
├── outputs/
│   ├── 01_monthly_order_volume.png       # Order volume trend 2015–2018
│   ├── 02_delay_distribution.png         # Delivery delay histogram
│   ├── 03_late_shipment_heatmap.png      # Late risk by region × shipment mode
│   ├── 04_margin_by_segment.png          # Gross margin by customer segment
│   ├── 05_ontime_by_shipmode.png         # On-time rate by shipment mode
│   ├── 06_correlation_matrix.png         # Correlation matrix of KPIs
│   ├── 07_top_categories_revenue.png     # Top 10 product categories by revenue
│   ├── supply_chain_cleaned.csv          # Cleaned dataset (exported from Phase 1)
│   └── sql_*.csv                         # 10 SQL query result exports for Power BI
│
└── dashboard/
    └── supply_chain_dashboard_screenshot.png   # Power BI dashboard (Phase 3)
```

---

## 🔧 Tools & Technologies

| Tool | Usage |
|------|-------|
| Python (pandas, matplotlib, seaborn) | Data cleaning, feature engineering, EDA visualisation |
| SQLite | KPI aggregation, window functions, root cause CTE analysis |
| Power BI | Interactive executive dashboard |
| Git | Version control |

---

## 📁 Dataset

**DataCo Smart Supply Chain Dataset** — Kaggle  
180,519 rows × 53 columns covering orders, shipments, customers, products, and financials (2015–2018)  
🔗 [View on Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis)

---

## 🚀 How to Run

**Phase 1 — Python EDA**
```bash
pip install pandas numpy matplotlib seaborn
python supply_chain_eda.py
```

**Phase 2 — SQL Analysis**
```bash
python supply_chain_sql.py
```
> Requires `outputs/supply_chain_cleaned.csv` from Phase 1

**Phase 3 — Power BI Dashboard**  
Open `dashboard/supply_chain_dashboard.pbix` in Power BI Desktop

---

## 💡 SQL Techniques Used

- `RANK()` and `DENSE_RANK()` window functions for shipment mode performance ranking
- `AVG() OVER (ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)` for 7-day rolling delay average
- `SUM() OVER (ORDER BY order_month)` for cumulative revenue running total
- CTEs for delay root cause analysis across region × shipment mode combinations

---

## 👩‍💻 Author

**Rithika** — Information Engineering Student, HAW Hamburg  
🔗 [GitHub Portfolio](https://github.com/riiteekaa)
