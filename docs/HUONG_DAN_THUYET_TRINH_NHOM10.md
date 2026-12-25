# Hướng dẫn Thuyết trình, Demo & Phản biện (Q&A) — Nhóm 10 (Rừng Beauty)

Tài liệu nội bộ giúp 5 thành viên **Nhóm 10 (IS336.R13)** xem slide, nắm đúng số liệu/chứng từ của phần mình, phối hợp mạch lạc trong **10 phút thuyết trình + ~6 phút Demo live** và tự tin trả lời phản biện.

---

## 1. Cách xem & trình chiếu bộ Slide HTML (`slides/index.html`)

> **Lưu ý khi mở trên GitHub:** Bấm trực tiếp vào file `slides/index.html` trên GitHub chỉ hiện mã nguồn HTML. Để xem giao diện trình chiếu chuẩn 16:9, chọn **1 trong 2 cách**:

1. **Xem trực tiếp trên máy (nhanh nhất, không phụ thuộc mạng phòng học):**
   - `git clone https://github.com/khzuyy/rungbeauty-erp-odoo-bi.git` (hoặc bấm **Code → Download ZIP** rồi giải nén).
   - Mở thư mục `slides/` và **double-click `index.html`** bằng Chrome hoặc Edge. *(Giữ nguyên thư mục `slides/assets/` đi kèm để hiển thị đủ logo, 5 sơ đồ BPMN vector và 14 ảnh chụp Odoo/BI.)*
2. **Xem online qua GitHub Pages (sau khi Trưởng nhóm bật Pages):**
   - Bật tại **Settings → Pages → Build and deployment: Deploy from branch `main` / `/ (root)` → Save**.
   - Link trình chiếu trực tiếp: `https://khzuyy.github.io/rungbeauty-erp-odoo-bi/slides/`

### Phím tắt & thao tác khi thuyết trình
| Phím / Thao tác | Tác dụng |
| :--- | :--- |
| `←` / `→` / `↑` / `↓` / `Space` / `PgUp` / `PgDn` | Chuyển slide trước / sau (có thể bấm các chấm tròn nhỏ phía dưới hoặc mở thẳng `#1`–`#12` trên URL) |
| **Click vào bất kỳ sơ đồ BPMN hoặc ảnh Odoo/BI** | Phóng to toàn màn hình (rất tiện khi giảng viên hỏi soi kỹ chi tiết chứng từ). Nhấn `ESC` hoặc click nền ngoài để đóng |
| **`N`** | Ẩn / hiện **ghi chú lời thoại & mốc thời gian** cho từng slide |
| **`E`** (hoặc di chuột góc trên trái) | Bật chế độ **chỉnh sửa chữ trực tiếp** trên trình duyệt; nhấn **`Ctrl + S`** để tải về file HTML đã cập nhật |

---

## 2. Phân công thuyết trình 10 phút (12 Slide)

