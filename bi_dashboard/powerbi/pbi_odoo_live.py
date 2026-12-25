"""Self-contained Python Data Source script for Power BI Desktop (Live Odoo XML-RPC).

How to use in Power BI Desktop:
1. Open Power BI Desktop -> Get Data -> More... -> Other -> Python script
2. Paste the contents of this file (after setting ODOO_API_KEY in Windows Environment
   Variables OR replacing the placeholder below locally — do NOT commit real keys).
3. In the Navigator window, select the DataFrames you want to load:
   - df_sales_orders
   - df_sales_lines
   - df_purchase_orders
   - df_inventory_lots
   - df_inventory_quants
   - df_account_moves
   - df_crm_leads
   - df_products
"""

import os
import ssl
import xmlrpc.client
from datetime import date

import pandas as pd

# ==============================================================================
# CẤU HÌNH KẾT NỐI ODOO (Ưu tiên đọc từ biến môi trường Windows)
# ==============================================================================
ODOO_URL = os.getenv("ODOO_URL", "https://edu-rungbeauty.odoo.com").rstrip("/")
ODOO_DB = os.getenv("ODOO_DB", "edu-rungbeauty")
ODOO_USERNAME = os.getenv("ODOO_USERNAME", "your-email@example.com")
ODOO_API_KEY = os.getenv("ODOO_API_KEY", "DIEN_API_KEY_CUA_BAN_VAO_DAY")

LIMIT = 2000


class _TimeoutTransport(xmlrpc.client.SafeTransport):
    def __init__(self, timeout=30, context=None):
        super().__init__(context=context)
        self._timeout = timeout

    def make_connection(self, host):
        conn = super().make_connection(host)
        conn.timeout = self._timeout
        return conn


def _clean(val):
    if isinstance(val, bool) and val is False:
        return None
    return val


def _fetch(models, uid, model, fields, domain=None, limit=LIMIT):
    return models.execute_kw(
        ODOO_DB,
        uid,
        ODOO_API_KEY,
        model,
        "search_read",
        [domain or []],
        {"fields": fields, "limit": limit},
    )


def _to_df(records, plain_fields, m2o_fields):
    if not records:
        cols = list(plain_fields) + [f"{f}_{s}" for f in m2o_fields for s in ("id", "name")]
        return pd.DataFrame(columns=cols)
    out = {f: [_clean(r.get(f)) for r in records] for f in plain_fields}
    for f in m2o_fields:
        out[f"{f}_id"] = [
            r.get(f)[0] if isinstance(r.get(f), (list, tuple)) and len(r.get(f)) >= 2 else None
            for r in records
        ]
        out[f"{f}_name"] = [
            str(r.get(f)[1]) if isinstance(r.get(f), (list, tuple)) and len(r.get(f)) >= 2 else None
            for r in records
        ]
    return pd.DataFrame(out)


if not ODOO_API_KEY or ODOO_API_KEY == "DIEN_API_KEY_CUA_BAN_VAO_DAY":
    raise ValueError(
        "Chưa cấu hình ODOO_API_KEY. Hãy đặt biến môi trường ODOO_API_KEY "
        "hoặc điền trực tiếp API Key vào script trước khi chạy trong Power BI."
    )

ctx = ssl.create_default_context()
transport = _TimeoutTransport(timeout=30, context=ctx)
common = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/common", transport=transport, allow_none=True)
uid = common.authenticate(ODOO_DB, ODOO_USERNAME, ODOO_API_KEY, {})
if not uid or isinstance(uid, bool):
    raise RuntimeError("Xác thực Odoo XML-RPC thất bại. Kiểm tra lại Email/DB/API Key.")

models = xmlrpc.client.ServerProxy(f"{ODOO_URL}/xmlrpc/2/object", transport=transport, allow_none=True)
today = date.today()

# 1. Products
df_products = _to_df(
    _fetch(models, uid, "product.product", ["id", "name", "default_code", "categ_id", "list_price", "standard_price", "qty_available", "virtual_available"]),
    ["id", "name", "default_code", "list_price", "standard_price", "qty_available", "virtual_available"],
    ["categ_id"],
)

# 2. Sales Orders
df_sales_orders = _to_df(
    _fetch(models, uid, "sale.order", ["id", "name", "partner_id", "date_order", "state", "amount_untaxed", "amount_tax", "amount_total", "margin", "team_id", "invoice_status"]),
    ["id", "name", "date_order", "state", "amount_untaxed", "amount_tax", "amount_total", "margin", "invoice_status"],
    ["partner_id", "team_id"],
)
if not df_sales_orders.empty:
    df_sales_orders["date_order"] = pd.to_datetime(df_sales_orders["date_order"], errors="coerce")
    df_sales_orders["margin_pct"] = df_sales_orders.apply(
        lambda r: round(r["margin"] / r["amount_untaxed"] * 100, 2) if (r["amount_untaxed"] or 0) > 0 else 0.0,
        axis=1,
    )

