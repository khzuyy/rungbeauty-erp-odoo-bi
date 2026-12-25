"""Shared Odoo XML-RPC connector, transformer, and exporter for Rừng Beauty BI Dashboard.

Supports:
- Live extraction from Odoo Online (XML-RPC `/xmlrpc/2/common` & `/xmlrpc/2/object`)
- Standardized pandas DataFrames for Streamlit Web BI & Power BI Desktop
- Export to UTF-8-SIG CSV files (`data/*.csv`), multi-sheet Excel (`data/rungbeauty_bi_data.xlsx`),
  and sync metadata (`data/sync_metadata.json`)
"""

from __future__ import annotations

import json
import os
import ssl
import xmlrpc.client
from dataclasses import dataclass
from datetime import datetime, date
from pathlib import Path
from typing import Any

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

try:
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parent / ".env")
except Exception:
    pass


BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EXCEL_FILENAME = "rungbeauty_bi_data.xlsx"
METADATA_FILENAME = "sync_metadata.json"

DEFAULT_ODOO_URL = "https://edu-rungbeauty.odoo.com"
DEFAULT_ODOO_DB = "edu-rungbeauty"
DEFAULT_ODOO_USERNAME = "your-email@example.com"

# Exact model specifications verified on Odoo 20.0+e (edu-rungbeauty)
MODEL_SPECS: dict[str, dict[str, Any]] = {
    "sale.order": {
        "fields": [
            "id",
            "name",
            "partner_id",
            "date_order",
            "state",
            "amount_untaxed",
            "amount_tax",
            "amount_total",
            "margin",
            "team_id",
            "invoice_status",
        ],
        "domain": [],
        "table": "sales_orders",
    },
    "sale.order.line": {
        "fields": [
            "id",
            "order_id",
            "product_id",
            "product_uom_qty",
            "qty_delivered",
            "price_unit",
            "price_subtotal",
            "purchase_price",
            "margin",
        ],
        "domain": [],
        "table": "sales_lines",
    },
    "purchase.order": {
        "fields": [
            "id",
            "name",
            "partner_id",
            "date_order",
            "state",
            "amount_untaxed",
            "amount_total",
            "invoice_status",
        ],
        "domain": [],
        "table": "purchase_orders",
    },
    "stock.lot": {
        "fields": [
            "id",
            "name",
            "product_id",
            "expiration_date",
            "product_qty",
            "location_id",
        ],
        "domain": [],
        "table": "inventory_lots",
    },
    "stock.quant": {
        "fields": [
            "id",
            "product_id",
            "location_id",
            "lot_id",
            "quantity",
            "reserved_quantity",
            "available_quantity",
            "value",
        ],
        "domain": [["location_id.usage", "=", "internal"]],
        "table": "inventory_quants",
    },
    "account.move": {
        "fields": [
            "id",
            "name",
            "move_type",
            "state",
            "payment_state",
            "partner_id",
            "invoice_date",
            "invoice_date_due",
            "amount_untaxed_signed",
            "amount_total_signed",
            "amount_residual_signed",
        ],
        "domain": [
            [
                "move_type",
                "in",
                ["out_invoice", "out_refund", "in_invoice", "in_refund"],
            ]
        ],
        "table": "account_moves",
    },
    "crm.lead": {
        "fields": [
            "id",
            "name",
            "partner_id",
            "stage_id",
            "expected_revenue",
            "probability",
            "type",
            "create_date",
        ],
        "domain": [],
        "table": "crm_leads",
    },
    "product.product": {
        "fields": [
            "id",
            "product_tmpl_id",
            "name",
            "default_code",
            "categ_id",
            "description_sale",
            "list_price",
            "standard_price",
            "qty_available",
            "virtual_available",
        ],
        "domain": [],
        "table": "products",
    },
}

# Auxiliary metadata models fetched for enriching `products` (not exported as extra Power BI sheets)
AUX_MODEL_SPECS: dict[str, dict[str, Any]] = {
    "product.template.attribute.line": {
        "fields": ["id", "product_tmpl_id", "attribute_id", "value_ids"],
        "domain": [],
    },
    "product.attribute.value": {
        "fields": ["id", "name", "attribute_id"],
        "domain": [],
    },
}