| Slide | Nội dung chính | Người trình bày | Thời lượng | Mốc thời gian | Câu chuyển giao gợi ý |
| :---: | :--- | :--- | :---: | :---: | :--- |
| **01** | Trang bìa, đề tài & mục tiêu | **Nguyễn Thành Khang** | `30s` | `0:00 – 0:30` | Vào thẳng bài toán vận hành |
| **02** | Bối cảnh, 4 nỗi đau & phạm vi 5 phân hệ | **Nguyễn Thành Khang** | `50s` | `0:30 – 1:20` | *"Mời Khánh Duy trình bày kiến trúc liên thông..."* |
| **03** | Kiến trúc tổng thể & 5 cầu nối tích hợp | **Hà Phan Khánh Duy** | `50s` | `1:20 – 2:10` | *"Mời Trọng Định bắt đầu từ đầu vào Mua hàng..."* |
| **04** | Phân hệ Mua hàng (`PO`, Backorder, `3-Way`) | **Đào Trọng Định** | `50s` | `2:10 – 3:00` | *"Hàng về kho sẽ đi qua kiểm soát FEFO — mời Kiên..."* |
| **05** | Phân hệ Kho bãi (Lô/HSD `FEFO`, `WH/Xa-Date`, `Scrap`) | **Nguyễn Trung Kiên** | `60s` | `3:00 – 4:00` | *"Từ kho chuẩn FEFO, mời Khôi trình bày đầu ra Bán hàng..."* |
| **06** | Bán hàng & Website `/shop` (18 SKU, `RUNG10`) | **Đinh Vũ Minh Khôi** | `50s` | `4:00 – 4:50` | *"Khách đến website còn được AI hỗ trợ — mời Khang..."* |
| **07** | CRM & Trợ lý AI LiveChat Tư vấn Da | **Nguyễn Thành Khang** | `55s` | `4:50 – 5:45` | *"Toàn bộ giao dịch đổ về Kế toán — mời Định..."* |
| **08** | Tài chính Kế toán (`TT200`, `AR/AP`, `P&L`) | **Đào Trọng Định** | `45s` | `5:45 – 6:30` | *"Tiếp theo mời Duy trình bày mở rộng BI, ML & An ninh..."* |
| **09** | Web BI Dashboard (6 tab) & Power BI (24 DAX) | **Hà Phan Khánh Duy** | `50s` | `6:30 – 7:20` | Chuyển thẳng sang ML Engine |
| **10** | Mô-đun Học máy (`TF-IDF` + `Ridge/ROP`) | **Hà Phan Khánh Duy** | `50s` | `7:20 – 8:10` | Chuyển sang triển khai & bảo mật |
| **11** | Cloud SaaS, Agile 4 Sprint, RBAC & Backup | **Hà Phan Khánh Duy** | `55s` | `8:10 – 9:05` | Chuyển sang tổng kết |
| **12** | Kết luận, CSF, Phân công & chuyển Demo | **Hà Phan Khánh Duy** | `55s` | `9:05 – 10:00` | Mời thầy/cả lớp vào Demo trực tiếp |

> **Lưu ý nhịp độ:** Tốc độ nói khoảng ~140 từ/phút, nhấn mạnh vào **số liệu thật trên Odoo** và chỉ tay vào điểm tích hợp giữa các phân hệ. Không đọc nguyên văn chữ trên slide.

---

## 3. Checklist "Số liệu & Chứng từ phải nắm" theo từng thành viên

### 3.1. Hà Phan Khánh Duy (`24520370`) — Trưởng nhóm · Kiến trúc, BI/ML, Cloud & An ninh
- **File cần xem lại:** [`bi_dashboard/odoo_connector.py`](../bi_dashboard/odoo_connector.py), [`bi_dashboard/app.py`](../bi_dashboard/app.py), [`bi_dashboard/ml_engine.py`](../bi_dashboard/ml_engine.py), [`bi_dashboard/powerbi/DAX_Measures_RungBeauty.dax`](../bi_dashboard/powerbi/DAX_Measures_RungBeauty.dax).
- **Con số phải nhớ:**
  - Odoo Online `20.0+e` không mở cổng PostgreSQL → đồng bộ Live qua **Python XML-RPC API** (`/xmlrpc/2/common`, `/xmlrpc/2/object`).
  - **08 bảng chuẩn hóa**, **06 tab Web BI** (Streamlit + Plotly), **Star Schema 5 quan hệ 1–nhiều**, **24 DAX measures**.
  - ML Engine: `TF-IDF (1–2 gram) + Cosine Similarity` ưu tiên lô `WH/Xa-Date` / `< 180 ngày`; `Ridge Regression + ROP` dự báo 45 ngày có biến mùa vụ cuối tuần/Mega Sale, tự gắn cờ *"Ưu tiên xả lô cũ (FEFO)"* cho `SR-B5-LAROCHE-30ML` và xuất `rungbeauty_rfq_proposal.xlsx`.
  - **Bảo mật & Backup:** 5 tài khoản RBAC tách bạch nhiệm vụ (SoD), mật khẩu `≥ 10` ký tự đổi `90 ngày`, bật **2FA (TOTP)** cho Admin/Kế toán, Audit Trail trên *Chatter*, `Lock Date`, Cloud backup hằng ngày (**`RPO ≤ 24h`, `RTO ≤ 4h`**).
  - **Lộ trình Agile/Scrum:** 8 tuần / 4 Sprint. Hạ tầng cửa hàng tối thiểu: 3–4 laptop, 1 máy in nhiệt A6, 1 máy quét mã vạch 2D.

