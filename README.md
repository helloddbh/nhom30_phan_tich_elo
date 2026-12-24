# Phan tich tac dong cua khoang cach chi so Elo va loi the san nha tai 7 giai VDQG chau Au (2012-2026)

Do an cuoi ky hoc phan **MTH10605 — Python cho Khoa hoc Du lieu** (Nhom 30, lop 25KDL1).

## Cau hoi phan tich

Trong cac tran dau thuoc 7 giai vo dich quoc gia hang cao nhat chau Au (Anh, Tay Ban Nha, Y, Duc, Phap, Ha Lan, Bo Dao Nha) giai doan 2012/13–2025/26, ty le giu sach luoi cua doi cua duoi giam nhu the nao theo tung muc chenh lech diem Elo, va viec thi dau tren san nha giup doi cua duoi tang them bao nhieu diem phan tram ty le thang so voi khi da san khach?

## Nguon du lieu

Du an hop nhat hai nguon du lieu doc lap (3 tep CSV tho trong `data/raw/`, chi doc) kem 1 tep anh xa ten CLB trong `data/external/`:

| Tep | Nguon | Mo ta | Giay phep |
| :--- | :--- | :--- | :--- |
| `data/raw/games.csv` | Transfermarkt (Kaggle — Football Data from Transfermarkt) | Ket qua cac tran dau bong da (88.958 dong tho) | CC0 / Cong khai cho hoc tap |
| `data/raw/competitions.csv` | Transfermarkt (Kaggle — Football Data from Transfermarkt) | Thong tin ma giai, ten giai, quoc gia (65 dong) | CC0 / Cong khai cho hoc tap |
| `data/raw/EloRatings.csv` | ClubElo (Kaggle — Club Football Match Data / ClubElo) | Chuoi thoi gian diem suc manh Elo theo CLB va ngay (273.972 dong) | Cong khai cho muc dich hoc tap |
| `data/external/anh_xa_clb.json` | Nhom 30 tong hop tu khao sat du lieu | Bang anh xa ten CLB lech giua Transfermarkt va ClubElo | Noi bo do an |

*(Luu y: Dien duong dan URL tai bo du lieu Kaggle cu the cua nhom vao day neu can bo sung them.)*

## Cach chay

### 1. Chuan bi du lieu tho
Tai 3 tep `games.csv`, `competitions.csv`, `EloRatings.csv` tu cac nguon o muc tren (hoac lay tu goi nop `data/raw/`) va dat dung ten vao thu muc `data/raw/`.

### 2. Tao moi truong ao va cai dat thu vien
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Chay toan bo quy trinh phan tich
```powershell
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Hoac chay rieng tung giai doan:
```powershell
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