ROUTINE_STEP_BY_PREFIX: list[tuple[str, str]] = [
    ("NTT-", "1. Tẩy trang"),
    ("SRM-", "2. Rửa mặt"),
    ("TTC-", "3. Tẩy da chết & Mặt nạ"),
    ("MN-", "3. Tẩy da chết & Mặt nạ"),
    ("TN-", "4. Toner & Cân bằng"),
    ("SR-", "5. Serum & Tinh chất"),
    ("KDA-", "6. Kem dưỡng & Phục hồi"),
    ("KCN-", "7. Kem chống nắng"),
]

TABLE_NAMES = [spec["table"] for spec in MODEL_SPECS.values()]

SALE_STATE_VI = {
    "draft": "Báo giá",
    "sent": "Đã gửi",
    "sale": "Đơn xác nhận",
    "done": "Hoàn tất",
    "cancel": "Đã hủy",
}

PURCHASE_STATE_VI = {
    "draft": "RFQ nháp",
    "sent": "Đã gửi NCC",
    "to approve": "Chờ duyệt",
    "purchase": "Đơn mua (PO)",
    "done": "Hoàn tất",
    "cancel": "Đã hủy",
}

INVOICE_STATUS_VI = {
    "upselling": "Cơ hội bán thêm",
    "invoiced": "Đã xuất hóa đơn",
    "to invoice": "Chờ xuất hóa đơn",
    "no": "Chưa đủ điều kiện",
}

MOVE_TYPE_VI = {
    "out_invoice": "Hóa đơn bán",
    "out_refund": "Hoàn tiền bán",
    "in_invoice": "Hóa đơn mua NCC",
    "in_refund": "Hoàn tiền mua",
}

PAYMENT_STATE_VI = {
    "not_paid": "Chưa thanh toán",
    "in_payment": "Đang đối soát / Chờ khớp",
    "paid": "Đã thanh toán",
    "partial": "Thanh toán một phần",
    "reversed": "Đã đảo bút toán",
    "invoicing_legacy": "Dữ liệu cũ",
}


class OdooConnectionError(RuntimeError):
    """Raised when connecting to or querying Odoo XML-RPC fails."""


@dataclass
class OdooConfig:
    url: str = DEFAULT_ODOO_URL
    db: str = DEFAULT_ODOO_DB
    username: str = DEFAULT_ODOO_USERNAME
    api_key: str = ""
    timeout: int = 30
    verify_ssl: bool = True

    @classmethod
    def from_env(
        cls,
        url: str | None = None,
        db: str | None = None,
        username: str | None = None,
        api_key: str | None = None,
    ) -> "OdooConfig":
        env_url = os.getenv("ODOO_URL", DEFAULT_ODOO_URL).strip()
        env_db = os.getenv("ODOO_DB", DEFAULT_ODOO_DB).strip()
        env_user = os.getenv("ODOO_USERNAME", DEFAULT_ODOO_USERNAME).strip()
        env_key = os.getenv("ODOO_API_KEY", "").strip()
        return cls(
            url=(url if url is not None else env_url).rstrip("/"),
            db=(db if db is not None else env_db).strip(),
            username=(username if username is not None else env_user).strip(),
            api_key=(api_key if api_key is not None else env_key).strip(),
        )


class _TimeoutTransport(xmlrpc.client.SafeTransport):
    def __init__(self, timeout: int = 30, context: ssl.SSLContext | None = None):
        super().__init__(context=context)
        self._timeout = timeout

    def make_connection(self, host):
        conn = super().make_connection(host)
        conn.timeout = self._timeout
        return conn


