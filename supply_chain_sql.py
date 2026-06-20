# =============================================================================
# SUPPLY CHAIN PERFORMANCE ANALYSIS — Phase 2: SQL / SQLite
# Run this after Phase 1 — needs supply_chain_cleaned.csv in outputs/
# =============================================================================

import sqlite3
import pandas as pd
import os

# ── Paths ─────────────────────────────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

CSV_PATH = os.path.join(OUTPUT_DIR, "supply_chain_cleaned.csv")
DB_PATH  = os.path.join(OUTPUT_DIR, "supply_chain.db")

# ── Load CSV ──────────────────────────────────────────────────────────────────
print("=" * 60)
print("PHASE 2: SQL ANALYSIS — Supply Chain Performance")
print("=" * 60)

df = pd.read_csv(CSV_PATH)
print(f"Loaded: {len(df):,} rows from supply_chain_cleaned.csv")

# ── Create SQLite DB ──────────────────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
df.to_sql("orders", conn, if_exists="replace", index=False)
print(f"Database created: supply_chain.db\n")

def run(title, sql):
    print("─" * 60)
    print(f"▶ {title}")
    print("─" * 60)
    result = pd.read_sql_query(sql, conn)
    print(result.to_string(index=False))
    print()
    return result

results = {}

# =============================================================================
# Q1 — Overall KPI snapshot
# =============================================================================
results["kpi_snapshot"] = run("Q1: Overall KPI Snapshot", """
SELECT
    COUNT(DISTINCT order_id)                          AS total_orders,
    ROUND(AVG(on_time) * 100, 1)                      AS on_time_pct,
    ROUND(AVG(delay_days), 2)                         AS avg_delay_days,
    ROUND(AVG(late_risk) * 100, 1)                    AS late_risk_pct,
    ROUND(AVG(gross_margin_pct), 1)                   AS avg_margin_pct,
    ROUND(SUM(sales), 0)                              AS total_sales_usd,
    ROUND(SUM(profit), 0)                             AS total_profit_usd
FROM orders;
""")

# =============================================================================
# Q2 — On-time delivery rate by shipment mode
# =============================================================================
results["ontime_by_mode"] = run("Q2: On-Time Delivery Rate by Shipment Mode", """
SELECT
    ship_mode,
    COUNT(*)                              AS total_orders,
    SUM(on_time)                          AS on_time_orders,
    ROUND(AVG(on_time) * 100, 1)          AS on_time_pct,
    ROUND(AVG(delay_days), 2)             AS avg_delay_days
FROM orders
GROUP BY ship_mode
ORDER BY on_time_pct DESC;
""")

# =============================================================================
# Q3 — Regional performance KPIs
# =============================================================================
results["regional_kpis"] = run("Q3: Regional Performance KPIs", """
SELECT
    region,
    COUNT(*)                              AS total_orders,
    ROUND(AVG(on_time) * 100, 1)          AS on_time_pct,
    ROUND(AVG(delay_days), 2)             AS avg_delay_days,
    ROUND(AVG(late_risk) * 100, 1)        AS late_risk_pct,
    ROUND(SUM(sales), 0)                  AS total_sales,
    ROUND(AVG(gross_margin_pct), 1)       AS avg_margin_pct
FROM orders
GROUP BY region
ORDER BY on_time_pct ASC;
""")

# =============================================================================
# Q4 — Shipment mode × region late risk (root cause matrix)
# =============================================================================
results["late_risk_matrix"] = run("Q4: Late Risk % — Shipment Mode × Region (Top combos)", """
SELECT
    ship_mode,
    region,
    COUNT(*)                              AS orders,
    ROUND(AVG(late_risk) * 100, 1)        AS late_risk_pct,
    ROUND(AVG(delay_days), 2)             AS avg_delay
FROM orders
GROUP BY ship_mode, region
HAVING COUNT(*) > 100
ORDER BY late_risk_pct DESC
LIMIT 15;
""")

# =============================================================================
# Q5 — 7-day rolling average delay (window function)
# =============================================================================
results["rolling_delay"] = run("Q5: 7-Day Rolling Average Delay (Window Function)", """
WITH daily_delay AS (
    SELECT
        order_date,
        ROUND(AVG(delay_days), 2) AS avg_delay_that_day,
        COUNT(*) AS orders_that_day
    FROM orders
    WHERE order_date IS NOT NULL
    GROUP BY order_date
)
SELECT
    order_date,
    orders_that_day,
    avg_delay_that_day,
    ROUND(
        AVG(avg_delay_that_day) OVER (
            ORDER BY order_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ), 2
    ) AS rolling_7d_avg_delay
FROM daily_delay
ORDER BY order_date
LIMIT 30;
""")

# =============================================================================
# Q6 — Shipment mode ranking by on-time rate (RANK window function)
# =============================================================================
results["mode_ranking"] = run("Q6: Shipment Mode Ranking by On-Time Rate (RANK())", """
WITH mode_stats AS (
    SELECT
        ship_mode,
        COUNT(*)                        AS total_orders,
        ROUND(AVG(on_time) * 100, 1)    AS on_time_pct,
        ROUND(AVG(delay_days), 2)       AS avg_delay,
        ROUND(AVG(gross_margin_pct), 1) AS avg_margin
    FROM orders
    GROUP BY ship_mode
)
SELECT
    RANK() OVER (ORDER BY on_time_pct DESC) AS rank,
    ship_mode,
    total_orders,
    on_time_pct,
    avg_delay,
    avg_margin
FROM mode_stats
ORDER BY rank;
""")