### 4. Chay kiem thu tu dong (khong can mang va khong can tep trong `data/`)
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
|   |-- raw/                         # Du lieu goc (CHI DOC): games.csv, competitions.csv, EloRatings.csv
|   |-- external/                    # anh_xa_clb.json (bang anh xa ten CLB)
|   |-- interim/                     # Du lieu sach tung bang (sinh tu ma)
|   `-- processed/                   # du_lieu_sach.csv da ghep Elo (sinh tu ma)
|-- src/
|   `-- phan_tich_elo/
|       |-- __init__.py              # Xuat 6 ham cong khai vo mong
|       |-- cau_hinh.py              # Doc va kiem tra cau_hinh.yaml
|       |-- lop_co_so.py             # Cay ngoai le rieng va lop truu tuong NguonDuLieu(ABC)
|       |-- nap.py                   # Cac lop nap CSV va ham nap_du_lieu
|       |-- lam_sach.py              # Lop lam sach va 2 ham lam_sach, thong_ke_lam_sach
|       |-- phan_tich.py             # Lop ghep Elo, tao dac trung va thong ke mo ta
|       `-- bieu_do.py               # Lop ve 6 bieu do PNG (>= 150 dpi) va ham ve_bieu_do
|-- tests/
|   |-- du_lieu_mau/                 # Tep CSV mau nho (< 100 KB) chay offline
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                        # 6 bieu do ket qua .png (>= 150 dpi)
|   |-- bang/                        # 3 bang tong hop .csv
|   |-- tom_tat.json                 # So lieu tong hop chuan UTF-8
|   `-- nhat_ky.log                  # Nhat ky chay bang logging
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md
```

## Danh sach lop

| Ten lop | Tep chua | Trach nhiem trong mot cau |
| :--- | :--- | :--- |
| `LoiDuLieu` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le cha goc cho toan bo loi du lieu cua du an. |
| `LoiCauHinh` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le khi tep `cau_hinh.yaml` thieu khoa hoac sai gia tri. |
| `LoiTepKhongTonTai` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le khi duong dan tep du lieu dau vao khong ton tai. |
| `LoiThieuCot` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le khi bang du lieu thieu it nhat mot cot bat buoc. |
| `LoiBangRong` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le khi bang rong hoac cot bat buoc toan gia tri thieu. |
| `LoiGhepBang` | `src/phan_tich_elo/lop_co_so.py` | Ngoai le khi ty le khop Elo sau ghep thap hon nguong cau hinh. |
| `NguonDuLieu` | `src/phan_tich_elo/lop_co_so.py` | Lop truu tuong (`ABC`) dinh nghia giao dien doc va kiem tra cho moi nguon du lieu. |
| `CauHinh` | `src/phan_tich_elo/cau_hinh.py` | Doc, kiem tra tinh hop le va cung cap tham so tu `cau_hinh.yaml`. |
| `NguonCSV` | `src/phan_tich_elo/nap.py` | Lop trung gian ke thua `NguonDuLieu` de doc tep CSV va kiem tra cot bat buoc. |
| `NapTranDau` | `src/phan_tich_elo/nap.py` | Lop con nap bang tran dau `games.csv` theo luoc do cot bat buoc. |
| `NapGiaiDau` | `src/phan_tich_elo/nap.py` | Lop con nap bang thong tin giai dau `competitions.csv`. |
| `NapElo` | `src/phan_tich_elo/nap.py` | Lop con nap chuoi thoi gian diem Elo `EloRatings.csv`. |
| `DuLieuRongError` | `src/phan_tich_elo/lam_sach.py` | Ngoai le bao bang dau vao rong trong khau lam sach du lieu. |
| `ThieuCotError` | `src/phan_tich_elo/lam_sach.py` | Ngoai le bao thieu cot bat buoc hoac cot toan thieu trong khau lam sach. |
| `BoLamSachDuLieu` | `src/phan_tich_elo/lam_sach.py` | Loc pham vi 7 giai, chuan hoa ten CLB, xu ly thieu/trung/kieu sai va thong ke lam sach. |
| `BoPhanTichElo` | `src/phan_tich_elo/phan_tich.py` | Ghep Elo theo thoi gian bang `merge_asof`, tao dac trung doi cua duoi va tinh thong ke mo ta. |
| `BoVeBieuDo` | `src/phan_tich_elo/bieu_do.py` | Dung va xuat 6 bieu do truc quan hoa `.png` (>= 150 dpi) tu bang ket qua. |

## Quyet dinh lam sach du lieu

So lieu doi chieu tu `thong_ke_lam_sach` va `ket_qua/nhat_ky.log` (`games.csv`: 88.958 dong tho -> 33.603 tran thuoc 7 giai 2012–2026 -> 33.423 tran hop le sau ghep Elo):

| Khuyet tat gap phai | Cach xu ly | Ly do chon cach do |
| :--- | :--- | :--- |
| Gia tri thieu va ban ghi ngoai pham vi (81.774 o thieu; 55.355 tran ngoai 7 giai/giai doan 2012–2026) | Loc dung 7 giai (`GB1`, `ES1`, `IT1`, `L1`, `FR1`, `NL1`, `PO1`) giai doan 2012–2026; loai cac tran thieu ngay, ten CLB hoac ty so; giu lai cac cot phu co gia tri thieu khong anh huong phan tich. | Dien bu ty so hay ngay thi dau bang gia tri gia se lam sai lech ket qua thang/thua va giu sach luoi; loc truoc giup loai nhieu giai cup/giai khac pham vi. |
| Ban ghi trung (0 dong trung sau loc trong tap hien tai) | Kiem tra va loai ban ghi trung theo `game_id` (bang tran dau), `competition_id` (bang giai dau) va `(date, club)` (bang Elo). | Neu de trung `game_id` hoac trung moc ngay Elo se lam nhan doi trong so mot tran dau va gay loi trong `merge_asof`. |
| Kieu du lieu sai (1 cot ngay o dang chuoi trong `games.csv` va 1 cot trong `EloRatings.csv`) | Chuyen doi `date` sang `datetime64` bang `pd.to_datetime(..., errors="coerce")` va ep cot ban thang/Elo sang kieu so. | Bat buoc de sap xep theo thoi gian va chay `pd.merge_asof(..., direction="backward")` chinh xac, tranh loi so sanh chuoi ngay. |
| Danh muc ten CLB chua chuan hoa (76.097 luot chuan hoa ten CLB giua Transfermarkt va ClubElo) | Bo dau Unicode, viet thuong, loai tien/hau to (`FC`, `CF`, `SC`, `Football Club`...) ket hop bang tra cuu `data/external/anh_xa_clb.json`. | Neu khong anh xa ten CLB, ty le khop Elo chi dat 11,07%; sau khi chuan hoa va anh xa, ty le khop tang len **99,48%**. |
| Khoang trong thoi gian Elo va tran hai doi bang diem Elo (loai 180 tran khi ghep/tao dac trung) | Dung `pd.merge_asof(..., direction="backward")` lay moc Elo gan nhat <= ngay thi dau; loai tran thieu Elo hoac `elo_chu_nha == elo_doi_khach`. | Chon `backward` chong ro ri thong tin tuong lai; loai tran bang diem Elo vi khong phan dinh duoc doi cua duoi/cua tren. |

## Ket qua chinh

Toan bo so lieu duoi day trung khop voi `ket_qua/tom_tat.json` (tong cong **33.423 tran dau** hop le, ty le khop Elo **99,48%**):

- **Tac dong cua chenh lech Elo den ty le giu sach luoi cua doi cua duoi:** Giam deu lien tuc qua ca 6 muc tu **25,76%** (nhom `0-50`) xuong con **6,29%** (nhom `>300`), muc giam tong cong la **19,47 diem phan tram (pp)** (giam hon 4 lan). So ban thua trung binh tang tu **1,36** len **2,63** ban/tran.
- **Tac dong cua loi the san nha den ty le thang cua doi cua duoi:** Doi cua duoi thang **29,94%** khi da san nha so voi **17,33%** khi da san khach — san nha giup tang them **+12,61 diem phan tram (pp)**. Muc tang nay co mat o moi nhom Elo nhung giam dan khi chenh lech suc manh lon (tu **+16,11 pp** o nhom `0-50` xuong **+7,40 pp** o nhom `>300`).
- **Giai dau co loi the san nha cho doi cua duoi cao nhat:** **La Liga** (`laliga`).

| Nhom chenh lech Elo | So tran | Ty le giu sach luoi (%) | Ty le thang (%) | Ban thua TB | Thang san nha (%) | Thang san khach (%) | Loi the san nha (pp) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `0-50` | 9.236 | 25,76 | 33,02 | 1,36 | 41,11 | 25,00 | +16,11 |
| `50-100` | 7.473 | 22,45 | 28,42 | 1,48 | 35,40 | 21,27 | +14,13 |
| `100-150` | 5.401 | 19,01 | 22,98 | 1,66 | 29,07 | 16,79 | +12,28 |
| `150-200` | 3.649 | 14,47 | 17,70 | 1,92 | 22,60 | 12,93 | +9,67 |
| `200-300` | 4.673 | 10,53 | 13,40 | 2,15 | 17,96 | 8,76 | +9,20 |
| `>300` | 2.991 | 6,29 | 7,29 | 2,63 | 11,00 | 3,60 | +7,40 |

Cac bieu do ket qua sinh tu ma nam tai `ket_qua/hinh/`: `01_suy_giam_sach_luoi.png`, `02_loi_the_san_nha_theo_elo.png`, `03_so_sanh_theo_giai_dau.png`, `04_phan_bo_chenh_lech_elo.png`, `05_ban_do_nhiet_giai_elo.png`, `06_ban_thua_trung_binh.png`.

## Moi truong

- **Ngon ngu:** Python `3.14.7` (tuong thich Python 3.10+)
- **He dieu hanh da chay thu:** Windows 11 (PowerShell / moi truong ao `.venv`)
- **Thu vien chinh:** `pandas`, `numpy`, `matplotlib`, `PyYAML`, `pytest` (phien ban ghim cu the trong `requirements.txt`)
- **Tinh tai lap:** `seed = 20262`, thoi gian chay toan bo quy trinh `--giai-doan tat-ca` khoang **13,3 giay**