class OdooClient:
    """Minimal read-only XML-RPC client for Odoo Online (SaaS / Enterprise)."""

    def __init__(self, config: OdooConfig):
        self.config = config
        self._uid: int | None = None
        ctx = ssl.create_default_context() if config.verify_ssl else ssl._create_unverified_context()
        self._transport = _TimeoutTransport(timeout=config.timeout, context=ctx)

    def _proxy(self, endpoint: str) -> xmlrpc.client.ServerProxy:
        url = f"{self.config.url}{endpoint}"
        if url.startswith("https://"):
            return xmlrpc.client.ServerProxy(url, transport=self._transport, allow_none=True)
        return xmlrpc.client.ServerProxy(url, allow_none=True)

    def authenticate(self) -> int:
        if not self.config.api_key:
            raise OdooConnectionError(
                "Thiếu ODOO_API_KEY. Hãy tạo API Key trong Odoo "
                "(Avatar -> My Profile -> Account Security -> New API Key) "
                "và điền vào file .env hoặc ô cấu hình trên thanh bên."
            )
        try:
            common = self._proxy("/xmlrpc/2/common")
            uid = common.authenticate(
                self.config.db,
                self.config.username,
                self.config.api_key,
                {},
            )
        except Exception as exc:
            raise OdooConnectionError(f"Không thể kết nối tới Odoo ({self.config.url}): {exc}") from exc

        if not uid or isinstance(uid, bool):
            raise OdooConnectionError(
                "Xác thực Odoo thất bại. Vui lòng kiểm tra lại Database, Email đăng nhập và API Key."
            )
        self._uid = int(uid)
        return self._uid

    def search_read(
        self,
        model: str,
        fields: list[str],
        domain: list[Any] | None = None,
        limit: int = 1000,
    ) -> list[dict[str, Any]]:
        if self._uid is None:
            self.authenticate()
        models = self._proxy("/xmlrpc/2/object")
        try:
            records = models.execute_kw(
                self.config.db,
                self._uid,
                self.config.api_key,
                model,
                "search_read",
                [domain or []],
                {"fields": fields, "limit": limit},
            )
        except Exception as exc:
            raise OdooConnectionError(f"Lỗi đọc model '{model}' từ Odoo: {exc}") from exc
        return list(records or [])

    def fetch_all_raw(self, limit: int = 1000) -> dict[str, list[dict[str, Any]]]:
        self.authenticate()
        raw: dict[str, list[dict[str, Any]]] = {}
        for model, spec in MODEL_SPECS.items():
            raw[model] = self.search_read(
                model=model,
                fields=spec["fields"],
                domain=spec["domain"],
                limit=limit,
            )
        for model, spec in AUX_MODEL_SPECS.items():
            raw[model] = self.search_read(
                model=model,
                fields=spec["fields"],
                domain=spec["domain"],
                limit=limit,
            )
        return raw


def _clean_scalar(value: Any) -> Any:
    """Convert Odoo `False` sentinel to None for non-boolean fields."""
    if isinstance(value, bool) and value is False:
        return None
    return value


def _split_m2o(records: list[dict[str, Any]], field: str) -> tuple[list[Any], list[Any]]:
    ids: list[Any] = []
    names: list[Any] = []
    for rec in records:
        val = rec.get(field)
        if isinstance(val, (list, tuple)) and len(val) >= 2:
            ids.append(val[0])
            names.append(str(val[1]))
        else:
            ids.append(None)
            names.append(None)
    return ids, names


def _build_base_df(records: list[dict[str, Any]], m2o_fields: list[str], plain_fields: list[str]) -> pd.DataFrame:
    if not records:
        cols = list(plain_fields)
        for f in m2o_fields:
            cols.extend([f"{f}_id", f"{f}_name"])
        return pd.DataFrame(columns=cols)

    data: dict[str, Any] = {}
    for f in plain_fields:
        data[f] = [_clean_scalar(rec.get(f)) for rec in records]
    for f in m2o_fields:
        ids, names = _split_m2o(records, f)
        data[f"{f}_id"] = ids
        data[f"{f}_name"] = names
    return pd.DataFrame(data)


def _classify_fefo(days: float | None) -> tuple[str, str]:
    if days is None or pd.isna(days):
        return "Chưa khai báo HSD", "Bổ sung hạn sử dụng trên Odoo (stock.lot)"
    if days < 0:
        return "Đã hết hạn", "Khóa xuất bán ngay & lập phiếu hủy (Scrap)"
    if days < 90:
        return "Cận date (< 90 ngày)", "Chuyển WH/Xa-Date & ưu tiên xả gấp / GWP"
    if days < 180:
        return "Cần xả date (< 180 ngày)", "Đẩy Flash Sale / combo khuyến mãi FEFO"
    return "An toàn (>= 180 ngày)", "Lưu kho bình thường (WH/Stock)"


def _infer_routine_step(sku: Any) -> str:
    code = str(sku or "").strip().upper()
    for prefix, step in ROUTINE_STEP_BY_PREFIX:
        if code.startswith(prefix):
            return step
    return "Khác"


