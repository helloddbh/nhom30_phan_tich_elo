"""Bộ làm sạch dữ liệu cho đồ án phân tích Elo CLB.

Ba bảng thô:
    - giải đấu  (competitions.csv): competition_id, name, type, ...
    - trận đấu  (games.csv):        game_id, competition_id, date, home_club_name, ...
    - Elo       (EloRatings.csv):   date, club, country, elo

Nguyên tắc: không ghi tệp, không sửa DataFrame đầu vào, gọi 2 lần cho kết quả bằng nhau.
"""

import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

from src.phan_tich_elo.cau_hinh import CauHinh


# ----------------------------------------------------------------------
# Ngoại lệ
# ----------------------------------------------------------------------
class DuLieuRongError(ValueError):
    """Bảng đầu vào rỗng (không có dòng hoặc không có cột)."""


class ThieuCotError(ValueError):
    """Bảng thiếu cột bắt buộc, hoặc có cột toàn giá trị thiếu."""


# ----------------------------------------------------------------------
# Hằng số
# ----------------------------------------------------------------------
GIA_TRI_TRONG = {"", "nan", "none", "null", "n/a", "na", "-", "--"}
LOAI_DOI_TUYEN = "national_team_competition"
COT_NGAY = ("date",)
DUONG_DAN_ANH_XA_MAC_DINH = (
    Path(__file__).resolve().parents[2] / "data" / "external" / "anh_xa_clb.json"
)

# Ký tự mà NFKD không tách được dấu
_KY_TU_DAC_BIET = str.maketrans(
    {"ß": "ss", "ø": "o", "æ": "ae", "œ": "oe", "đ": "d", "ł": "l", "ð": "d", "þ": "th"}
)
_RE_TIEN_TO = re.compile(r"^(?:fc|cf|sc|football club)\s+")
_RE_HAU_TO = re.compile(r"\s+(?:fc|cf|sc|football club)$")


# ----------------------------------------------------------------------
# Hàm phụ ở mức module
# ----------------------------------------------------------------------
def _lam_phang(ten) -> str:
    """Bỏ dấu, viết thường, bỏ dấu câu, bỏ tiền/hậu tố FC, CF, SC, Football Club."""
    if ten is None or (not isinstance(ten, str) and pd.isna(ten)):
        return ""
    s = str(ten).lower().translate(_KY_TU_DAC_BIET)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.replace("'", "").replace("’", "")
    s = re.sub(r"[\W_]+", " ", s).strip()
    while True:
        moi = _RE_HAU_TO.sub("", _RE_TIEN_TO.sub("", s, count=1), count=1)
        if moi == s:
            return s
        s = moi


def _lam_sach_chuoi(x):
    """Gộp khoảng trắng, cắt 2 đầu; chuỗi rỗng / 'nan' / 'N/A'... thành NaN."""
    if not isinstance(x, str):
        return x
    s = re.sub(r"\s+", " ", unicodedata.normalize("NFC", x)).strip()
    return np.nan if s.lower() in GIA_TRI_TRONG else s


def _la_cot_chu(s: pd.Series) -> bool:
    return pd.api.types.is_string_dtype(s) or pd.api.types.is_object_dtype(s)


def _dem_o_thieu(df: pd.DataFrame) -> int:
    """Đếm ô thiếu, gồm cả ô chữ rỗng / 'nan' / 'N/A'..."""
    tong = int(df.isna().sum().sum())
    for c in df.columns:
        if _la_cot_chu(df[c]):
            s = df[c].dropna()
            s = s[s.map(lambda x: isinstance(x, str))]
            tong += int(s.str.strip().str.lower().isin(GIA_TRI_TRONG).sum())
    return tong


def nan_thanh_none(df: pd.DataFrame) -> pd.DataFrame:
    """Đổi ô trống thành None. Dùng ở bước xuất dữ liệu (cột số sẽ thành object)."""
    return df.astype(object).where(df.notna(), None)


