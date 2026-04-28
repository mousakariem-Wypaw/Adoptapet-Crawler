# 🐾 AdoptAPet Non-profit Crawler

Hệ thống crawl dữ liệu Non-profit Organizations từ [adoptapet.com](https://www.adoptapet.com/).

## 📁 Cấu trúc dự án

```
adoptapet-crawler/
├── backend/                  # Python + FastAPI
│   ├── main.py               # Entry point
│   ├── requirements.txt
│   ├── routers/
│   │   ├── organizations.py  # CRUD API
│   │   ├── crawler.py        # Crawl control + SSE stream
│   │   ├── locations.py      # US locations API
│   │   └── sheets.py         # Download Excel
│   ├── services/
│   │   ├── sheet_service.py  # Excel read/write (openpyxl)
│   │   └── crawler_service.py# Scraping logic (httpx + bs4)
│   └── data/                 # Auto-created Excel files
│       ├── US_States_Cities_PostalCodes.xlsx
│       └── NonProfit_Organizations.xlsx
│
└── frontend/                 # Next.js 14
    └── src/
        ├── app/
        │   ├── page.tsx          # Dashboard
        │   ├── organizations/    # CRUD table
        │   ├── locations/        # US locations table
        │   └── crawler/          # Crawl control UI
        ├── components/
        │   ├── layout/Sidebar.tsx
        │   └── ui/OrgModal.tsx
        ├── lib/api.ts            # Axios API client
        └── types/index.ts
```

## 🚀 Cài đặt & Chạy

### 1. Backend (Python FastAPI)

```bash
cd backend

# Tạo virtual environment
python -m venv venv
source venv/bin/activate       # macOS/Linux
# venv\Scripts\activate        # Windows

# Cài packages
pip install -r requirements.txt

# Cài Playwright browsers (để crawl JS-heavy pages)
playwright install chromium

# Chạy server
uvicorn main:app --reload --port 8000
```

Backend sẽ chạy tại: http://localhost:8000  
API docs: http://localhost:8000/docs

### 2. Frontend (Next.js)

```bash
cd frontend

# Cài packages
npm install

# Chạy dev server
npm run dev
```

Frontend sẽ chạy tại: http://localhost:3000

---

## 📊 Các file Excel

| File | Mô tả |
|------|-------|
| `US_States_Cities_PostalCodes.xlsx` | 50 states, cities, postal codes với tọa độ |
| `NonProfit_Organizations.xlsx` | Dữ liệu crawl được từ adoptapet.com |

### Cột Organizations sheet:
- ID, Name, **Email**, Phone, Website, Contact Person
- Address, City, State, Postal Code, Country
- Pet Types, Organization Type, Description
- Facebook, Instagram, Twitter
- Source URL, Crawled At, Status, Notes

---

## 🕷️ Cách crawl hoạt động

1. **Chọn State** → Tự động lấy danh sách Postal Codes
2. **Cấu hình** radius, delay, max postal codes
3. **Start Crawl** → Backend:
   - Gọi `https://www.adoptapet.com/shelter-search?postalCode={zip}&radius={r}&page=1`
   - Parse HTML tìm links tổ chức
   - Vào từng trang chi tiết, extract: name, email, phone, website, address...
   - Stream kết quả về FE qua SSE (real-time)
   - Lưu vào Excel (bỏ qua duplicate)
4. **Xem kết quả** trực tiếp trong bảng, download Excel

---

## 🔧 API Endpoints

### Organizations
```
GET    /api/organizations/           # List (filter, search, paginate)
GET    /api/organizations/{id}       # Get one
POST   /api/organizations/           # Create
PUT    /api/organizations/{id}       # Update
DELETE /api/organizations/{id}       # Delete
```

### Crawler
```
GET    /api/crawler/status           # Current status
POST   /api/crawler/start-stream     # Start + SSE stream
POST   /api/crawler/stop             # Stop crawl
POST   /api/crawler/quick-start      # Background crawl
```

### Locations
```
GET    /api/locations/states         # All US states
GET    /api/locations/postal-codes?state=CA
GET    /api/locations/all            # Paginated locations
```

### Sheets
```
GET    /api/sheets/stats             # Overview stats
GET    /api/sheets/download/organizations
GET    /api/sheets/download/locations
```

---

## ⚠️ Lưu ý

- **Delay**: Đặt ≥ 1.5 giây để tránh bị block
- **Email bắt buộc**: Bật "Only save orgs with email" để lọc sẵn
- **Duplicate**: Hệ thống tự động skip nếu email/name đã tồn tại
- **Playwright**: Nếu adoptapet.com dùng JS rendering, cần `playwright install`
- Crawl nhiều postal codes sẽ mất nhiều thời gian — khuyến nghị chạy overnight

---

## 🛠️ Troubleshooting

| Vấn đề | Giải pháp |
|--------|-----------|
| CORS error | Đảm bảo backend chạy port 8000 |
| Không crawl được | Site có thể dùng JS → thử Playwright mode |
| Excel bị lock | Đóng file Excel đang mở trước khi crawl |
| Không có kết quả | Thử postal code khác hoặc tăng radius |