def _build_skin_type_map(raw: dict[str, list[dict[str, Any]]]) -> dict[int, str]:
    """Map product_tmpl_id -> comma-separated 'Loại da phù hợp' names."""
    attr_values: dict[int, str] = {}
    for av in raw.get("product.attribute.value", []):
        av_id = av.get("id")
        av_name = _clean_scalar(av.get("name"))
        if av_id is not None and av_name:
            attr_values[int(av_id)] = str(av_name)

    tmpl_to_values: dict[int, list[str]] = {}
    for line in raw.get("product.template.attribute.line", []):
        attr_info = line.get("attribute_id")
        attr_name = str(attr_info[1]).lower() if isinstance(attr_info, (list, tuple)) and len(attr_info) >= 2 else ""
        if attr_name and "loại da" not in attr_name:
            continue
        tmpl_info = line.get("product_tmpl_id")
        if not (isinstance(tmpl_info, (list, tuple)) and len(tmpl_info) >= 1):
            continue
        tmpl_id = int(tmpl_info[0])
        vals = tmpl_to_values.setdefault(tmpl_id, [])
        for vid in (line.get("value_ids") or []):
            label = attr_values.get(int(vid))
            if label and label not in vals:
                vals.append(label)

    return {tid: ", ".join(labels) for tid, labels in tmpl_to_values.items()}


