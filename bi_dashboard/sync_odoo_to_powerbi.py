"""CLI script: Sync live data from Odoo Online (XML-RPC) to CSV & Excel for Power BI Desktop.

Usage:
    python sync_odoo_to_powerbi.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from odoo_connector import (
    DATA_DIR,
    EXCEL_FILENAME,
    OdooClient,
    OdooConfig,
    OdooConnectionError,
    export_datasets,
    transform_raw_datasets,
)


def main() -> int:
    print("=" * 64)
    print("  RỪNG BEAUTY — ĐỒNG BỘ DỮ LIỆU ODOO ERP → BI & POWER BI")
    print("=" * 64)

    config = OdooConfig.from_env()
    print(f"• Odoo URL : {config.url}")
    print(f"• Database : {config.db}")
    print(f"• Tài khoản: {config.username}")
    print("-" * 64)

    try:
        client = OdooClient(config)
        print("Đang kết nối & xác thực Odoo XML-RPC...")
        uid = client.authenticate()
        print(f"✔ Xác thực thành công (uid={uid}). Đang tải 8 bảng dữ liệu...")
        raw = client.fetch_all_raw(limit=1000)
    except OdooConnectionError as exc:
        print(f"\n✖ LỖI KẾT NỐI: {exc}", file=sys.stderr)
        return 1

    dfs = transform_raw_datasets(raw)
    meta = export_datasets(
        dfs,
        data_dir=DATA_DIR,
        source_mode="odoo_xmlrpc_live",
        odoo_url=config.url,
    )

    print("\n✔ Đồng bộ hoàn tất lúc:", meta["synced_at"])
    print("\nSố dòng dữ liệu đã xuất:")
    for table, count in meta["row_counts"].items():
        print(f"  - {table:<18}: {count:>5} dòng  →  data/{table}.csv")

    excel_path = Path(DATA_DIR) / EXCEL_FILENAME
    print(f"\n📊 File Excel cho Power BI Desktop: {excel_path}")
    print("=" * 64)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
