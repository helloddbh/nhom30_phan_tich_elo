# Từ điển dữ liệu

Kiểu dữ liệu ghi theo pandas (`object` = chuỗi). Số ô thiếu là của bảng thô, đếm lúc khảo sát. Tệp thô nằm ở `data/raw/`, không sửa.

## 1. Bảng thô

### 1.1 `competitions.csv` (giải đấu: 65 dòng, 11 cột)

| Tên cột | Kiểu | Đơn vị | Miền giá trị hợp lệ | Ý nghĩa |
|---|---|---|---|---|
| `competition_id` | object | mã | duy nhất, vd `GB1`, `CL`, `EURO` | Mã giải, khoá nối với `games.competition_id` |
| `competition_code` | object | chuỗi | chữ thường, dấu gạch ngang | Mã dạng slug của giải trên Transfermarkt |
| `name` | object | chuỗi | không trống | Tên giải dạng slug |
| `sub_type` | object | nhãn | vd `first_tier`, `domestic_cup`, `domestic_super_cup`, `play_off`, `uefa_champions_league`, `world_cup` | Loại phụ của giải |
| `type` | object | nhãn | `domestic_league`, `domestic_cup`, `international_cup`, `national_team_competition`, `other` | Loại giải (31, 10, 3, 5 và 16 giải) |
| `country_id` | int64 | mã | số nguyên; `-1` nếu giải không thuộc quốc gia nào | Mã quốc gia tổ chức giải |
| `country_name` | object | chuỗi | thiếu 12 ô (giải đội tuyển, giải quốc tế) | Tên quốc gia tổ chức giải |
| `domestic_league_code` | object | mã | thiếu 12 ô (giải không phải giải quốc nội) | Mã giải quốc nội của quốc gia |
| `confederation` | object | nhãn | vd `europa`, `asien`, `afrika` | Liên đoàn châu lục |
| `total_clubs` | float64 | CLB | số nguyên dương; thiếu 15 ô | Số CLB tham dự giải |
| `url` | object | URL | liên kết Transfermarkt | Trang của giải |

### 1.2 `EloRatings.csv` (điểm Elo: 273.972 dòng, 4 cột)

| Tên cột | Kiểu | Đơn vị | Miền giá trị hợp lệ | Ý nghĩa |
|---|---|---|---|---|
| `date` | object (chuỗi `YYYY-MM-DD`) | ngày | từ 2000-07-01 đến 2026-09-01 | Ngày hiệu lực của điểm Elo |
| `club` | object | chuỗi | 984 tên khác nhau, kiểu tên ngắn (`Man City`, `Ath Madrid`) | Tên CLB theo nguồn Elo |
| `country` | object | mã 3 chữ | vd `GER`, `DEN`, `BEL` | Quốc gia của CLB |
| `elo` | float64 | điểm | lớn hơn 0 | Điểm Elo của CLB tại `date` |

Không có ô thiếu.

### 1.3 `games.csv` (trận đấu: 88.958 dòng, 23 cột)

| Tên cột | Kiểu | Đơn vị | Miền giá trị hợp lệ | Ý nghĩa |
|---|---|---|---|---|
| `game_id` | int64 | mã | duy nhất, không trùng | Mã trận |
| `competition_id` | object | mã | phải có trong `competitions` | Mã giải của trận |
| `season` | int64 | năm | năm bắt đầu mùa giải | Mùa giải |
| `round` | object | chuỗi | vd vòng bảng, vòng đấu | Vòng đấu |
| `date` | object (chuỗi `YYYY-MM-DD`) | ngày | từ 2006-06-09 đến 2026-07-06 | Ngày thi đấu |
| `home_club_id` | int64 | mã | khác `away_club_id` | Mã CLB chủ nhà |
| `away_club_id` | int64 | mã | khác `home_club_id` | Mã CLB khách |
| `home_club_goals` | int64 | bàn | số nguyên từ 0 trở lên | Bàn thắng của chủ nhà |
| `away_club_goals` | int64 | bàn | số nguyên từ 0 trở lên | Bàn thắng của khách |
| `home_club_position` | float64 | hạng | số nguyên dương; thiếu nhiều | Vị trí xếp hạng của chủ nhà |
| `away_club_position` | float64 | hạng | số nguyên dương; thiếu nhiều | Vị trí xếp hạng của khách |
| `home_club_manager_name` | object | chuỗi | có thể thiếu | Huấn luyện viên chủ nhà |
| `away_club_manager_name` | object | chuỗi | có thể thiếu | Huấn luyện viên khách |
| `stadium` | object | chuỗi | có thể thiếu | Sân thi đấu |
| `attendance` | float64 | người | số nguyên dương; thiếu nhiều | Số khán giả |
| `referee` | object | chuỗi | có thể thiếu | Trọng tài |
| `url` | object | URL | liên kết Transfermarkt | Trang báo cáo trận |
| `home_club_formation` | object | chuỗi | vd `4-3-3`; có thể thiếu | Sơ đồ chủ nhà |
| `away_club_formation` | object | chuỗi | vd `4-4-2`; có thể thiếu | Sơ đồ khách |
| `home_club_name` | object | chuỗi | có thể thiếu | Tên CLB chủ nhà theo Transfermarkt |
| `away_club_name` | object | chuỗi | có thể thiếu | Tên CLB khách theo Transfermarkt |
| `aggregate` | object | chuỗi `a:b` | vd `2:1` | Tỉ số dạng chuỗi (trùng với hai cột bàn thắng) |
| `competition_type` | object | nhãn | cùng bộ nhãn với `competitions.type`; thiếu ở 1.214 trận của 5 giải không có trong `competitions` | Loại giải của trận |