def transform_raw_datasets(raw: dict[str, list[dict[str, Any]]]) -> dict[str, pd.DataFrame]:
    """Normalize raw Odoo XML-RPC records into BI-ready pandas DataFrames."""
    today = date.today()
    skin_type_map = _build_skin_type_map(raw)

    # 1. products
    products = _build_base_df(
        raw.get("product.product", []),
        m2o_fields=["categ_id", "product_tmpl_id"],
        plain_fields=[
            "id",
            "name",
            "default_code",
            "description_sale",
            "list_price",
            "standard_price",
            "qty_available",
            "virtual_available",
        ],
    )
    if not products.empty:
        products["categ_id_name"] = products["categ_id_name"].fillna("Chưa phân loại")
        products["default_code"] = products["default_code"].fillna("")
        products["description_sale"] = products["description_sale"].fillna("").astype(str)
        products["skin_types"] = products.apply(
            lambda r: skin_type_map.get(
                int(r["product_tmpl_id_id"]) if pd.notna(r.get("product_tmpl_id_id")) else int(r["id"]),
                "",
            ),
            axis=1,
        )
        products["routine_step"] = products["default_code"].apply(_infer_routine_step)
        products["unit_margin"] = products["list_price"].fillna(0) - products["standard_price"].fillna(0)
        products["unit_margin_pct"] = products.apply(
            lambda r: round(r["unit_margin"] / r["list_price"] * 100, 2) if (r["list_price"] or 0) > 0 else 0.0,
            axis=1,
        )
        products["stock_value_est"] = products["qty_available"].fillna(0) * products["standard_price"].fillna(0)

    # 2. sales_orders
    sales_orders = _build_base_df(
        raw.get("sale.order", []),
        m2o_fields=["partner_id", "team_id"],
        plain_fields=["id", "name", "date_order", "state", "amount_untaxed", "amount_tax", "amount_total", "margin", "invoice_status"],
    )
    if not sales_orders.empty:
        sales_orders["date_order"] = pd.to_datetime(sales_orders["date_order"], errors="coerce")
        sales_orders["order_date"] = sales_orders["date_order"].dt.strftime("%Y-%m-%d")
        sales_orders["order_month"] = sales_orders["date_order"].dt.strftime("%Y-%m")
        sales_orders["amount_untaxed"] = pd.to_numeric(sales_orders["amount_untaxed"], errors="coerce").fillna(0.0)
        sales_orders["amount_tax"] = pd.to_numeric(sales_orders["amount_tax"], errors="coerce").fillna(0.0)
        sales_orders["amount_total"] = pd.to_numeric(sales_orders["amount_total"], errors="coerce").fillna(0.0)
        sales_orders["margin"] = pd.to_numeric(sales_orders["margin"], errors="coerce").fillna(0.0)
        sales_orders["margin_pct"] = sales_orders.apply(
            lambda r: round(r["margin"] / r["amount_untaxed"] * 100, 2) if r["amount_untaxed"] > 0 else 0.0,
            axis=1,
        )
        sales_orders["state_vi"] = sales_orders["state"].map(SALE_STATE_VI).fillna(sales_orders["state"])
        sales_orders["invoice_status_vi"] = (
            sales_orders["invoice_status"].map(INVOICE_STATUS_VI).fillna(sales_orders["invoice_status"])
        )
        sales_orders["team_id_name"] = sales_orders["team_id_name"].fillna("Chưa gắn kênh")

    # 3. sales_lines
    sales_lines = _build_base_df(
        raw.get("sale.order.line", []),
        m2o_fields=["order_id", "product_id"],
        plain_fields=["id", "product_uom_qty", "qty_delivered", "price_unit", "price_subtotal", "purchase_price", "margin"],
    )
    if not sales_lines.empty:
        for col in ["product_uom_qty", "qty_delivered", "price_unit", "price_subtotal", "purchase_price", "margin"]:
            sales_lines[col] = pd.to_numeric(sales_lines[col], errors="coerce").fillna(0.0)
        sales_lines["margin_pct"] = sales_lines.apply(
            lambda r: round(r["margin"] / r["price_subtotal"] * 100, 2) if r["price_subtotal"] > 0 else 0.0,
            axis=1,
        )
        pname_lower = sales_lines["product_id_name"].fillna("").str.lower()
        sales_lines["is_delivery"] = pname_lower.str.contains("delivery|giao hàng|vận chuyển", regex=True)
        sales_lines["is_discount"] = (sales_lines["price_subtotal"] < 0) | pname_lower.str.contains(
            "giảm giá|discount|%|chiết khấu|khuyến mãi", regex=True
        )
        # Enrich with order metadata & product category
        if not sales_orders.empty:
            so_meta = sales_orders[["id", "state", "state_vi", "team_id_name", "partner_id_name", "order_date"]].rename(
                columns={"id": "order_id_id", "state": "order_state", "state_vi": "order_state_vi", "team_id_name": "channel_name", "partner_id_name": "customer_name"}
            )
            sales_lines = sales_lines.merge(so_meta, on="order_id_id", how="left")
        if not products.empty:
            prod_meta = products[["id", "default_code", "categ_id_name"]].rename(
                columns={"id": "product_id_id", "default_code": "sku"}
            )
            sales_lines = sales_lines.merge(prod_meta, on="product_id_id", how="left")
            sales_lines["categ_id_name"] = sales_lines["categ_id_name"].fillna("Khác")

    # 4. purchase_orders
    purchase_orders = _build_base_df(
        raw.get("purchase.order", []),
        m2o_fields=["partner_id"],
        plain_fields=["id", "name", "date_order", "state", "amount_untaxed", "amount_total", "invoice_status"],
    )
    if not purchase_orders.empty:
        purchase_orders["date_order"] = pd.to_datetime(purchase_orders["date_order"], errors="coerce")
        purchase_orders["order_date"] = purchase_orders["date_order"].dt.strftime("%Y-%m-%d")
        purchase_orders["amount_untaxed"] = pd.to_numeric(purchase_orders["amount_untaxed"], errors="coerce").fillna(0.0)
        purchase_orders["amount_total"] = pd.to_numeric(purchase_orders["amount_total"], errors="coerce").fillna(0.0)
        purchase_orders["state_vi"] = purchase_orders["state"].map(PURCHASE_STATE_VI).fillna(purchase_orders["state"])
        purchase_orders["invoice_status_vi"] = (
            purchase_orders["invoice_status"].map(INVOICE_STATUS_VI).fillna(purchase_orders["invoice_status"])
        )

    # 5. inventory_quants
    inventory_quants = _build_base_df(
        raw.get("stock.quant", []),
        m2o_fields=["product_id", "location_id", "lot_id"],
        plain_fields=["id", "quantity", "reserved_quantity", "available_quantity", "value"],
    )
    if not inventory_quants.empty:
        for col in ["quantity", "reserved_quantity", "available_quantity", "value"]:
            inventory_quants[col] = pd.to_numeric(inventory_quants[col], errors="coerce").fillna(0.0)
        inventory_quants["lot_id_name"] = inventory_quants["lot_id_name"].fillna("Không theo lô")
        inventory_quants["location_id_name"] = inventory_quants["location_id_name"].fillna("Khác")
        if not products.empty:
            prod_meta = products[["id", "default_code", "categ_id_name", "standard_price"]].rename(
                columns={"id": "product_id_id", "default_code": "sku"}
            )
            inventory_quants = inventory_quants.merge(prod_meta, on="product_id_id", how="left")
            inventory_quants["categ_id_name"] = inventory_quants["categ_id_name"].fillna("Chưa phân loại")

    # 6. inventory_lots (FEFO warning table)
    inventory_lots = _build_base_df(
        raw.get("stock.lot", []),
        m2o_fields=["product_id", "location_id"],
        plain_fields=["id", "name", "expiration_date", "product_qty"],
    )
    if not inventory_lots.empty:
        inventory_lots["product_qty"] = pd.to_numeric(inventory_lots["product_qty"], errors="coerce").fillna(0.0)
        inventory_lots["expiration_dt"] = pd.to_datetime(inventory_lots["expiration_date"], errors="coerce")
        inventory_lots["expiration_date_str"] = inventory_lots["expiration_dt"].dt.strftime("%Y-%m-%d")
        inventory_lots["days_to_expiry"] = inventory_lots["expiration_dt"].apply(
            lambda dt: int((dt.date() - today).days) if pd.notna(dt) else None
        )
        statuses_actions = inventory_lots["days_to_expiry"].apply(_classify_fefo)
        inventory_lots["fefo_status"] = [sa[0] for sa in statuses_actions]
        inventory_lots["fefo_action"] = [sa[1] for sa in statuses_actions]
        # Fill missing lot locations from active stock.quant when available
        if not inventory_quants.empty:
            active_q = inventory_quants[inventory_quants["quantity"] > 0]
            loc_map = (
                active_q.groupby("lot_id_id")["location_id_name"]
                .apply(lambda s: ", ".join(sorted(set(s.dropna()))))
                .to_dict()
            )
            val_map = active_q.groupby("lot_id_id")["value"].sum().to_dict()
            inventory_lots["location_resolved"] = inventory_lots.apply(
                lambda r: loc_map.get(r["id"]) or r["location_id_name"] or "Đã xuất hết / Không rõ",
                axis=1,
            )
            inventory_lots["lot_value"] = inventory_lots["id"].map(val_map).fillna(0.0)
        else:
            inventory_lots["location_resolved"] = inventory_lots["location_id_name"].fillna("Không rõ")
            inventory_lots["lot_value"] = 0.0
        if not products.empty:
            prod_meta = products[["id", "default_code", "categ_id_name"]].rename(
                columns={"id": "product_id_id", "default_code": "sku"}
            )
            inventory_lots = inventory_lots.merge(prod_meta, on="product_id_id", how="left")
            inventory_lots["categ_id_name"] = inventory_lots["categ_id_name"].fillna("Chưa phân loại")
        inventory_lots = inventory_lots.drop(columns=["expiration_dt"])

    # 7. account_moves
    account_moves = _build_base_df(
        raw.get("account.move", []),
        m2o_fields=["partner_id"],
        plain_fields=[
            "id",
            "name",
            "move_type",
            "state",
            "payment_state",
            "invoice_date",
            "invoice_date_due",
            "amount_untaxed_signed",
            "amount_total_signed",
            "amount_residual_signed",
        ],
    )
    if not account_moves.empty:
        for col in ["amount_untaxed_signed", "amount_total_signed", "amount_residual_signed"]:
            account_moves[col] = pd.to_numeric(account_moves[col], errors="coerce").fillna(0.0)
        account_moves["doc_type_vi"] = account_moves["move_type"].map(MOVE_TYPE_VI).fillna(account_moves["move_type"])
        account_moves["payment_status_vi"] = (
            account_moves["payment_state"].map(PAYMENT_STATE_VI).fillna(account_moves["payment_state"])
        )
        account_moves["abs_total"] = account_moves["amount_total_signed"].abs()
        account_moves["abs_residual"] = account_moves["amount_residual_signed"].abs()
        due_dt = pd.to_datetime(account_moves["invoice_date_due"], errors="coerce")
        account_moves["days_overdue"] = due_dt.apply(
            lambda dt: max(0, int((today - dt.date()).days)) if pd.notna(dt) else 0
        )

    # 8. crm_leads
    crm_leads = _build_base_df(
        raw.get("crm.lead", []),
        m2o_fields=["partner_id", "stage_id"],
        plain_fields=["id", "name", "expected_revenue", "probability", "type", "create_date"],
    )
    if not crm_leads.empty:
        crm_leads["expected_revenue"] = pd.to_numeric(crm_leads["expected_revenue"], errors="coerce").fillna(0.0)
        crm_leads["probability"] = pd.to_numeric(crm_leads["probability"], errors="coerce").fillna(0.0)
        crm_leads["weighted_revenue"] = (crm_leads["expected_revenue"] * crm_leads["probability"] / 100.0).round(0)
        crm_leads["stage_id_name"] = crm_leads["stage_id_name"].fillna("Chưa phân giai đoạn")
        crm_leads["create_date_str"] = pd.to_datetime(crm_leads["create_date"], errors="coerce").dt.strftime("%Y-%m-%d")

    return {
        "sales_orders": sales_orders,
        "sales_lines": sales_lines,
        "purchase_orders": purchase_orders,
        "inventory_lots": inventory_lots,
        "inventory_quants": inventory_quants,
        "account_moves": account_moves,
        "crm_leads": crm_leads,
        "products": products,
    }