### 3.2. Đinh Vũ Minh Khôi (`24520857`) — Bán hàng & Website eCommerce
- **File cần xem lại:** [`bpmn/02_BPMN_BanHang_Sales_RungBeauty.svg`](../bpmn/02_BPMN_BanHang_Sales_RungBeauty.svg), `docs/images/3_4_1_website_shop.png`, `docs/images/3_4_2_so_website.png`.
- **Chứng từ & cấu hình phải nhớ:**
  - Gian hàng `https://edu-rungbeauty.odoo.com/shop` & `/chinh-sach`: **18/18 SKU** ảnh studio đồng bộ, **6 danh mục** Chăm sóc da, Wishlist, Compare, lọc loại da.
  - Khuyến mãi: mã **`RUNG10`** (giảm 10% đơn `≥ 500.000 ₫`); vận chuyển tiêu chuẩn `30k` (freeship `≥ 1.000.000 ₫`), hỏa tốc `50k`.
  - Chống Overselling: chặn đặt khi *Out-of-Stock*; xác nhận SO tự sinh `WH/OUT` giữ chỗ lô FEFO.
  - **03 đơn bán đã xác nhận:** `S00001` (`5.225.000 ₫` — bán trực tiếp), `S00002` (`973.500 ₫` — Website áp `RUNG10`), `S00003` (`1.463.000 ₫` — chốt từ CRM Trần Thảo Vy).
  - Odoo Fields chính: `product.public.category`, `product.template`, `delivery.carrier`, `loyalty.program`, `sale.order` (`website_id`, `opportunity_id`).

### 3.3. Nguyễn Trung Kiên (`24520886`) — Quản lý Kho & FEFO
- **File cần xem lại:** [`bpmn/03_BPMN_QuanLyKho_GopChung_RungBeauty.svg`](../bpmn/03_BPMN_QuanLyKho_GopChung_RungBeauty.svg), [`bpmn/03A_BPMN_QuanLyKho_NhapKho_RungBeauty.svg`](../bpmn/03A_BPMN_QuanLyKho_NhapKho_RungBeauty.svg), [`bpmn/03B_BPMN_QuanLyKho_XuatKhoFEFO_RungBeauty.svg`](../bpmn/03B_BPMN_QuanLyKho_XuatKhoFEFO_RungBeauty.svg).
- **Chứng từ & cấu hình phải nhớ:**
  - 100% 18 SKU bật **`Tracking: By Lots`**; nhóm *Mỹ phẩm* bật **`Removal Strategy = FEFO`** (First Expired, First Out).
  - **2 vị trí kho nội bộ:** `WH/Stock` (hàng chuẩn) và `WH/Xa-Date` (lô cận hạn).
  - Điều chuyển xả date đã demo: **`WH/INT/00001`** (`2` SP, lô `LOT-B5-202608`).
  - Xuất hủy hàng lỗi (Scrap) đã demo: **`SP/00002`** (`1` chai vỡ, lô `LOT-B5-202608`) → Quản lý duyệt → trừ tồn đích danh theo lô & tự hạch toán tổn thất **`TK 811 / TK 156`**.
  - Odoo Fields chính: `product.category (removal_strategy_id)`, `stock.location`, `stock.lot (expiration_date)`, `stock.quant (quantity, reserved_quantity)`.

