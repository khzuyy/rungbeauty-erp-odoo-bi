# Rừng Beauty — Hệ thống BI Dashboard tương tác (Kết hợp Web BI & Power BI)

Giải pháp **Phần (1) BI Dashboard tương tác kéo dữ liệu trực tiếp từ Odoo Online (`https://edu-rungbeauty.odoo.com`)** cho đồ án **IS336 — Nhóm 10 (Rừng Beauty)**.

## Kiến trúc kết hợp

```text
Odoo Online (edu-rungbeauty, Odoo 20.0+e)
        │  (XML-RPC API: /xmlrpc/2/common & /xmlrpc/2/object)
        ▼
odoo_connector.py  ──►  data/rungbeauty_bi_data.xlsx + data/*.csv
        │                          │
        ▼                          ▼
Web BI Dashboard (app.py)   Power BI Desktop (Excel hoặc pbi_odoo_live.py)
http://localhost:8501       + DAX_Measures_RungBeauty.dax
```

## 1. Cấu hình Odoo API Key (chỉ cần làm 1 lần)

Vì **Odoo Online (SaaS)** không mở cổng PostgreSQL trực tiếp, bạn kết nối qua **XML-RPC API Key**:

1. Đăng nhập Odoo: `https://edu-rungbeauty.odoo.com`
2. Bấm vào **Avatar góc phải trên → My Profile (Hồ sơ của tôi) → Account Security (Bảo mật tài khoản)**
3. Tại mục **API Keys**, bấm **New API Key** → đặt tên `BI_Dashboard` → copy key hiển thị.
4. Sao chép `.env.example` thành `.env` trong thư mục `BI_Dashboard/` và dán key vào `ODOO_API_KEY`:
   ```env
   ODOO_URL=https://edu-rungbeauty.odoo.com
   ODOO_DB=edu-rungbeauty
   ODOO_USERNAME=your-email@example.com
   ODOO_API_KEY=dan_api_key_cua_ban_vao_day
   ```
   *(Hoặc nhập trực tiếp vào thanh bên trái của Web BI Dashboard — key không bị lưu cứng trong mã nguồn.)*

## 2. Chạy Web BI Dashboard tương tác

```powershell
cd bi_dashboard
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Mở trình duyệt tại `http://localhost:8501`.

## 3. Đồng bộ dữ liệu sang Power BI Desktop

- **Cách nhanh:** Bấm nút **🔄 Đồng bộ dữ liệu Live từ Odoo & Cập nhật Power BI** trên Web BI Dashboard, hoặc chạy:
  ```powershell
  python sync_odoo_to_powerbi.py
  ```
- Sau đó mở `Power BI Desktop` theo hướng dẫn chi tiết tại [HuongDan_PowerBI_RungBeauty.md](powerbi/HuongDan_PowerBI_RungBeauty.md).

## Cấu trúc thư mục

- `odoo_connector.py` — Module dùng chung: kết nối Odoo XML-RPC, chuẩn hóa 8 bảng, xuất CSV/Excel.
- `sync_odoo_to_powerbi.py` — Script CLI đồng bộ dữ liệu Live sang `data/`.
- `app.py` — Web BI Dashboard tương tác 5 tab (Streamlit + Plotly).
- `data/rungbeauty_bi_data.xlsx` & `data/*.csv` — Dữ liệu thực tế từ Odoo phục vụ Web BI & Power BI.
- `powerbi/pbi_odoo_live.py` — Script kết nối trực tiếp Odoo XML-RPC trong Power BI Desktop.
- `powerbi/DAX_Measures_RungBeauty.dax` — Bộ công thức DAX cho 5 phân hệ.
- `powerbi/HuongDan_PowerBI_RungBeauty.md` — Hướng dẫn thiết lập Power BI & Star Schema.
