# =============================================================================
# SUPPLY CHAIN PERFORMANCE ANALYSIS — Phase 1: Python EDA
# Dataset: DataCo Supply Chain (Kaggle)
# Author: Rithika | HAW Hamburg
# =============================================================================

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import warnings
import os
warnings.filterwarnings("ignore")

# ── Output folder (saves next to your script) ─────────────────────────────────
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def out(filename):
    return os.path.join(OUTPUT_DIR, filename)

# ── Style ────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "#f9f9f7",
    "axes.spines.top":  False,
    "axes.spines.right": False,
    "axes.grid":        True,
    "grid.color":       "#e0ddd8",
    "grid.linewidth":   0.6,
    "font.family":      "sans-serif",
    "font.size":        11,
    "axes.titlesize":   13,
    "axes.titleweight": "semibold",
    "axes.labelsize":   11,
})

PALETTE   = ["#1D9E75", "#534AB7", "#D85A30", "#BA7517", "#D4537E", "#378ADD"]
TEAL      = "#1D9E75"
PURPLE    = "#534AB7"
CORAL     = "#D85A30"

# =============================================================================
# 1. LOAD & INSPECT
# =============================================================================
print("=" * 60)
print("1. LOADING DATA")
print("=" * 60)

# ── Update this path to where you saved the CSV ──────────────────────────────
CSV_PATH = "DataCoSupplyChainDataset.csv"

df = pd.read_csv(CSV_PATH, encoding="latin-1")