### 3.4. Đào Trọng Định (`24520304`) — Mua hàng & Tài chính Kế toán
- **File cần xem lại:** [`bpmn/04_BPMN_MuaHang_Purchase_RungBeauty.svg`](../bpmn/04_BPMN_MuaHang_Purchase_RungBeauty.svg), [`bpmn/05_BPMN_KeToan_Accounting_RungBeauty.svg`](../bpmn/05_BPMN_KeToan_Accounting_RungBeauty.svg).
- **Chứng từ & cấu hình phải nhớ:**
  - **02 NCC:** `L'Oréal Việt Nam` & `Bioderma VN`.
  - **Đơn mua `P00001`:** `16.830.000 ₫` → nhận đủ `WH/IN/00001` → `BILL/2026/11/0001` (đã thanh toán `PAY00002`).
  - **Đơn mua `P00002` (Backorder):** `15.004.000 ₫` → nhận thiếu `19/22` (`WH/IN/00003`, lô `LOT-B5-202901`) → tự tách **`WH/IN/00004`** chờ `3` SP.
  - Kiểm soát đầu vào: *On received quantities* + **3-Way Matching** (`PO – WH/IN – Vendor Bill`).
  - **Kế toán Thông tư 200 & định giá kho Automated:** Doanh thu `TK 511`, Giá vốn `TK 632`, Tồn kho `TK 156`, Tổn thất hủy hàng `TK 811`, Công nợ `TK 131 / 331`.
  - **04 chứng từ đã vào sổ:** `INV/2026/00001` (`4.180.000 ₫` — đã thu `PAY00001`), `INV/2026/00002` (`973.500 ₫` — đã thu `PAY00003`), `INV/2026/00003` (`1.463.000 ₫` — **Trần Thảo Vy, giữ mở `not_paid` để demo *Aged Receivable***), `BILL/2026/11/0001` (`16.830.000 ₫`).
  - Kiểm soát khóa sổ kỳ kế toán (**`Lock Date`**) chống chỉnh sửa ngược kỳ.

### 3.5. Nguyễn Thành Khang (`24520761`) — CRM, AI LiveChat Agent & Tổng hợp
- **File cần xem lại:** [`bpmn/01_BPMN_CRM_RungBeauty.svg`](../bpmn/01_BPMN_CRM_RungBeauty.svg), [`ai_agent/System_Prompt_LiveChat_AI_Agent.md`](../ai_agent/System_Prompt_LiveChat_AI_Agent.md), [`ai_agent/RungBeauty_AI_Knowledge_Base.txt`](../ai_agent/RungBeauty_AI_Knowledge_Base.txt).
- **Cấu hình & kịch bản phải nhớ:**
  - Nâng cấp từ chatbot kịch bản 7 bước lên **Rừng Beauty AI Tư vấn Da (`ai.agent` ID 7)** trên kênh `Rừng Beauty Support` (`im_livechat.channel` ID 1, URL `'/'`). Đã gỡ bot cũ khỏi đường dẫn `'/'` để không xung đột.
  - Chống hallucination bằng Knowledge Base 18 SKU (giá sau VAT, loại da, gợi ý routine, chính sách FEFO/đổi trả) + 2 kỹ năng gốc Odoo 20.0: **`Search Database`** và **`Create Lead (Livechat)`**.
  - **CRM Pipeline 4 giai đoạn:** `New → Qualified → Proposition → Won` với **05 Opportunity** thực tế.
  - Chuỗi chuyển đổi đã demo: Opportunity #1 (Trần Thảo Vy) → `New Quotation` → `S00003` (`1.463.000 ₫`) → tự cập nhật `Won`.

---

## 4. Kịch bản Demo trực tiếp (~6 phút · 3 chặng)

### Chuẩn bị sẵn 4 tab trước giờ báo cáo (trình duyệt zoom `100%–110%`, tắt thông báo Windows)
1. **Tab 1:** `https://edu-rungbeauty.odoo.com/shop` (Website eCommerce)
2. **Tab 2:** `https://edu-rungbeauty.odoo.com/odoo/crm` (CRM Pipeline)
3. **Tab 3:** `https://edu-rungbeauty.odoo.com/odoo` (Odoo Backend — mở sẵn Purchase / Inventory / Sales / Accounting)
4. **Tab 4:** `http://localhost:8501` (Streamlit Web BI Dashboard — chạy bằng `streamlit run app.py` trong `bi_dashboard/`)
5. **Tab phụ / VS Code:** `bi_dashboard/powerbi/DAX_Measures_RungBeauty.dax`