# =============================================================================
# Q7 — Cumulative revenue by month (running total window function)
# =============================================================================
results["cumulative_revenue"] = run("Q7: Cumulative Revenue by Month (Running Total)", """
WITH monthly AS (
    SELECT
        order_month,
        ROUND(SUM(sales), 0)    AS monthly_sales,
        ROUND(SUM(profit), 0)   AS monthly_profit,
        COUNT(DISTINCT order_id) AS orders
    FROM orders
    WHERE order_month IS NOT NULL
    GROUP BY order_month
)
SELECT
    order_month,
    orders,
    monthly_sales,
    monthly_profit,
    ROUND(
        SUM(monthly_sales) OVER (ORDER BY order_month), 0
    ) AS cumulative_sales,
    ROUND(
        AVG(monthly_sales) OVER (
            ORDER BY order_month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ), 0
    ) AS rolling_3m_avg_sales
FROM monthly
ORDER BY order_month;
""")

# =============================================================================
# Q8 — Profit margin ranking by customer segment (DENSE_RANK)
# =============================================================================
results["segment_ranking"] = run("Q8: Customer Segment Performance (DENSE_RANK)", """
WITH seg AS (
    SELECT
        segment,
        COUNT(DISTINCT order_id)        AS orders,
        ROUND(SUM(sales), 0)            AS total_sales,
        ROUND(SUM(profit), 0)           AS total_profit,
        ROUND(AVG(gross_margin_pct), 1) AS avg_margin_pct,
        ROUND(AVG(on_time) * 100, 1)    AS on_time_pct
    FROM orders
    GROUP BY segment
)
SELECT
    DENSE_RANK() OVER (ORDER BY avg_margin_pct DESC) AS margin_rank,
    segment,
    orders,
    total_sales,
    total_profit,
    avg_margin_pct,
    on_time_pct
FROM seg
ORDER BY margin_rank;
""")

# =============================================================================
# Q9 — Top 10 product categories by revenue + margin
# =============================================================================
results["top_categories"] = run("Q9: Top 10 Product Categories by Revenue", """
SELECT
    category,
    COUNT(*)                              AS orders,
    ROUND(SUM(sales), 0)                  AS total_sales,
    ROUND(SUM(profit), 0)                 AS total_profit,
    ROUND(AVG(gross_margin_pct), 1)       AS avg_margin_pct,
    ROUND(AVG(on_time) * 100, 1)          AS on_time_pct
FROM orders
WHERE category IS NOT NULL
GROUP BY category
ORDER BY total_sales DESC
LIMIT 10;
""")

# =============================================================================
# Q10 — Delay root cause CTE: worst region + mode combos
# =============================================================================
results["root_cause"] = run("Q10: Delay Root Cause CTE — Worst Performing Combinations", """
WITH base_stats AS (
    SELECT
        region,
        ship_mode,
        COUNT(*)                              AS orders,
        ROUND(AVG(delay_days), 2)             AS avg_delay,
        ROUND(AVG(on_time) * 100, 1)          AS on_time_pct,
        ROUND(AVG(late_risk) * 100, 1)        AS late_risk_pct,
        ROUND(AVG(gross_margin_pct), 1)       AS avg_margin_pct
    FROM orders
    GROUP BY region, ship_mode
),
ranked AS (
    SELECT *,
        RANK() OVER (ORDER BY avg_delay DESC)       AS delay_rank,
        RANK() OVER (ORDER BY late_risk_pct DESC)   AS risk_rank
    FROM base_stats
    WHERE orders > 50
)
SELECT
    delay_rank,
    region,
    ship_mode,
    orders,
    avg_delay,
    on_time_pct,
    late_risk_pct,
    avg_margin_pct
FROM ranked
WHERE delay_rank <= 10
ORDER BY delay_rank;
""")

# =============================================================================
# EXPORT ALL RESULTS TO CSV (for Power BI import)
# =============================================================================
print("=" * 60)
print("EXPORTING QUERY RESULTS FOR POWER BI")
print("=" * 60)

export_map = {
    "kpi_snapshot":       "sql_kpi_snapshot.csv",
    "ontime_by_mode":     "sql_ontime_by_mode.csv",
    "regional_kpis":      "sql_regional_kpis.csv",
    "late_risk_matrix":   "sql_late_risk_matrix.csv",
    "rolling_delay":      "sql_rolling_delay.csv",
    "mode_ranking":       "sql_mode_ranking.csv",
    "cumulative_revenue": "sql_cumulative_revenue.csv",
    "segment_ranking":    "sql_segment_ranking.csv",
    "top_categories":     "sql_top_categories.csv",
    "root_cause":         "sql_root_cause.csv",
}

for key, filename in export_map.items():
    path = os.path.join(OUTPUT_DIR, filename)
    results[key].to_csv(path, index=False)
    print(f"  Saved: {filename}")

conn.close()

print("\n" + "=" * 60)
print("PHASE 2 COMPLETE ✓")
print(f"Database : outputs/supply_chain.db")
print(f"CSVs     : 10 query result files in outputs/")
print("Next     : Load CSVs into Power BI for Phase 3 dashboard")
print("=" * 60)
