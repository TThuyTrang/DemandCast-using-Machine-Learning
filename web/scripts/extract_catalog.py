"""Derive Top 50 Canonical product descriptions read-only from root Gold parquet."""
import json
from pathlib import Path
import sys

WEB_ROOT = Path(__file__).resolve().parent.parent
PROJECT_ROOT = WEB_ROOT.parent
sys.path.insert(0, str(WEB_ROOT))

import pandas as pd

GOLD_PATH = PROJECT_ROOT / "data" / "3_gold" / "gold_sku_daily.parquet"


def main():
    gold = pd.read_parquet(
        GOLD_PATH,
        columns=["stock_code", "date", "clean_description"],
        filters=[("is_top50_canonical", "==", True)],
    )
    gold["stock_code"] = gold["stock_code"].astype(str)
    latest = gold.sort_values("date").groupby("stock_code", as_index=False).last()
    output = {
        row["stock_code"]: str(row["clean_description"]).strip()
        for row in latest.sort_values("stock_code").to_dict("records")
    }
    target = WEB_ROOT / "retailiq/resources/product_names.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(
            {"source": "data/3_gold/gold_sku_daily.parquet; read-only clean_description per Top-50 SKU", "names": output},
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Wrote {len(output)} real SKU descriptions → {target}")


if __name__ == "__main__":
    main()