### Luồng trình diễn
- **Chặng 1 (~1.5 phút — Khôi & Khang):** Lướt `/shop` (18 SKU, 6 danh mục) → Mở LiveChat hỏi *"Mình da dầu mụn nhạy cảm, ngân sách dưới 1 triệu, tư vấn giúp routine"* → Gửi Họ tên + SĐT → Chuyển Tab CRM bấm `F5` chứng minh Lead tự đổ về Pipeline.
- **Chặng 2 (~2.5 phút — Định & Kiên):** Mở `P00002` (chỉ Smart Button `WH/IN` Backorder & 3-Way Matching trên `BILL/2026/11/0001`) → Mở *Inventory / Lots & Serial Numbers* (chỉ `Expiration Date`, `WH/Stock` vs `WH/Xa-Date`, phiếu Scrap `SP/00002`) → Mở `S00002` / `S00003` (chỉ `WH/OUT` giữ chỗ lô FEFO) → Mở *Accounting* (`Aged Receivable` & `P&L`).
- **Chặng 3 (~2 phút — Duy):** Mở Web BI (`localhost:8501`) → lướt Tab 1 Tổng quan, Tab 3 Kho FEFO, Tab 6 ML (chạy thử gợi ý routine **TF-IDF ưu tiên FEFO** + biểu đồ dự báo **Ridge 45 ngày** + nút tải RFQ Excel) → mở nhanh file `DAX_Measures_RungBeauty.dax` minh chứng 24 công thức DAX.

> **Dự phòng khi phòng học mất mạng / Odoo chậm:** Click trực tiếp các sơ đồ BPMN và ảnh chụp đã nhúng ngay trong `slides/index.html` để phóng to toàn màn hình. Riêng Web BI vẫn chạy mượt bằng snapshot dữ liệu mẫu trong `bi_dashboard/data/` mà **không cần mạng Internet hay tài khoản Odoo**.

---

## 5. Ngân hàng 12 câu hỏi phản biện (Q&A) & gợi ý trả lời nhanh

