<p align="center">
  <img src="docs/images/logo_rungbeauty.png" alt="Rừng Beauty Logo" width="140" />
</p>

<h1 align="center">Rừng Beauty — End-to-End ERP &amp; BI Analytics System (Odoo)</h1>

<p align="center">
  Giải pháp hoạch định nguồn lực doanh nghiệp (ERP) tích hợp quy trình <strong>BPMN 2.0</strong>, <strong>Odoo Online (20.0+e)</strong>, <strong>Web BI Dashboard (Streamlit + Plotly)</strong>, <strong>ML Engine</strong>, <strong>Power BI (DAX)</strong> và <strong>AI LiveChat Agent</strong> cho cửa hàng mỹ phẩm trực tuyến <em>Rừng Beauty</em>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/ERP-Odoo%2020.0%2Be-714B67?style=flat-square&logo=odoo&logoColor=white" alt="Odoo" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Dashboard-Streamlit%20%26%20Plotly-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/BI-Power%20BI%20%26%20DAX-F2C811?style=flat-square&logo=powerbi&logoColor=black" alt="Power BI" />
  <img src="https://img.shields.io/badge/ML-scikit--learn%20(TF--IDF)-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="scikit-learn" />
  <img src="https://img.shields.io/badge/Process-BPMN%202.0-2E7D32?style=flat-square" alt="BPMN 2.0" />
</p>

---

## 1. Bối cảnh & Bài toán kinh doanh

**Rừng Beauty** là cửa hàng mỹ phẩm chính hãng trực tuyến cần chuẩn hóa vận hành và ra quyết định dựa trên dữ liệu thay vì quản lý rời rạc bằng bảng tính. Dự án giải quyết 4 bài toán cốt lõi:

1. **Quản trị quy trình khép kín**: Liên thông dữ liệu giữa **CRM → Bán hàng & eCommerce → Kho bãi (FEFO) → Mua hàng (3-Way Matching) → Kế toán (AR/AP)**.
2. **Kiểm soát tồn kho theo Lô & Hạn sử dụng (FEFO)**: Cảnh báo lô cận date (`< 90 ngày` / `< 180 ngày`), đề xuất xả date (`WH/Xa-Date`) để giảm thất thoát mỹ phẩm.
3. **Phân tích điều hành thời gian thực**: Đồng bộ trực tiếp dữ liệu từ **Odoo Online** qua XML-RPC API lên **Web BI Dashboard** và **Power BI Desktop**.
4. **Tự động hóa tư vấn & hỗ trợ quyết định**: Tích hợp **AI Agent LiveChat** thu thập Lead vào CRM và **ML Engine** gợi ý routine chăm sóc da, dự báo nhu cầu nhập hàng (xuất file RFQ Excel).

---

## 2. Kiến trúc hệ thống

```text
Odoo Online (edu-rungbeauty, Odoo 20.0+e)
  ├─ CRM · Sales / Website eCommerce · Inventory (Lot/FEFO) · Purchase · Accounting
  └─ AI LiveChat Agent (ai_agent/) ──► Tự động tạo Lead vào CRM
        │
        │  XML-RPC API (/xmlrpc/2/common & /xmlrpc/2/object)
        ▼
bi_dashboard/odoo_connector.py
  ├─ Chuẩn hóa 8 bảng dữ liệu (sales_orders, sales_lines, purchase_orders,
  │  inventory_lots, inventory_quants, account_moves, crm_leads, products)
  └─ Xuất snapshot: data/rungbeauty_bi_data.xlsx + data/*.csv
        │
        ├──────────────────────────────┐
        ▼                              ▼
Streamlit Web BI (app.py)      Power BI Desktop (Star Schema)
  ├─ 6 tab phân tích ERP         ├─ powerbi/pbi_odoo_live.py (live refresh)
  └─ ML Engine (ml_engine.py)    └─ powerbi/DAX_Measures_RungBeauty.dax
     · Gợi ý TF-IDF (FEFO-aware)    (24 DAX measures cho 5 phân hệ)
     · Dự báo & kế hoạch nhập RFQ
```

---

## 3. Hình ảnh minh họa

### Web BI Dashboard & Dự báo ML
| Tổng quan điều hành (Executive Overview) | Dự báo & Gợi ý ML (Forecast & Recommender) |
| :---: | :---: |
| ![BI Overview](docs/images/3_7_1_bi_overview.png) | ![ML Forecast](docs/images/3_7_2_ml_forecast.png) |

### Website eCommerce & AI Agent LiveChat
| Cửa hàng trực tuyến Rừng Beauty | Trợ lý AI tư vấn da tích hợp CRM |
| :---: | :---: |
| ![Website Shop](docs/images/3_4_1_website_shop.png) | ![AI Agent LiveChat](docs/images/3_5_3_ai_agent_livechat.png) |

### Quy trình chuẩn BPMN 2.0 (Minh họa: Quản lý Kho & FEFO)
![BPMN Quản lý Kho](bpmn/03_BPMN_QuanLyKho_GopChung_RungBeauty.png)

