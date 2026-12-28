# Phân tích tác động của khoảng cách chỉ số Elo và lợi thế sân nhà tại 7 giải VĐQG châu Âu (2012-2026)

Đồ án cuối kỳ học phần MTH10605 - Python cho Khoa học Dữ liệu (Nhóm 30, lớp 25KDL1).

**Mục lục**

1. [Câu hỏi phân tích](#cau-hoi-phan-tich)
2. [Nguồn dữ liệu](#nguon-du-lieu)
3. [Cách chạy](#cach-chay)
4. [Cấu trúc thư mục](#cau-truc-thu-muc)
5. [Danh sách lớp](#danh-sach-lop)
6. [Quyết định làm sạch dữ liệu](#quyet-dinh-lam-sach-du-lieu)
7. [Kết quả chính](#ket-qua-chinh)
8. [Môi trường](#moi-truong)

---

## Cau hoi phan tich

Trong các trận đấu thuộc 7 giải vô địch quốc gia hạng cao nhất châu Âu (Anh, Tây Ban Nha, Ý, Đức, Pháp, Hà Lan, Bồ Đào Nha) giai đoạn 2012/13-2025/26, tỷ lệ giữ sạch lưới của đội cửa dưới giảm như thế nào theo từng mức chênh lệch điểm Elo, và việc thi đấu trên sân nhà giúp đội cửa dưới tăng thêm bao nhiêu điểm phần trăm tỷ lệ thắng so với khi đá sân khách?

## Nguon du lieu

Hợp nhất hai nguồn dữ liệu độc lập (3 tệp CSV thô trong `data/raw/`, chỉ đọc) kèm 1 tệp ánh xạ tên CLB trong `data/external/`:

| Tệp | Nguồn | Mô tả | Giấy phép |
| :--- | :--- | :--- | :--- |
| `data/raw/games.csv` | [Transfermarkt - Football Data from Transfermarkt (Kaggle)](https://www.kaggle.com/datasets/davidcariboo/player-scores) | Kết quả các trận đấu bóng đá (88.958 dòng thô) | CC0: Public Domain (CC0 1.0) |
| `data/raw/competitions.csv` | [Transfermarkt - Football Data from Transfermarkt (Kaggle)](https://www.kaggle.com/datasets/davidcariboo/player-scores) | Thông tin mã giải, tên giải, quốc gia (65 dòng) | CC0: Public Domain (CC0 1.0) |
| `data/raw/EloRatings.csv` | [ClubElo - Club Football Match Data (Kaggle)](https://www.kaggle.com/datasets/adamgbor/club-football-match-data-2000-2025) | Chuỗi thời gian điểm Elo theo CLB và ngày (273.972 dòng) | MIT License |
| `data/external/anh_xa_clb.json` | Nhóm tự tổng hợp | Bảng ánh xạ tên CLB bị lệch giữa Transfermarkt và ClubElo (288 cặp) | Tổng hợp nội bộ dùng cho học tập |

## Cach chay

### 1. Chuẩn bị dữ liệu thô
Ba tệp dữ liệu thô `games.csv`, `competitions.csv`, `EloRatings.csv` đã có sẵn trong `data/raw/` hoặc tải từ link Kaggle ở trên

### 2. Tạo môi trường ảo và cài đặt thư viện
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Chạy toàn bộ quy trình phân tích
```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy riêng từng giai đoạn:
```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 4. Chạy kiểm thử tự động
```powershell
pytest -q
```

## Cau truc thu muc

```text
nhom30_phan_tich_elo/
|-- README.md
|-- PHAN_CONG.md
|-- requirements.txt
|-- cau_hinh.yaml
|-- chay.py
|-- .gitignore
|-- data/
|   |-- raw/                         # Dữ liệu gốc (chỉ đọc): games.csv, competitions.csv, EloRatings.csv
|   |-- external/                    # anh_xa_clb.json (bảng ánh xạ tên CLB)
|   |-- interim/                     # Dữ liệu sạch từng bảng (sinh từ code)
|   `-- processed/                   # du_lieu_sach.csv đã ghép Elo (sinh từ code)
|-- src/
|   `-- phan_tich_elo/
|       |-- __init__.py              # Xuất 6 hàm công khai vỏ mỏng
|       |-- cau_hinh.py              # Đọc và kiểm tra cau_hinh.yaml
|       |-- lop_co_so.py             # Cây ngoại lệ riêng và lớp trừu tượng NguonDuLieu(ABC)
|       |-- nap.py                   # Các lớp nạp CSV/JSON và hàm nap_du_lieu
|       |-- lam_sach.py              # Lớp làm sạch và 2 hàm lam_sach, thong_ke_lam_sach
|       |-- phan_tich.py             # Lớp ghép Elo, tạo đặc trưng và thống kê mô tả
|       `-- bieu_do.py               # Lớp vẽ 6 biểu đồ PNG (>= 150 dpi) và hàm ve_bieu_do
|-- tests/
|   |-- du_lieu_mau/                 # Tệp mẫu nhỏ (< 100 KB) chạy ngoại tuyến
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                        # 6 biểu đồ kết quả PNG (>= 150 dpi)
|   |-- bang/                        # 3 bảng tổng hợp CSV
|   |-- tom_tat.json                 # Số liệu tổng hợp chuẩn UTF-8
|   `-- nhat_ky.log                  # Nhật ký chạy bằng logging
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Tên lớp | Tệp chứa | Trách nhiệm |
| :--- | :--- | :--- |
| `LoiDuLieu` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ cha cho toàn bộ lỗi dữ liệu của dự án. |
| `LoiCauHinh` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ khi tệp `cau_hinh.yaml` thiếu khóa hoặc sai giá trị. |
| `LoiTepKhongTonTai` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ khi đường dẫn tệp dữ liệu đầu vào không tồn tại. |
| `LoiThieuCot` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ khi bảng dữ liệu thiếu ít nhất một cột bắt buộc. |
| `LoiBangRong` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ khi bảng rỗng hoặc cột bắt buộc toàn giá trị thiếu. |
| `LoiGhepBang` | `src/phan_tich_elo/lop_co_so.py` | Ngoại lệ khi tỷ lệ khớp Elo sau ghép thấp hơn ngưỡng cấu hình. |
| `NguonDuLieu` | `src/phan_tich_elo/lop_co_so.py` | Lớp trừu tượng (ABC) định nghĩa giao diện đọc và kiểm tra cho mọi nguồn dữ liệu. |
| `CauHinh` | `src/phan_tich_elo/cau_hinh.py` | Đọc, kiểm tra tính hợp lệ và cung cấp tham số từ `cau_hinh.yaml`. |
| `NguonCSV` | `src/phan_tich_elo/nap.py` | Lớp trung gian kế thừa `NguonDuLieu` để đọc tệp CSV và kiểm tra cột bắt buộc. |
| `NapTranDau` | `src/phan_tich_elo/nap.py` | Lớp con nạp bảng trận đấu `games.csv` theo lược đồ cột bắt buộc. |
| `NapGiaiDau` | `src/phan_tich_elo/nap.py` | Lớp con nạp bảng thông tin giải đấu `competitions.csv`. |
| `NapElo` | `src/phan_tich_elo/nap.py` | Lớp con nạp chuỗi thời gian điểm Elo `EloRatings.csv`. |
| `NapAnhXaJson` | `src/phan_tich_elo/nap.py` | Lớp con kế thừa `NguonDuLieu` nạp tệp ánh xạ tên CLB dạng JSON thành bảng tra cứu. |
| `LoiBangRong` | `src/phan_tich_elo/lam_sach.py` | Ngoại lệ báo bảng đầu vào rỗng trong khâu làm sạch dữ liệu. |
| `LoiThieuCot` | `src/phan_tich_elo/lam_sach.py` | Ngoại lệ báo thiếu cột bắt buộc hoặc cột toàn thiếu trong khâu làm sạch. |
| `BoLamSachDuLieu` | `src/phan_tich_elo/lam_sach.py` | Lọc phạm vi 7 giải, chuẩn hóa tên CLB, xử lý thiếu/trùng/kiểu sai và thống kê làm sạch. |
| `BoPhanTichElo` | `src/phan_tich_elo/phan_tich.py` | Ghép tên giải và điểm Elo theo ngày (`merge_asof`), tạo đặc trưng đội cửa dưới và tính thống kê mô tả. |
| `BoVeBieuDo` | `src/phan_tich_elo/bieu_do.py` | Dựng và xuất 6 biểu đồ trực quan hóa PNG (>= 150 dpi) từ bảng kết quả. |

## Quyet dinh lam sach du lieu

Số liệu đối chiếu từ `thong_ke_lam_sach`, `lam_sach.py`, `phan_tich.py` và `ket_qua/nhat_ky.log` (`games.csv`: 88.958 dòng thô, sau khi lọc 7 giải giai đoạn 2012-2026 còn 33.603 trận, sau khi ghép Elo và tạo đặc trưng còn 33.423 trận hợp lệ):

| Khuyết tật gặp phải | Cách xử lý | Lý do |
| :--- | :--- | :--- |
| Giá trị thiếu và bản ghi ngoài phạm vi (81.774 ô thiếu; loại 55.355 trận ngoài phạm vi) | Chuẩn hóa chuỗi rỗng, "nan", "N/A" thành NaN; lọc đúng 7 giải (GB1, ES1, IT1, L1, FR1, NL1, PO1); loại trận thiếu cột bắt buộc, tỷ số âm hoặc không nguyên, hai đội bị trùng mã (`home_club_id == away_club_id`), và điểm Elo <= 0. | Tự điền tỷ số hay ngày thi đấu bằng giá trị khác sẽ làm sai lệch kết quả thắng/thua và giữ sạch lưới; nếu không lọc giải sẽ bị lẫn các trận cúp và giải ngoài phạm vi đề tài. |
| Bản ghi trùng (0 dòng trùng hoàn toàn trong `games.csv` thô) | Gọi `drop_duplicates` chung, sau đó khử trùng theo `game_id` (`keep="first"`), `competition_id` (`keep="first"`) và `(club, date)` (`keep="last"`). | Tránh đếm 1 trận đấu 2 lần và tránh xung đột nhiều mốc Elo cùng ngày của một CLB khi ghép bảng. |
| Kiểu dữ liệu sai (1 cột ngày ở dạng chuỗi trong `games.csv` và 1 cột trong `EloRatings.csv`) | Ép cột date sang datetime64 bằng `pd.to_datetime(..., errors="coerce")`, ép bàn thắng sang int64 và điểm elo sang kiểu số (`pd.to_numeric`). | Bắt buộc để sắp xếp đúng thứ tự thời gian trước khi ghép Elo và tính toán chính xác. |
| Danh mục tên CLB chưa chuẩn hóa (2 biến thể chữ được gộp trong `games.csv` theo `thong_ke_lam_sach`; ánh xạ 288 cặp tên CLB giữa hai nguồn) | Bỏ dấu Unicode, viết thường, loại tiền/hậu tố (FC, CF, SC, Football Club...) kết hợp bảng ánh xạ `data/external/anh_xa_clb.json`. | Không dùng ánh xạ thì tỷ lệ khớp Elo giữa Transfermarkt và ClubElo chỉ đạt 11,07%, không đủ điều kiện phân tích; sau khi chuẩn hóa và ánh xạ, tỷ lệ khớp đạt 99,48%. |
| Lệch mốc ngày Elo và trận hai đội bằng điểm Elo (loại 180 trận trong khâu phân tích) | Sắp xếp tăng dần theo ngày và ghép Elo 2 lượt (đội nhà, đội khách) bằng `pd.merge_asof(..., direction="backward")` lấy mốc Elo gần nhất trước hoặc trong ngày thi đấu; loại trận thiếu Elo hoặc `elo_chu_nha == elo_doi_khach`; kiểm tra ngưỡng khớp tối thiểu 85%. | Dùng `direction="backward"` đảm bảo không lấy nhầm điểm Elo tương lai sau khi trận đã đá; loại trận bằng điểm Elo vì không xác định được đội cửa dưới. |

## Ket qua chinh

Toàn bộ số liệu trùng khớp với tệp `ket_qua/tom_tat.json` được sinh ra khi chạy `python chay.py --giai-doan tat-ca` (33.423 trận đấu hợp lệ, tỷ lệ khớp Elo 99,48%):

- **Tác động của chênh lệch Elo đến tỷ lệ giữ sạch lưới:** Giảm đều qua cả 6 mức từ 25,76% (nhóm 0-50) xuống còn 6,29% (nhóm >300), mức giảm tổng cộng là **19,47 điểm phần trăm** (giảm hơn 4 lần). Số bàn thua trung bình tăng từ 1,36 lên 2,63 bàn/trận.
- **Tác động của lợi thế sân nhà đến tỷ lệ thắng:** Đội cửa dưới thắng 29,94% khi đá sân nhà so với 17,33% khi đá sân khách, tăng thêm **12,61 điểm phần trăm**. Mức tăng này xuất hiện ở mọi nhóm Elo nhưng giảm dần khi chênh lệch sức mạnh lớn (từ 16,11 điểm phần trăm ở nhóm 0-50 xuống còn 7,40 điểm phần trăm ở nhóm >300).
- **Giải đấu có lợi thế sân nhà cao nhất cho đội cửa dưới:** La Liga (`laliga`).

| Nhóm chênh lệch Elo | Số trận | Tỷ lệ giữ sạch lưới (%) | Tỷ lệ thắng (%) | Bàn thua TB | Thắng sân nhà (%) | Thắng sân khách (%) | Lợi thế sân nhà (điểm phần trăm) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0-50 | 9.236 | 25,76 | 33,02 | 1,36 | 41,11 | 25,00 | 16,11 |
| 50-100 | 7.473 | 22,45 | 28,42 | 1,48 | 35,40 | 21,27 | 14,13 |
| 100-150 | 5.401 | 19,01 | 22,98 | 1,66 | 29,07 | 16,79 | 12,28 |
| 150-200 | 3.649 | 14,47 | 17,70 | 1,92 | 22,60 | 12,93 | 9,67 |
| 200-300 | 4.673 | 10,53 | 13,40 | 2,15 | 17,96 | 8,76 | 9,20 |
| >300 | 2.991 | 6,29 | 7,29 | 2,63 | 11,00 | 3,60 | 7,40 |

Các biểu đồ kết quả sinh từ code nằm tại `ket_qua/hinh/`: `01_suy_giam_sach_luoi.png`, `02_loi_the_san_nha_theo_elo.png`, `03_so_sanh_theo_giai_dau.png`, `04_phan_bo_chenh_lech_elo.png`, `05_ban_do_nhiet_giai_elo.png`, `06_ban_thua_trung_binh.png`.

**Hạn chế cần lưu ý**

Giai đoạn 2012-2026 bao gồm mùa dịch COVID-19 (2020/21) đá không khán giả, khi lợi thế sân nhà của đội cửa dưới giảm xuống còn 4,47 điểm phần trăm (so với 14,49 điểm phần trăm mùa 2018/19 và 14,65 điểm phần trăm mùa 2022/23), kéo nhẹ mức trung bình cả giai đoạn.

Điểm ClubElo cập nhật theo kết quả quá khứ nên có độ trễ nhất định ở các vòng đầu mùa và với đội mới thăng hạng; 180 trận bị loại ở bước ghép gồm 174 trận của hai CLB chưa có tên tương ứng trong ClubElo (B SAD, GFC Ajaccio), 1 trận đội mới lên hạng chưa có mốc Elo trước ngày đá và 5 trận hai đội bằng điểm Elo.

Dữ liệu chưa bao gồm các yếu tố bối cảnh như chấn thương, treo giò, mật độ thi đấu cúp châu Âu hay động lực cuối mùa, và kết quả mang tính thống kê mô tả trong phạm vi 7 giải VĐQG châu Âu.

## Moi truong

- Ngôn ngữ: Python 3.14.8 (tương thích Python 3.12 trở lên)
- Hệ điều hành đã chạy thử: Windows 11 (PowerShell, môi trường ảo `.venv`)
- Thư viện chính: pandas, numpy, matplotlib, PyYAML, pytest (phiên bản ghim cụ thể trong `requirements.txt`)
- Tính tái lập: seed = 20262, thời gian chạy toàn bộ quy trình `--giai-doan tat-ca` khoảng 13,3 giây
