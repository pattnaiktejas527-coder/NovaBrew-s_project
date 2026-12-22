"""
NovaBrew Phase 2 Stage 1 — reproducible descriptive EDA.
Place the authorised DATA-001 workbook at data/NovaBrew_DATA-001.xlsx.
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data" / "NovaBrew_DATA-001.xlsx"
OUTPUT = ROOT / "outputs"
CHARTS = OUTPUT / "charts"
OUTPUT.mkdir(exist_ok=True)
CHARTS.mkdir(exist_ok=True)

def load_tables(path):
    if not path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {path}\nDownload DATA-001 from InternzBee "
            "and place it in the data folder. Do not use a made-up dataset."
        )
    book = pd.ExcelFile(path)
    return {name: pd.read_excel(path, sheet_name=name) for name in book.sheet_names}

def main():
    tables = load_tables(INPUT_FILE)
    required = {"Sales_Transactions", "Stores", "Products", "Customers"}
    missing = required - set(tables)
    if missing:
        raise ValueError(f"Missing expected worksheet(s): {sorted(missing)}")

    sales = tables["Sales_Transactions"].copy()
    sales["Transaction_Date"] = pd.to_datetime(sales["Transaction_Date"], errors="coerce")
    completed = sales.loc[sales["Order_Status"].astype(str).str.strip().str.lower().eq("completed")].copy()

    # Attach descriptive dimensions using IDs, preserving transaction grain.
    if "Store_ID" in completed and "Store_ID" in tables["Stores"]:
        completed = completed.merge(tables["Stores"], on="Store_ID", how="left", suffixes=("", "_store"))
    if "Product_ID" in completed and "Product_ID" in tables["Products"]:
        completed = completed.merge(tables["Products"], on="Product_ID", how="left", suffixes=("", "_product"))
    if "Customer_ID" in completed and "Customer_ID" in tables["Customers"]:
        completed = completed.merge(tables["Customers"], on="Customer_ID", how="left", suffixes=("", "_customer"))

    def summary(group, label):
        out = completed.groupby(group, dropna=False).agg(
            transactions=("Transaction_ID", "nunique"),
            net_sales=("Net_Sales_INR", "sum"),
            units=("Quantity", "sum"),
            gross_margin=("Gross_Margin_INR", "sum"),
        ).reset_index()
        out["sales_share_pct"] = out["net_sales"] / completed["Net_Sales_INR"].sum() * 100
        out.to_csv(OUTPUT / f"{label}_summary.csv", index=False)

    total = pd.DataFrame([{
        "all_records": len(sales),
        "completed_records": len(completed),
        "cancelled_records": int(sales["Order_Status"].astype(str).str.strip().str.lower().eq("cancelled").sum()),
        "net_sales": completed["Net_Sales_INR"].sum(),
        "transactions": completed["Transaction_ID"].nunique(),
        "units": completed["Quantity"].sum(),
        "average_transaction_value": completed["Net_Sales_INR"].sum() / completed["Transaction_ID"].nunique(),
        "gross_margin": completed["Gross_Margin_INR"].sum(),
    }])
    total.to_csv(OUTPUT / "overall_kpis.csv", index=False)

    for col, filename in [
        ("City", "city"), ("Store_Name", "store"), ("Category", "category"),
        ("Segment", "customer_segment"), ("Sales_Channel", "sales_channel")
    ]:
        if col in completed.columns:
            summary(col, filename)

    if "Transaction_Date" in completed:
        monthly = completed.assign(Month=completed["Transaction_Date"].dt.to_period("M").astype(str))
        monthly.groupby("Month", dropna=False)["Net_Sales_INR"].sum().reset_index().to_csv(
            OUTPUT / "monthly_sales.csv", index=False
        )
        m = monthly.groupby("Month")["Net_Sales_INR"].sum()
        ax = m.plot(kind="line", marker="o", title="Monthly net sales (descriptive overview)")
        ax.set_xlabel("Month")
        ax.set_ylabel("Net sales (INR)")
        plt.tight_layout()
        plt.savefig(CHARTS / "monthly_net_sales.png", dpi=160)
        plt.close()

    # Record a basic source profile without changing the original workbook.
    profile = []
    for sheet, frame in tables.items():
        profile.append({"table": sheet, "rows": len(frame), "columns": len(frame.columns),
                        "duplicate_rows": int(frame.duplicated().sum())})
    pd.DataFrame(profile).to_csv(OUTPUT / "source_profile.csv", index=False)
    print(f"EDA completed. Outputs saved under: {OUTPUT}")

if __name__ == "__main__":
    main()