> Toàn bộ 5 bộ sơ đồ BPMN (CRM, Bán hàng, Kho nhập/xuất FEFO, Mua hàng, Kế toán) ở định dạng `.svg`/`.png` và file nguồn `.bpmn` nằm trong thư mục [`bpmn/`](bpmn/).

### Slide Thuyết trình Cuối kỳ (12 Slide HTML · 16:9) & Hướng dẫn Nhóm 10
- **Bộ slide trình chiếu:** [`slides/index.html`](slides/index.html) (thiết kế chuẩn 1920×1080, nhúng sẵn BPMN SVG & ảnh chụp Odoo/BI, hỗ trợ click phóng to khi Q&A, phím `N` xem ghi chú thuyết trình 10 phút, phím `E` sửa chữ trực tiếp).
  - *Cách xem:* Tải/clone repo rồi mở trực tiếp `slides/index.html` bằng Chrome/Edge (hoặc bật **GitHub Pages** tại `Settings → Pages → Branch: main / root` để mở link `https://khzuyy.github.io/rungbeauty-erp-odoo-bi/slides/`).
- **Hướng dẫn thuyết trình, Demo & Q&A cho cả nhóm:** [`docs/HUONG_DAN_THUYET_TRINH_NHOM10.md`](docs/HUONG_DAN_THUYET_TRINH_NHOM10.md) — gồm bảng phân công 10 phút từng thành viên, checklist mã chứng từ/số liệu cần nắm, kịch bản Demo 3 chặng và 12 câu hỏi phản biện dự kiến.

---

## 4. Các phân hệ chính

| Phân hệ | Đường dẫn | Nội dung nổi bật |
| :--- | :--- | :--- |
| **Web BI Dashboard** | [`bi_dashboard/app.py`](bi_dashboard/app.py) | 6 tab tương tác: *Tổng quan*, *Bán hàng & Lợi nhuận*, *Kho bãi & FEFO*, *Mua hàng & Kế toán*, *CRM & Khách hàng*, *Dự báo & Gợi ý ML*. |
| **Odoo Data Connector** | [`bi_dashboard/odoo_connector.py`](bi_dashboard/odoo_connector.py) | Kết nối **Odoo Online XML-RPC API** (không cần mở cổng PostgreSQL), trích xuất & chuẩn hóa 8 bảng sang CSV/Excel. |
| **ML Engine** | [`bi_dashboard/ml_engine.py`](bi_dashboard/ml_engine.py) | Gợi ý sản phẩm/routine bằng **TF-IDF + Cosine Similarity** kết hợp ưu tiên tồn kho FEFO; lập kế hoạch tái đặt hàng (`compute_reorder_plan`), dự báo tồn kho (`forecast_sku_trajectory`) & xuất RFQ Excel. |
| **Power BI & DAX** | [`bi_dashboard/powerbi/`](bi_dashboard/powerbi/) | Star Schema 8 bảng, script kết nối trực tiếp [`pbi_odoo_live.py`](bi_dashboard/powerbi/pbi_odoo_live.py) và **24 công thức DAX** trong [`DAX_Measures_RungBeauty.dax`](bi_dashboard/powerbi/DAX_Measures_RungBeauty.dax) (Sales, Purchase, Inventory/FEFO, Accounting AR/AP, CRM). |
| **BPMN 2.0 Workflows** | [`bpmn/`](bpmn/) | 5 bộ sơ đồ chuẩn vector (`.svg`/`.png`) cho CRM, Bán hàng, Quản lý Kho (nhập & xuất FEFO), Mua hàng, Kế toán + file nguồn `.bpmn`. |
| **AI LiveChat Agent** | [`ai_agent/`](ai_agent/) | System prompt chống hallucination và Knowledge Base sản phẩm để AI tư vấn skincare & chuyển đổi Lead vào CRM Odoo. |

---

## 5. Hướng dẫn chạy nhanh (Quick Start)

### Chạy ngay với dữ liệu snapshot có sẵn
Ứng dụng hoạt động ngay bằng dữ liệu mẫu đã đóng gói trong `bi_dashboard/data/` mà **không cần** tài khoản Odoo:

```bash
git clone https://github.com/khzuyy/rungbeauty-erp-odoo-bi.git
cd rungbeauty-erp-odoo-bi/bi_dashboard
pip install -r requirements.txt
streamlit run app.py
```

Sau khi chạy, mở trình duyệt tại `http://localhost:8501`.

### Kết nối dữ liệu Live từ Odoo Online (tùy chọn)
1. Trên Odoo Online: **Avatar → My Profile → Account Security → API Keys → New API Key**.
2. Sao chép `bi_dashboard/.env.example` thành `bi_dashboard/.env` và điền thông tin:
   ```env
   ODOO_URL=https://your-instance.odoo.com
   ODOO_DB=your-db-name
   ODOO_USERNAME=your-email@example.com
   ODOO_API_KEY=your_odoo_api_key_here
   ```