Tổng cộng toàn bảng thô `games.csv` (88.958 dòng) có 81.774 ô thiếu theo `thong_ke_lam_sach`. Riêng trong 88.216 trận CLB (trước làm sạch, sau khi trừ 742 trận đội tuyển): `home_club_position` và `away_club_position` 24.635, `attendance` 10.803, `home_club_formation` 7.658, `away_club_formation` 7.531, `competition_type` 1.214, tên huấn luyện viên mỗi bên 844, `referee` 678, `stadium` 241, `home_club_name` 86, `away_club_name` 36. Các cột `game_id`, `competition_id`, `date`, mã CLB và bàn thắng không thiếu.

## 2. Bảng sạch (đầu ra của `BoLamSachDuLieu`)

Mọi cột chữ được cắt khoảng trắng, ô rỗng hoặc `N/A` thành giá trị thiếu, dòng trùng hoàn toàn bị bỏ.

### 2.1 Giải đấu sạch (`lam_sach_giai_dau`, 65 dòng)

Giữ nguyên 11 cột thô, thay đổi:

| Cột | Kiểu sau làm sạch | Thay đổi |
|---|---|---|
| `competition_id` | object | Viết hoa, duy nhất |
| `total_clubs` | float64 | Ép về số |

### 2.2 Trận đấu sạch (`lam_sach_tran_dau`, 86.880 dòng)

Giữ 23 cột thô, thay đổi và thêm cột:

| Cột | Kiểu sau làm sạch | Thay đổi |
|---|---|---|
| `competition_id` | object | Viết hoa; chỉ giữ giải hợp lệ |
| `date` | datetime64 | Đổi từ chuỗi; ngày sai thì loại dòng |
| `home_club_goals`, `away_club_goals` | int64 | Số nguyên không âm |
| `home_club_chuan_hoa` | object | **Mới.** Tên CLB chủ nhà đã chuẩn hoá và ánh xạ sang tên trong Elo |
| `away_club_chuan_hoa` | object | **Mới.** Tên CLB khách đã chuẩn hoá và ánh xạ sang tên trong Elo |

### 2.3 Elo sạch (`lam_sach_elo`, 273.972 dòng)

Giữ 4 cột thô, thay đổi và thêm cột:

| Cột | Kiểu sau làm sạch | Thay đổi |
|---|---|---|
| `date` | datetime64 | Đổi từ chuỗi |
| `elo` | float64 | Lớn hơn 0 |
| `club_chuan_hoa` | object | **Mới.** Tên CLB đã chuẩn hoá (980 tên khác nhau); khoá ghép với bảng trận |

### 2.4 Bảng sau gộp 

Khi chạy `chay.py` theo `cau_hinh.yaml`, bảng trận sạch được lọc về đúng phạm vi 7 giải VĐQG châu Âu (`GB1`, `ES1`, `IT1`, `L1`, `FR1`, `NL1`, `PO1`) giai đoạn 2012-2026: còn 33.603 trận và đổi tên 7 cột sang tiếng Việt (`competition_id` sang `ma_giai`, `season` sang `mua_giai`, `date` sang `ngay_thi_dau`, `home_club_goals` sang `ban_thang_nha`, `away_club_goals` sang `ban_thang_khach`, `home_club_chuan_hoa` sang `doi_nha_chuan`, `away_club_chuan_hoa` sang `doi_khach_chuan`). Sau đó `BoPhanTichElo` ghép điểm Elo gần nhất trước hoặc trong ngày thi đấu (`merge_asof(..., direction="backward")`) theo khoá `doi_nha_chuan` hoặc `doi_khach_chuan` với `ten_clb_chuan`. Sau khi loại 180 trận (174 trận thiếu tên trong ClubElo, 1 trận đội mới lên hạng chưa có mốc Elo trước ngày thi đấu và 5 trận hai đội bằng điểm Elo), bảng cuối còn 33.423 dòng (tỷ lệ khớp Elo 99,48%) và có thêm 10 cột mới:

| Tên cột | Kiểu | Đơn vị | Miền giá trị hợp lệ | Ý nghĩa |
|---|---|---|---|---|
| `ten_giai` | object | chuỗi | 7 tên giải trong `competitions.csv` | Tên giải đấu ghép từ bảng giải theo `ma_giai` |
| `elo_chu_nha` | float64 | điểm | lớn hơn 0 | Điểm Elo gần nhất của đội chủ nhà trước hoặc trong ngày thi đấu |
| `elo_doi_khach` | float64 | điểm | lớn hơn 0 | Điểm Elo gần nhất của đội khách trước hoặc trong ngày thi đấu |
| `chenh_lech_elo` | float64 | điểm | lớn hơn 0 | Độ chênh lệch điểm Elo giữa đội cửa trên và đội cửa dưới |
| `nhom_chenh_lech_elo` | category / object | nhãn | `0-50`, `50-100`, `100-150`, `150-200`, `200-300`, `>300` | Nhóm khoảng cách Elo theo các mốc trong `cau_hinh.yaml` |
| `cua_duoi_san_nha` | bool | đúng/sai | `True` hoặc `False` | `True` nếu đội có điểm Elo thấp hơn đá trên sân nhà |
| `ban_thua_cua_duoi` | int64 | bàn | số nguyên từ 0 trở lên | Số bàn thua mà đội cửa dưới phải nhận trong trận |
| `cua_duoi_giu_sach_luoi` | bool | đúng/sai | `True` hoặc `False` | `True` nếu `ban_thua_cua_duoi == 0` |
| `cua_duoi_thang` | bool | đúng/sai | `True` hoặc `False` | `True` nếu đội cửa dưới ghi nhiều bàn hơn đội cửa trên |
| `cua_duoi_hoa` | bool | đúng/sai | `True` hoặc `False` | `True` nếu hai đội hoà nhau |

## 3. Quy tắc làm sạch

**Bảng trận (88.958 thành 86.880 dòng)**

- Bỏ 742 trận của 5 giải đội tuyển: `AFAC`, `AFCN`, `COPA`, `EURO`, `FIWC`.
- Bỏ 1.214 trận của 5 giải không có trong `competitions`: `UKRS`, `POCP`, `KLUB`, `CGB`, `COL1`.
- Bỏ 122 dòng thiếu tên CLB, vì không điền lại được từ `club_id`.
- Loại dòng có ngày sai, bàn thắng âm hoặc không nguyên, hai đội trùng nhau, trận trùng `game_id`.
- Giữ giá trị thiếu ở các cột phụ (xếp hạng, khán giả, sơ đồ, huấn luyện viên, trọng tài, sân); không xoá dòng chỉ vì có ô trống.

**Bảng Elo (273.972 dòng giữ nguyên):** loại Elo không phải số hoặc không dương, giữ dòng cuối khi cùng CLB cùng ngày.

**Chuẩn hoá tên CLB:** bỏ dấu, viết thường, bỏ dấu câu, bỏ tiền hoặc hậu tố `FC`, `CF`, `SC`, `Football Club`, rồi tra `data/external/anh_xa_clb.json` (288 cặp: tên Transfermarkt sang tên Elo).

**Kết quả ghép tên:** Trên toàn bộ 86.880 trận CLB của `games.csv`, đạt 75,6% lượt xuất hiện CLB và 69,8% số trận có cả hai đội khớp Elo. Khi lọc ra các trận hợp lệ trong phạm vi 7 giải VĐQG châu Âu, tỷ lệ khớp Elo đạt 99,48% (33.423 trận hợp lệ).

## 4. CLB không có Elo

Elo chỉ có 980 CLB nên trên toàn bộ `games.csv` có 2.486 CLB của bảng trận (42.371 lượt xuất hiện) không có điểm Elo để ghép. Phần lớn là CLB của các giải mà Elo không phủ (Ukraina, Séc, Croatia, Serbia, Israel, Ả Rập Xê Út, Thụy Sĩ...) và đội hạng thấp nằm ngoài phạm vi đề tài. Các trận này không có điểm Elo khi phân tích.

## 5. Cặp ánh xạ chưa chắc chắn

Các cặp sau được ánh xạ nhưng nên kiểm tra lại: `rfk akhmat grozny` sang `terek grozny`, `basaksehir fk` sang `buyuksehyr`, `universitatea craiova` sang `craiova`, `desportivo aves 2020` sang `aves`. Chưa ánh xạ vì không rõ tên Elo tương ứng: `gaziantep fk`, `gaziantepspor 2020`, `b sad`, `erzurumspor fk`, `gfc ajaccio`.