# 3. Sales Order Lines
df_sales_lines = _to_df(
    _fetch(models, uid, "sale.order.line", ["id", "order_id", "product_id", "product_uom_qty", "qty_delivered", "price_unit", "price_subtotal", "purchase_price", "margin"]),
    ["id", "product_uom_qty", "qty_delivered", "price_unit", "price_subtotal", "purchase_price", "margin"],
    ["order_id", "product_id"],
)
if not df_sales_lines.empty:
    df_sales_lines["is_delivery"] = df_sales_lines["product_id_name"].fillna("").str.lower().str.contains("delivery|giao hàng", regex=True)
    df_sales_lines["is_discount"] = (df_sales_lines["price_subtotal"].fillna(0) < 0) | df_sales_lines["product_id_name"].fillna("").str.lower().str.contains("discount|giảm giá|%", regex=True)

# 4. Purchase Orders
df_purchase_orders = _to_df(
    _fetch(models, uid, "purchase.order", ["id", "name", "partner_id", "date_order", "state", "amount_untaxed", "amount_total", "invoice_status"]),
    ["id", "name", "date_order", "state", "amount_untaxed", "amount_total", "invoice_status"],
    ["partner_id"],
)
if not df_purchase_orders.empty:
    df_purchase_orders["date_order"] = pd.to_datetime(df_purchase_orders["date_order"], errors="coerce")

# 5. Inventory Quants (Internal locations only)
df_inventory_quants = _to_df(
    _fetch(models, uid, "stock.quant", ["id", "product_id", "location_id", "lot_id", "quantity", "reserved_quantity", "available_quantity", "value"], domain=[["location_id.usage", "=", "internal"]]),
    ["id", "quantity", "reserved_quantity", "available_quantity", "value"],
    ["product_id", "location_id", "lot_id"],
)

# 6. Inventory Lots & FEFO Status
df_inventory_lots = _to_df(
    _fetch(models, uid, "stock.lot", ["id", "name", "product_id", "expiration_date", "product_qty", "location_id"]),
    ["id", "name", "expiration_date", "product_qty"],
    ["product_id", "location_id"],
)
if not df_inventory_lots.empty:
    exp_dt = pd.to_datetime(df_inventory_lots["expiration_date"], errors="coerce")
    df_inventory_lots["days_to_expiry"] = exp_dt.apply(lambda dt: int((dt.date() - today).days) if pd.notna(dt) else None)
    df_inventory_lots["fefo_status"] = df_inventory_lots["days_to_expiry"].apply(
        lambda d: "Chưa khai báo HSD" if d is None or pd.isna(d)
        else ("Đã hết hạn" if d < 0 else ("Cận date (< 90 ngày)" if d < 90 else ("Cần xả date (< 180 ngày)" if d < 180 else "An toàn (>= 180 ngày)")))
    )

# 7. Account Moves (Invoices & Bills)
df_account_moves = _to_df(
    _fetch(models, uid, "account.move", ["id", "name", "move_type", "state", "payment_state", "partner_id", "invoice_date", "invoice_date_due", "amount_untaxed_signed", "amount_total_signed", "amount_residual_signed"], domain=[["move_type", "in", ["out_invoice", "out_refund", "in_invoice", "in_refund"]]]),
    ["id", "name", "move_type", "state", "payment_state", "invoice_date", "invoice_date_due", "amount_untaxed_signed", "amount_total_signed", "amount_residual_signed"],
    ["partner_id"],
)
if not df_account_moves.empty:
    df_account_moves["abs_total"] = df_account_moves["amount_total_signed"].abs()
    df_account_moves["abs_residual"] = df_account_moves["amount_residual_signed"].abs()

# 8. CRM Leads / Opportunities
df_crm_leads = _to_df(
    _fetch(models, uid, "crm.lead", ["id", "name", "partner_id", "stage_id", "expected_revenue", "probability", "type", "create_date"]),
    ["id", "name", "expected_revenue", "probability", "type", "create_date"],
    ["partner_id", "stage_id"],
)
if not df_crm_leads.empty:
    df_crm_leads["weighted_revenue"] = (df_crm_leads["expected_revenue"].fillna(0) * df_crm_leads["probability"].fillna(0) / 100.0).round(0)