3. Chạy đồng bộ dữ liệu sang `data/` (cho cả Web BI & Power BI):
   ```bash
   python sync_odoo_to_powerbi.py
   ```
4. Xem hướng dẫn thiết lập Star Schema & Power BI tại [`bi_dashboard/powerbi/HuongDan_PowerBI_RungBeauty.md`](bi_dashboard/powerbi/HuongDan_PowerBI_RungBeauty.md).

---

## 6. Cấu trúc thư mục

```text
rungbeauty-erp-odoo-bi/
├── README.md
├── .gitignore
├── bi_dashboard/                  # Web BI Dashboard (Streamlit + Plotly + ML)
│   ├── app.py                     # 6 tab phân tích ERP tương tác
│   ├── odoo_connector.py          # Module kết nối Odoo XML-RPC & chuẩn hóa 8 bảng
│   ├── ml_engine.py               # TF-IDF recommender, reorder plan & RFQ export
│   ├── sync_odoo_to_powerbi.py    # Script CLI đồng bộ dữ liệu Live
│   ├── requirements.txt
│   ├── .env.example               # Mẫu biến môi trường (không chứa API key thật)
│   ├── data/                      # Snapshot dữ liệu mẫu (CSV/Excel)
│   └── powerbi/                   # pbi_odoo_live.py, DAX measures & hướng dẫn
├── bpmn/                          # 5 bộ sơ đồ BPMN 2.0 (.svg / .png)
│   └── source/                    # File nguồn .bpmn sạch
├── ai_agent/                      # System prompt & Knowledge base LiveChat AI
├── slides/                        # Bộ 12 slide báo cáo cuối kỳ (HTML 16:9)
│   ├── index.html                 # File trình chiếu chính (click zoom, notes N, edit E)
│   └── assets/                    # Logo, 5 BPMN SVG & 14 ảnh chụp đã chọn lọc
└── docs/
    ├── HUONG_DAN_THUYET_TRINH_NHOM10.md  # Phân công 10p, checklist, kịch bản Demo & Q&A
    └── images/                    # Logo & ảnh chụp màn hình minh họa
```

---

## 7. Phân công công việc — Nhóm 10 (IS336.R13)

| STT | Thành viên | Vai trò | Nhiệm vụ phụ trách |
| :---: | :--- | :--- | :--- |
| 1 | **Hà Phan Khánh Duy** | Trưởng nhóm / Quản trị Odoo & BI/ML | Quản trị hệ thống Odoo Online, phân quyền RBAC/Audit/Backup (Ch. 4); kết nối XML-RPC, xây dựng Web BI Dashboard, ML Engine & Power BI DAX (Mục 3.7); tổng hợp & kiểm duyệt báo cáo. |
| 2 | **Đinh Vũ Minh Khôi** | Phụ trách Bán hàng & Website eCommerce | Thiết kế BPMN 2.0 & đặc tả quy trình Bán hàng (Mục 3.4); xây dựng Website `/shop`, `/chinh-sach`, danh mục 18 SKU mỹ phẩm & mã giảm giá `RUNG10`; kiểm thử luồng Quotation → SO → Delivery. |
| 3 | **Nguyễn Trung Kiên** | Phụ trách Quản lý Kho & FEFO | Thiết kế BPMN 2.0 Nhập kho & Xuất kho FEFO/Scrap (Mục 3.3); cấu hình quản lý Lô & Hạn sử dụng (`stock.lot`), kho `WH/Stock` & kho xả hàng `WH/Xa-Date`; xử lý ngoại lệ hàng cận date/hỏng (Scrap). |
| 4 | **Đào Trọng Định** | Phụ trách Mua hàng & Kế toán | Thiết kế BPMN 2.0 Mua hàng & Tài chính Kế toán (Mục 3.2 & 3.6); triển khai luồng RFQ → PO → Receipt → đối chiếu 3 chiều (3-Way Matching), hóa đơn AR/AP & báo cáo tài chính P&L. |
| 5 | **Nguyễn Thành Khang** | Phụ trách CRM, AI LiveChat & Trình bày | Thiết kế BPMN 2.0 CRM & Chatbot (Mục 3.5); xây dựng Knowledge Base & cấu hình AI LiveChat Agent tự động tạo Lead vào CRM; biên soạn Chương 1, 2, 5, Slide thuyết trình & Video demo. |

---

## Lưu ý về dữ liệu & mục đích sử dụng

- **Academic Project — Educational Purpose**: Dự án được thực hiện phục vụ học phần **Hoạch định Nguồn lực Doanh nghiệp (IS336)** tại Trường Đại học Công nghệ Thông tin (UIT).
- Toàn bộ khóa API, thông tin môi trường `.env` và ảnh chụp nhạy cảm đã được loại bỏ khỏi repository; email đăng nhập cá nhân trên ảnh phân quyền RBAC trong `slides/assets/4_2_1_users_roles.png` cũng đã được làm mờ trước khi công khai. Dữ liệu trong `bi_dashboard/data/` là dữ liệu mô phỏng học tập phục vụ mục đích trình diễn BI/ML.