print(f"Shape          : {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"Memory usage   : {df.memory_usage(deep=True).sum() / 1e6:.1f} MB")
print("\nColumn dtypes:")
print(df.dtypes.value_counts())
print("\nFirst 3 rows:")
print(df.head(3).to_string())


# =============================================================================
# 2. CLEAN & ENGINEER FEATURES
# =============================================================================
print("\n" + "=" * 60)
print("2. CLEANING & FEATURE ENGINEERING")
print("=" * 60)

# ── Rename columns: strip spaces, lowercase, underscores ─────────────────────
df.columns = (
    df.columns
    .str.strip()
    .str.lower()
    .str.replace(r"[\s/\-]+", "_", regex=True)
    .str.replace(r"[^a-z0-9_]", "", regex=True)
)

# ── Parse dates ──────────────────────────────────────────────────────────────
date_cols = [c for c in df.columns if "date" in c]
for col in date_cols:
    df[col] = pd.to_datetime(df[col], errors="coerce", dayfirst=False)

print(f"Date columns parsed: {date_cols}")

# ── Key column aliases (DataCo standard names — adjust if yours differ) ───────
# Map to safe internal names
COL_MAP = {
    "order_date_dateorders":         "order_date",
    "shipping_date_dateorders":      "ship_date",
    "days_for_shipping_real":        "actual_ship_days",
    "days_for_shipment_scheduled":   "scheduled_ship_days",
    "delivery_status":               "delivery_status",
    "late_delivery_risk":            "late_risk",
    "order_item_profit_ratio":       "profit_ratio",
    "sales":                         "sales",
    "order_profit_per_order":        "profit",
    "customer_segment":              "segment",
    "order_region":                  "region",
    "shipping_mode":                 "ship_mode",
    "order_status":                  "order_status",
    "category_name":                 "category",
    "product_name":                  "product",
    "order_id":                      "order_id",
}

# Only rename columns that exist
rename = {k: v for k, v in COL_MAP.items() if k in df.columns}
df = df.rename(columns=rename)
print(f"Renamed {len(rename)} columns.")

# ── Engineer delay_days ───────────────────────────────────────────────────────
if "actual_ship_days" in df.columns and "scheduled_ship_days" in df.columns:
    df["delay_days"] = df["actual_ship_days"] - df["scheduled_ship_days"]
elif "order_date" in df.columns and "ship_date" in df.columns:
    df["delay_days"] = (df["ship_date"] - df["order_date"]).dt.days - df.get("scheduled_ship_days", 0)

# ── On-time flag ──────────────────────────────────────────────────────────────
if "delay_days" in df.columns:
    df["on_time"] = (df["delay_days"] <= 0).astype(int)

# ── Order month / year ────────────────────────────────────────────────────────
if "order_date" in df.columns:
    df["order_month"] = df["order_date"].dt.to_period("M")
    df["order_year"]  = df["order_date"].dt.year

# ── Gross margin % per order ──────────────────────────────────────────────────
if "profit" in df.columns and "sales" in df.columns:
    df["gross_margin_pct"] = (df["profit"] / df["sales"].replace(0, np.nan)) * 100

# ── Missing values summary ────────────────────────────────────────────────────
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
print(f"\nMissing values:\n{missing.to_string() if not missing.empty else 'None — clean dataset!'}")

print(f"\nEngineered columns: delay_days, on_time, order_month, order_year, gross_margin_pct")
print(f"Final shape: {df.shape[0]:,} rows × {df.shape[1]} columns")


# =============================================================================
# 3. KPI SUMMARY
# =============================================================================
print("\n" + "=" * 60)
print("3. KPI SUMMARY")
print("=" * 60)

total_orders = df["order_id"].nunique() if "order_id" in df.columns else len(df)

on_time_rate = df["on_time"].mean() * 100 if "on_time" in df.columns else None
avg_delay    = df["delay_days"].mean()     if "delay_days" in df.columns else None
late_risk    = df["late_risk"].mean() * 100 if "late_risk" in df.columns else None
avg_margin   = df["gross_margin_pct"].mean() if "gross_margin_pct" in df.columns else None
total_sales  = df["sales"].sum()            if "sales" in df.columns else None

print(f"  Total orders        : {total_orders:,}")
if on_time_rate  is not None: print(f"  On-time delivery %  : {on_time_rate:.1f}%")
if avg_delay     is not None: print(f"  Avg delay (days)    : {avg_delay:.2f}")
if late_risk     is not None: print(f"  Late risk flag %    : {late_risk:.1f}%")
if avg_margin    is not None: print(f"  Avg gross margin %  : {avg_margin:.1f}%")
if total_sales   is not None: print(f"  Total sales         : ${total_sales:,.0f}")


# =============================================================================
# 4. VISUALISATIONS
# =============================================================================

# ── 4.1 Monthly Order Volume ─────────────────────────────────────────────────
if "order_month" in df.columns:
    monthly = df.groupby("order_month").size().reset_index(name="orders")
    monthly["order_month"] = monthly["order_month"].astype(str)

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(monthly["order_month"], monthly["orders"],
                    alpha=0.15, color=TEAL)
    ax.plot(monthly["order_month"], monthly["orders"],
            color=TEAL, linewidth=2, marker="o", markersize=3)
    ax.set_title("Monthly Order Volume")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Orders")
    step = max(1, len(monthly) // 12)
    ax.set_xticks(monthly["order_month"][::step])
    ax.set_xticklabels(monthly["order_month"][::step], rotation=45, ha="right")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    plt.tight_layout()
    plt.savefig(out("01_monthly_order_volume.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 01_monthly_order_volume.png")


# ── 4.2 Delivery Delay Distribution ──────────────────────────────────────────
if "delay_days" in df.columns:
    delay_clean = df["delay_days"].dropna()
    q01, q99 = delay_clean.quantile([0.01, 0.99])
    delay_trim = delay_clean[(delay_clean >= q01) & (delay_clean <= q99)]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.hist(delay_trim, bins=40, color=PURPLE, edgecolor="white",
            linewidth=0.4, alpha=0.85)
    ax.axvline(0, color=CORAL, linewidth=1.5, linestyle="--", label="On-time boundary")
    ax.axvline(delay_trim.mean(), color=TEAL, linewidth=1.5,
               linestyle="--", label=f"Mean = {delay_trim.mean():.1f} d")
    ax.set_title("Delivery Delay Distribution")
    ax.set_xlabel("Delay (days)  [negative = early]")
    ax.set_ylabel("Orders")
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(out("02_delay_distribution.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 02_delay_distribution.png")


# ── 4.3 Late Shipment Heatmap (Region × Shipment Mode) ───────────────────────
if "region" in df.columns and "ship_mode" in df.columns and "late_risk" in df.columns:
    pivot = df.pivot_table(
        values="late_risk", index="region",
        columns="ship_mode", aggfunc="mean"
    ) * 100

    fig, ax = plt.subplots(figsize=(10, max(5, len(pivot) * 0.5)))
    sns.heatmap(
        pivot, annot=True, fmt=".0f", cmap="YlOrRd",
        linewidths=0.4, linecolor="white",
        cbar_kws={"label": "Late risk %"},
        ax=ax
    )
    ax.set_title("Late Shipment Risk — Region × Shipment Mode (%)")
    ax.set_xlabel("Shipment Mode")
    ax.set_ylabel("Region")
    plt.tight_layout()
    plt.savefig(out("03_late_shipment_heatmap.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 03_late_shipment_heatmap.png")


# ── 4.4 Profit Margin by Customer Segment ────────────────────────────────────
if "segment" in df.columns and "gross_margin_pct" in df.columns:
    seg_stats = (
        df.groupby("segment")["gross_margin_pct"]
        .agg(["mean", "median", "std"])
        .reset_index()
        .sort_values("mean", ascending=True)
    )

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(seg_stats["segment"], seg_stats["mean"],
                   color=PALETTE[:len(seg_stats)], edgecolor="white")
    ax.errorbar(seg_stats["mean"], seg_stats["segment"],
                xerr=seg_stats["std"], fmt="none",
                color="#888", capsize=4, linewidth=1)
    for bar, val in zip(bars, seg_stats["mean"]):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=10)
    ax.set_title("Gross Margin % by Customer Segment")
    ax.set_xlabel("Mean Gross Margin (%)")
    ax.set_ylabel("")
    plt.tight_layout()
    plt.savefig(out("04_margin_by_segment.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 04_margin_by_segment.png")


# ── 4.5 On-time Delivery by Shipment Mode ────────────────────────────────────
if "ship_mode" in df.columns and "on_time" in df.columns:
    mode_perf = (
        df.groupby("ship_mode")["on_time"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "on_time_rate", "count": "orders"})
        .sort_values("on_time_rate", ascending=True)
    )
    mode_perf["on_time_rate"] *= 100

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.barh(mode_perf["ship_mode"], mode_perf["on_time_rate"],
                   color=TEAL, edgecolor="white")
    ax.axvline(mode_perf["on_time_rate"].mean(), color=CORAL,
               linewidth=1.5, linestyle="--",
               label=f"Avg {mode_perf['on_time_rate'].mean():.1f}%")
    for bar, val in zip(bars, mode_perf["on_time_rate"]):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val:.1f}%", va="center", fontsize=10)
    ax.set_title("On-Time Delivery Rate by Shipment Mode")
    ax.set_xlabel("On-Time Rate (%)")
    ax.set_xlim(0, 110)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig(out("05_ontime_by_shipmode.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 05_ontime_by_shipmode.png")


# ── 4.6 Correlation Matrix (numeric KPIs) ────────────────────────────────────
num_cols = [c for c in ["actual_ship_days", "scheduled_ship_days",
                          "delay_days", "sales", "profit",
                          "gross_margin_pct", "late_risk"]
            if c in df.columns]

if len(num_cols) >= 4:
    corr = df[num_cols].corr()

    fig, ax = plt.subplots(figsize=(8, 6))
    mask = np.triu(np.ones_like(corr, dtype=bool))
    sns.heatmap(corr, mask=mask, annot=True, fmt=".2f",
                cmap="coolwarm", center=0, linewidths=0.5,
                linecolor="white", square=True,
                cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title("Correlation Matrix — Key Numeric Variables")
    plt.tight_layout()
    plt.savefig(out("06_correlation_matrix.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 06_correlation_matrix.png")


# ── 4.7 Top 10 Product Categories by Revenue ─────────────────────────────────
if "category" in df.columns and "sales" in df.columns:
    cat_sales = (
        df.groupby("category")["sales"]
        .sum()
        .sort_values(ascending=True)
        .tail(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(cat_sales.index, cat_sales.values,
                   color=PURPLE, edgecolor="white")
    for bar, val in zip(bars, cat_sales.values):
        ax.text(bar.get_width() + cat_sales.max() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"${val/1e6:.1f}M", va="center", fontsize=9)
    ax.set_title("Top 10 Product Categories by Revenue")
    ax.set_xlabel("Total Sales ($)")
    ax.xaxis.set_major_formatter(
        mticker.FuncFormatter(lambda x, _: f"${x/1e6:.0f}M"))
    plt.tight_layout()
    plt.savefig(out("07_top_categories_revenue.png"), dpi=150)
    plt.show()
    plt.close()
    print("Saved: 07_top_categories_revenue.png")


# =============================================================================
# 5. EXPORT CLEANED DATA FOR PHASE 2 (SQL)
# =============================================================================
print("\n" + "=" * 60)
print("5. EXPORTING CLEANED CSV FOR PHASE 2 (SQL)")
print("=" * 60)

export_cols = [c for c in [
    "order_id", "order_date", "ship_date", "order_month", "order_year",
    "actual_ship_days", "scheduled_ship_days", "delay_days", "on_time",
    "delivery_status", "late_risk", "ship_mode",
    "segment", "region", "category", "product",
    "sales", "profit", "gross_margin_pct", "order_status"
] if c in df.columns]

df_clean = df[export_cols].copy()

# Convert Period to string for CSV export
if "order_month" in df_clean.columns:
    df_clean["order_month"] = df_clean["order_month"].astype(str)

df_clean.to_csv(out("supply_chain_cleaned.csv"), index=False)
print(f"Exported: supply_chain_cleaned.csv ({len(df_clean):,} rows, {len(export_cols)} columns)")

print("\n" + "=" * 60)
print("PHASE 1 COMPLETE ✓")
print("Next: load supply_chain_cleaned.csv into SQLite for Phase 2")
print("=" * 60)