| # | Câu hỏi dự kiến từ Giảng viên | Người trả lời chính | Ý trả lời cốt lõi (ngắn gọn, bám số liệu) |
| :---: | :--- | :---: | :--- |
| 1 | **Tại sao chọn Odoo Online (Cloud SaaS) thay vì On-premise hay Hybrid?** | Duy | Cửa hàng nhỏ–vừa chưa có đội IT 24/7; SaaS chi phí khởi tạo thấp, triển khai nhanh (4–8 tuần), truy cập mọi nơi và Odoo tự vá lỗi/sao lưu hằng ngày (`RPO ≤ 24h`, `RTO ≤ 4h`). Nhược điểm là hạn chế sửa sâu source code — nhóm giải quyết phần phân tích bằng cầu nối XML-RPC bên ngoài. |
| 2 | **3-Way Matching ngăn thất thoát ở bước nào?** | Định | Bật chính sách *On received quantities* nên hệ thống chỉ cho lập & Post *Vendor Bill* đúng theo số lượng thực nhận trên `WH/IN` khớp với `PO`. Nếu NCC giao thiếu (như `P00002` nhận `19/22`), kế toán không bị trả nhầm tiền cho 3 sản phẩm chưa nhận. |
| 3 | **Giao thiếu hàng thì kho xử lý sao? Có mất dấu không?** | Định / Kiên | Validate đúng `19` sản phẩm đạt chuẩn ở `WH/IN/00003` và chọn tạo **Backorder** → Odoo tự sinh `WH/IN/00004` chờ `3` sản phẩm còn lại, liên kết trực tiếp về cùng `PO` gốc `P00002`. |
| 4 | **Nếu hàng đã nhập rồi nhưng phát hiện vỡ/hỏng thì hạch toán thế nào?** | Kiên / Định | Lập phiếu **Scrap** (`SP/00002`) gắn đích danh mã lô (`LOT-B5-202608`), Quản lý duyệt mới được trừ tồn và chuyển về vị trí *Scrap*. Nhờ định giá kho *Automated*, Odoo tự động ghi nhận bút toán tổn thất `Nợ TK 811 / Có TK 156`. |
| 5 | **FEFO khác gì FIFO? Vì sao mỹ phẩm bắt buộc dùng FEFO?** | Kiên | FIFO xuất theo *ngày nhập trước*, còn FEFO xuất theo *hạn sử dụng hết trước*. Trong thực tế nhà cung cấp vẫn có thể giao lô sau nhưng cận date hơn lô cũ — dùng FIFO sẽ bị tồn đọng hàng hết hạn. |
| 6 | **Tại sao cần tách riêng kho `WH/Xa-Date`?** | Kiên | Để tách bạch hàng chuẩn (`WH/Stock`) và lô cận hạn (`< 6 tháng`), tránh nhân viên nhặt nhầm hàng cận date cho đơn nguyên giá và giúp BI/ML tự động ưu tiên đẩy xả lô cũ trong gợi ý routine, hạn chế nhập dư. |
| 7 | **Website bán hàng có bán lố tồn kho (Overselling) được không?** | Khôi | Không — website cấu hình chặn đặt khi *Out-of-Stock*, đồng thời ngay khi xác nhận đơn `SO`, `stock.quant` khóa giữ chỗ (`reserved_quantity`) theo thời gian thực trên đúng mã lô FEFO. |
| 8 | **Làm sao đảm bảo AI LiveChat không bịa giá hoặc tư vấn sai sản phẩm?** | Khang | Nhóm gắn Knowledge Base chuẩn 18 SKU (`RungBeauty_AI_Knowledge_Base.txt`) kèm System Prompt cấm bịa đặt, kết hợp kỹ năng gốc **`Search Database`** để AI đọc trực tiếp giá/tên thật từ Odoo. Khi ngoài phạm vi (chính sách đặc biệt, khiếu nại), AI chuyển tiếp sang nhân viên CSKH. |
| 9 | **Vì sao không nối thẳng Power BI / Streamlit vào PostgreSQL của Odoo?** | Duy | Odoo Online (SaaS) đóng cổng PostgreSQL để bảo mật hạ tầng đa khách hàng. Nhóm sử dụng giao diện chính thống **XML-RPC API** (`/xmlrpc/2/object`) xác thực bằng API Key để trích xuất và chuẩn hóa 8 bảng dữ liệu. |
| 10 | **Dữ liệu bán hàng đồ án còn ít (03–04 đơn) thì mô hình ML Ridge Regression có tin cậy không?** | Duy | Nhóm nêu rõ giới hạn này trong báo cáo: hiện mô-đun đóng vai trò **kiến trúc mẫu sẵn sàng vận hành**, có tách bạch minh bạch giữa *"Dữ liệu bán thực tế"* và *"Mức cơ sở"* cho SKU chưa phát sinh đơn. Khi lên production có dữ liệu nhiều quý, mô hình sẽ được huấn luyện lại (kết hợp Collaborative Filtering). |
| 11 | **Khóa sổ kế toán (`Lock Date`) và Audit Trail giúp ích gì cho kiểm soát nội bộ?** | Định / Duy | Mọi chỉnh sửa trên `PO`, `SO`, `WH/IN`, `WH/OUT`, `Invoice`, `Scrap` đều tự lưu vết trên **Chatter** (ai sửa, giá trị cũ/mới, thời gian). Kết hợp `Lock Date` sau mỗi kỳ chốt sổ giúp ngăn sửa ngược chứng từ quá khứ làm lệch P&L. |
| 12 | **Nếu mất Internet hoặc nhân viên thao tác sai thì dự phòng ra sao?** | Duy | Về mạng: duy trì đường truyền 4G/5G dự phòng. Về dữ liệu: Cloud Odoo sao lưu hằng ngày (`RPO ≤ 24h`, `RTO ≤ 4h`), kèm chủ shop xuất backup tồn kho/công nợ Excel hằng tuần lên Google Drive doanh nghiệp. |