# ----------------------------------------------------------------------
# Lớp chính
# ----------------------------------------------------------------------
class BoLamSachDuLieu:

    COT_GIAI = ("competition_id", "name", "type")
    COT_TRAN = (
        "game_id", "competition_id", "date",
        "home_club_id", "away_club_id",
        "home_club_goals", "away_club_goals",
        "home_club_name", "away_club_name",
    )
    COT_ELO = ("date", "club", "elo")

    def __init__(self, cau_hinh: CauHinh):
        self.cau_hinh = cau_hinh
        self._thong_ke_gan_nhat: dict[str, int] = {}
        self._tu_dien_anh_xa = self._nap_tu_dien(cau_hinh)
        # Từ điển đã chuẩn hoá sẵn (khoá và giá trị) để tra nhanh
        self._tu_dien_da_chuan = {
            _lam_phang(k): _lam_phang(v) for k, v in self._tu_dien_anh_xa.items()
        }

    @staticmethod
    def _nap_tu_dien(cau_hinh) -> dict[str, str]:
        """Lấy từ điển ánh xạ tên CLB (chỉ ĐỌC tệp, không ghi).

        Thứ tự ưu tiên: cau_hinh.anh_xa_clb (dict) -> cau_hinh.duong_dan_anh_xa_clb
        (đường dẫn json) -> data/external/anh_xa_clb.json mặc định -> rỗng.
        """
        truc_tiep = getattr(cau_hinh, "anh_xa_clb", None)
        if isinstance(truc_tiep, dict):
            return dict(truc_tiep)
        duong_dan = getattr(cau_hinh, "duong_dan_anh_xa_clb", None) or DUONG_DAN_ANH_XA_MAC_DINH
        try:
            with open(duong_dan, encoding="utf-8") as f:
                return dict(json.load(f))
        except (OSError, ValueError):
            return {}

    # ------------------------------------------------------------------
    # Chuẩn hoá tên CLB
    # ------------------------------------------------------------------
    @staticmethod
    def chuan_hoa_ten_clb(
        ten: str,
        tu_dien_anh_xa: dict[str, str] | None = None
    ) -> str:
        """Bỏ dấu (unicodedata), bỏ tiền/hậu tố FC, CF, SC, Football Club, viết thường,
        cắt khoảng trắng, rồi tra từ điển ánh xạ (nếu có). Giá trị trống trả về ''."""
        khoa = _lam_phang(ten)
        if tu_dien_anh_xa:
            tra = {_lam_phang(k): _lam_phang(v) for k, v in tu_dien_anh_xa.items()}
            return tra.get(khoa, khoa)
        return khoa

    def _chuan_hoa_cot_clb(self, s: pd.Series) -> pd.Series:
        """Chuẩn hoá cả cột (tính trên giá trị duy nhất cho nhanh)."""
        anh_xa = {}
        for u in s.dropna().unique():
            k = _lam_phang(u)
            k = self._tu_dien_da_chuan.get(k, k)
            anh_xa[u] = k if k != "" else np.nan
        return s.map(anh_xa)

    # ------------------------------------------------------------------
    # Kiểm tra đầu vào
    # ------------------------------------------------------------------
    @staticmethod
    def _kiem_tra_khong_rong(df: pd.DataFrame) -> None:
        if df is None or df.shape[0] == 0 or df.shape[1] == 0:
            raise DuLieuRongError("Bảng đầu vào rỗng (không có dòng hoặc không có cột).")

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cot_bat_buoc, ten_bang: str) -> None:
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(
                f"Bảng {ten_bang} thiếu cột {thieu}. Cột hiện có: {list(df.columns)}"
            )

    # ------------------------------------------------------------------
    # Bước làm sạch chung (không đổi df gốc)
    # ------------------------------------------------------------------
    def _lam_sach_chung(self, df: pd.DataFrame) -> pd.DataFrame:
        d = df.copy()
        d.columns = [c.strip() if isinstance(c, str) else c for c in d.columns]

        for c in d.columns:
            if _la_cot_chu(d[c]):
                d[c] = d[c].map(_lam_sach_chuoi)
        for c in COT_NGAY:
            if c in d.columns:
                d[c] = pd.to_datetime(d[c], errors="coerce")

        toan_thieu = [c for c in d.columns if d[c].isna().all()]
        if toan_thieu:
            raise ThieuCotError(f"Cột toàn giá trị thiếu: {toan_thieu}")

        return d.drop_duplicates().reset_index(drop=True)

    # ------------------------------------------------------------------
    # Làm sạch từng bảng
    # ------------------------------------------------------------------
    def lam_sach_giai_dau(
        self,
        df_giai: pd.DataFrame
    ) -> pd.DataFrame:
        self._kiem_tra_khong_rong(df_giai)
        self._kiem_tra_cot(df_giai, self.COT_GIAI, "giải đấu")
        d = self._lam_sach_chung(df_giai)

        d["competition_id"] = d["competition_id"].map(
            lambda x: x.upper() if isinstance(x, str) else x
        )
        if "total_clubs" in d.columns:
            d["total_clubs"] = pd.to_numeric(d["total_clubs"], errors="coerce")
        d = d.dropna(subset=["competition_id"])
        d = d.drop_duplicates(subset=["competition_id"], keep="first").reset_index(drop=True)

        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(df_giai, d)
        return d

    @staticmethod
    def lay_ma_giai_hop_le(df_giai_sach: pd.DataFrame) -> set[str]:
        """Mã giải hợp lệ = mọi giải trong bảng giải đấu, trừ giải đội tuyển."""
        la_clb = df_giai_sach["type"] != LOAI_DOI_TUYEN
        return set(df_giai_sach.loc[la_clb, "competition_id"].dropna())

    def lam_sach_tran_dau(
        self,
        df_tran: pd.DataFrame,
        ma_giai_hop_le: set[str]
    ) -> pd.DataFrame:
        self._kiem_tra_khong_rong(df_tran)
        self._kiem_tra_cot(df_tran, self.COT_TRAN, "trận đấu")
        d = self._lam_sach_chung(df_tran)

        d["competition_id"] = d["competition_id"].map(
            lambda x: x.upper() if isinstance(x, str) else x
        )
        hop_le = {str(m).strip().upper() for m in ma_giai_hop_le}
        d = d[d["competition_id"].isin(hop_le)].copy()

        for c in ("home_club_goals", "away_club_goals"):
            d[c] = pd.to_numeric(d[c], errors="coerce")
        d = d.dropna(subset=list(self.COT_TRAN))

        # Tỉ số phải là số nguyên không âm; hai đội phải khác nhau
        for c in ("home_club_goals", "away_club_goals"):
            d = d[(d[c] >= 0) & (d[c] % 1 == 0)]
        d = d[d["home_club_id"] != d["away_club_id"]].copy()
        d[["home_club_goals", "away_club_goals"]] = (
            d[["home_club_goals", "away_club_goals"]].astype("int64")
        )

        d["home_club_chuan_hoa"] = self._chuan_hoa_cot_clb(d["home_club_name"])
        d["away_club_chuan_hoa"] = self._chuan_hoa_cot_clb(d["away_club_name"])
        d = d.dropna(subset=["home_club_chuan_hoa", "away_club_chuan_hoa"])

        d = (
            d.drop_duplicates(subset=["game_id"], keep="first")
            .sort_values("date", kind="stable")
            .reset_index(drop=True)
        )
        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(df_tran, d)
        return d

    def lam_sach_elo(
        self,
        df_elo: pd.DataFrame
    ) -> pd.DataFrame:
        self._kiem_tra_khong_rong(df_elo)
        self._kiem_tra_cot(df_elo, self.COT_ELO, "Elo")
        d = self._lam_sach_chung(df_elo)

        d["elo"] = pd.to_numeric(d["elo"], errors="coerce")
        d = d.dropna(subset=list(self.COT_ELO))
        d = d[d["elo"] > 0].copy()

        d["club_chuan_hoa"] = self._chuan_hoa_cot_clb(d["club"])
        d = d.dropna(subset=["club_chuan_hoa"])

        d = (
            d.drop_duplicates(subset=["club", "date"], keep="last")
            .sort_values(["club", "date"], kind="stable")
            .reset_index(drop=True)
        )
        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(df_elo, d)
        return d

    def lam_sach_tong_the(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Làm sạch chung cho 1 DataFrame bất kỳ; không đổi df gốc."""
        self._kiem_tra_khong_rong(df)
        d = self._lam_sach_chung(df)
        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(df, d)
        return d

    # ------------------------------------------------------------------
    # Thống kê
    # ------------------------------------------------------------------
    def tinh_thong_ke_lam_sach(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame
    ) -> dict[str, int]:
        """4 con số mô tả việc làm sạch đã xử lý:

        gia_tri_thieu       : số ô thiếu trong `truoc` (kể cả ô chữ rỗng, 'nan', 'N/A'...)
        ban_ghi_trung       : số dòng trùng hoàn toàn trong `truoc`
        kieu_sai            : số cột chung có kiểu dữ liệu khác nhau giữa `truoc` và `sau`
        danh_muc_chuan_hoa  : số giá trị khác nhau đã được gộp lại ở các cột chữ chung
                              (tổng nunique(truoc) - nunique(sau), mỗi cột tính phần dương)
        """
        chung = [c for c in truoc.columns if c in sau.columns]
        kieu_sai = sum(str(truoc[c].dtype) != str(sau[c].dtype) for c in chung)
        gop = 0
        for c in chung:
            if _la_cot_chu(truoc[c]) and _la_cot_chu(sau[c]):
                gop += max(0, int(truoc[c].nunique()) - int(sau[c].nunique()))
        return {
            "gia_tri_thieu": int(_dem_o_thieu(truoc)),
            "ban_ghi_trung": int(truoc.duplicated().sum()),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(gop),
        }

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        return self._thong_ke_gan_nhat.copy()

    def __repr__(self):
        return (
            f"BoLamSachDuLieu("
            f"thong_ke={self._thong_ke_gan_nhat})"
        )


# ----------------------------------------------------------------------
# Hai hàm công khai (vỏ mỏng)
# ----------------------------------------------------------------------
def _bo_mac_dinh() -> BoLamSachDuLieu:
    return BoLamSachDuLieu(CauHinh())


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    return _bo_mac_dinh().lam_sach_tong_the(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    return _bo_mac_dinh().tinh_thong_ke_lam_sach(truoc, sau)