def _style_excel_sheet(ws) -> None:
    """Apply clean Rừng Beauty header styling and auto column widths."""
    header_fill = PatternFill(start_color="1B4332", end_color="1B4332", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=10)
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col_idx in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_idx)
        max_len = 0
        for row in ws.iter_rows(min_row=1, max_row=min(ws.max_row, 200), min_col=col_idx, max_col=col_idx):
            val = row[0].value
            if val is not None:
                max_len = max(max_len, len(str(val)))
        ws.column_dimensions[col_letter].width = min(max(max_len + 3, 12), 45)


def export_datasets(
    dfs: dict[str, pd.DataFrame],
    data_dir: Path = DATA_DIR,
    source_mode: str = "odoo_xmlrpc_live",
    odoo_url: str = DEFAULT_ODOO_URL,
) -> dict[str, Any]:
    """Export BI datasets to UTF-8-SIG CSVs, multi-sheet Excel, and sync metadata."""
    data_dir.mkdir(parents=True, exist_ok=True)
    row_counts: dict[str, int] = {}

    # 1. Export CSVs
    for table_name, df in dfs.items():
        csv_path = data_dir / f"{table_name}.csv"
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        row_counts[table_name] = int(len(df))

    # 2. Export multi-sheet Excel workbook for Power BI Desktop
    excel_path = data_dir / EXCEL_FILENAME
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        for table_name, df in dfs.items():
            sheet_df = df.copy()
            # Ensure timezone-naive datetimes for Excel compatibility
            for col in sheet_df.columns:
                if pd.api.types.is_datetime64_any_dtype(sheet_df[col]):
                    sheet_df[col] = sheet_df[col].dt.tz_localize(None)
            sheet_name = table_name[:31]
            sheet_df.to_excel(writer, sheet_name=sheet_name, index=False)
            _style_excel_sheet(writer.sheets[sheet_name])

    # 3. Export sync metadata
    metadata = {
        "synced_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source_mode": source_mode,
        "odoo_url": odoo_url,
        "excel_path": str(excel_path),
        "row_counts": row_counts,
    }
    meta_path = data_dir / METADATA_FILENAME
    meta_path.write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    return metadata


def load_local_datasets(data_dir: Path = DATA_DIR) -> tuple[dict[str, pd.DataFrame], dict[str, Any]]:
    """Load cached CSV datasets and metadata for instant dashboard startup."""
    dfs: dict[str, pd.DataFrame] = {}
    for table_name in TABLE_NAMES:
        csv_path = data_dir / f"{table_name}.csv"
        if csv_path.exists():
            dfs[table_name] = pd.read_csv(csv_path, encoding="utf-8-sig")
        else:
            dfs[table_name] = pd.DataFrame()

    meta_path = data_dir / METADATA_FILENAME
    if meta_path.exists():
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
    else:
        metadata = {
            "synced_at": "Chưa đồng bộ",
            "source_mode": "empty",
            "odoo_url": DEFAULT_ODOO_URL,
            "row_counts": {k: int(len(v)) for k, v in dfs.items()},
        }
    return dfs, metadata
