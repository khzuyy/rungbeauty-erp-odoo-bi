# Hướng dẫn Kết nối & Thiết kế Power BI Desktop — Rừng Beauty ERP

Tài liệu này hướng dẫn 2 cách nạp dữ liệu thực từ **Odoo Online (`https://edu-rungbeauty.odoo.com`)** vào **Power BI Desktop** đã cài sẵn trên máy, kèm sơ đồ quan hệ Star Schema và bộ bố cục 4 trang báo cáo cho đồ án **IS336**.

---

## Cách 1 (Khuyên dùng khi demo): Kết nối qua file Excel đồng bộ tự động

Ưu điểm: **Nhanh, ổn định, không bị lỗi môi trường Python của Power BI**, đồng thời vẫn kéo dữ liệu Live 100% từ Odoo chỉ với 1 cú bấm.

1. **Cập nhật dữ liệu mới nhất từ Odoo:**
   - Cách A: Bấm nút **🔄 Đồng bộ dữ liệu Live từ Odoo & Cập nhật Power BI** trên Web BI Dashboard (`http://localhost:8501`).
   - Cách B: Chạy lệnh trong PowerShell tại thư mục `BI_Dashboard`:
     ```powershell
     python sync_odoo_to_powerbi.py
     ```
   - File xuất ra tại: `BI_Dashboard\data\rungbeauty_bi_data.xlsx` (8 sheet chuẩn hóa).
2. **Mở Power BI Desktop → Get Data → Excel workbook.**
3. Chọn file `BI_Dashboard\data\rungbeauty_bi_data.xlsx`.
4. Tích chọn cả **8 bảng**: `sales_orders`, `sales_lines`, `purchase_orders`, `inventory_lots`, `inventory_quants`, `account_moves`, `crm_leads`, `products` → bấm **Load**.
5. Khi có dữ liệu mới trên Odoo: bấm đồng bộ (A hoặc B) rồi vào Power BI bấm **Home → Refresh**.

---

## Cách 2 (Kết nối trực tiếp): Python Script XML-RPC ngay trong Power BI

Ưu điểm: Power BI tự gọi thẳng Odoo API mỗi khi bấm **Refresh**, không cần file trung gian.

1. Kiểm tra đường dẫn Python trong Power BI Desktop: **File → Options and settings → Options → Python scripting** → đảm bảo chọn đúng Python 3.14 có cài `pandas`.
2. Đặt biến môi trường Windows `ODOO_API_KEY` (hoặc điền tạm trực tiếp trong script trên máy cá nhân; **không** push key lên Git).
3. Trong Power BI Desktop: **Get Data → More... → Other → Python script**.
4. Mở file [pbi_odoo_live.py](pbi_odoo_live.py), copy toàn bộ dán vào ô script → **OK**.
5. Chọn các DataFrame (`df_sales_orders`, `df_sales_lines`, `df_purchase_orders`, `df_inventory_lots`, `df_inventory_quants`, `df_account_moves`, `df_crm_leads`, `df_products`) → **Load**.

---

## Sơ đồ quan hệ Star Schema (Model View)

Trong Power BI **Model view**, tạo các quan hệ `1 → *` (One-to-Many) như sau:

| Bảng chiều (Dimension — 1) | Cột khóa | Bảng sự kiện (Fact — *) | Cột khóa ngoại |
| :--- | :--- | :--- | :--- |
| `products` | `id` | `sales_lines` | `product_id_id` |
| `products` | `id` | `inventory_lots` | `product_id_id` |
| `products` | `id` | `inventory_quants` | `product_id_id` |
| `sales_orders` | `id` | `sales_lines` | `order_id_id` |
| `inventory_lots` | `id` | `inventory_quants` | `lot_id_id` |

> **Lưu ý:** Sau khi tạo quan hệ, tạo 1 bảng rỗng `_Measures` (`Enter Data`) rồi dán các công thức trong [DAX_Measures_RungBeauty.dax](DAX_Measures_RungBeauty.dax) để quản lý KPI tập trung.

---

## Gợi ý bố cục 4 trang báo cáo Power BI (.pbix)

1. **Trang 1 — Tổng quan Điều hành (Executive Overview)**
   - 5 KPI Cards: `Doanh Thu Xac Nhan`, `Loi Nhuan Gop`, `Bien Loi Nhuan Gop %`, `Tong Gia Tri Ton Kho`, `Tong Gia Tri Pipeline CRM`.
   - Clustered Column Chart: Doanh thu & Lợi nhuận gộp theo tháng (`order_month`).
   - Donut Chart: Tỷ trọng doanh thu theo kênh (`team_id_name`).
   - Bar Chart: Top sản phẩm theo doanh thu & lợi nhuận gộp.
2. **Trang 2 — Bán hàng & Biên lợi nhuận (Sales & Margin)**
   - Slicer: Trạng thái đơn (`state_vi`), Kênh (`channel_name`), Nhóm hàng (`categ_id_name`).
   - Scatter / Clustered Bar: Biên lợi nhuận gộp `%` theo từng SKU (lọc `is_delivery = FALSE`, `is_discount = FALSE`).
   - Matrix table: Chi tiết khách hàng / đơn hàng / tỷ lệ giao hàng.
3. **Trang 3 — Kho bãi & Cảnh báo FEFO (Inventory & Expiry)**
   - Stacked Bar: Giá trị tồn kho theo vị trí (`WH/Stock` vs `WH/Xa-Date`) và SKU.
   - Donut Chart: Phân bố số lô theo `fefo_status`.
   - Conditional-formatted Table: Cảnh báo Lô & HSD sắp xếp tăng dần theo `days_to_expiry`.
4. **Trang 4 — Mua hàng, Công nợ & CRM (P2P, Finance & CRM)**
   - Stacked Column: Công nợ Phải thu (AR) vs Phải trả (AP) theo `payment_status_vi`.
   - Table: Đối chiếu 3-Way Match (`purchase_orders` với `invoice_status_vi`).
   - Funnel Chart: Pipeline CRM (`stage_id_name` → `expected_revenue` vs `weighted_revenue`).
