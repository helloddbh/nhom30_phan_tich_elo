"""Bộ làm sạch dữ liệu giải đấu, trận đấu và Elo cho đồ án phân tích Elo CLB."""

import json
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import LoiBangRong, LoiThieuCot


# ----------------------------------------------------------------------
# Hằng số
# ----------------------------------------------------------------------
GIA_TRI_TRONG = {"", "nan", "none", "null", "n/a", "na", "-", "--"}
LOAI_DOI_TUYEN = "national_team_competition"
COT_NGAY = ("date",)
_CAP_COT_CLB = (
    ("home_club_name", "home_club_chuan_hoa"),
    ("away_club_name", "away_club_chuan_hoa"),
    ("club", "club_chuan_hoa"),
)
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
    """Kiểm tra cột có phải kiểu chữ (object hoặc string) hay không."""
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


def _loai_kieu(s: pd.Series) -> str:
    """Gộp object / string / str thành 'chu' để so kiểu không phụ thuộc phiên bản pandas."""
    return "chu" if _la_cot_chu(s) else str(s.dtype)


def _so_gia_tri_khac(s: pd.Series) -> int:
    """Số giá trị chữ khác nhau (giữ nguyên khoảng trắng), không tính ô trống."""
    s = s.dropna()
    s = s[s.map(lambda x: isinstance(x, str))]
    if s.empty:
        return 0
    return int(s[~s.str.strip().str.lower().isin(GIA_TRI_TRONG)].nunique())


def _so_bien_the_duoc_gop(s: pd.Series, viet_hoa: bool = False) -> int:
    """Đếm số biến thể chữ được gộp khi chuẩn hóa chuỗi (không tính dòng bị lọc)."""
    hop_le = {
        x
        for x in s.dropna().unique()
        if isinstance(x, str) and x.strip().lower() not in GIA_TRI_TRONG
    }
    if not hop_le:
        return 0
    sau_chuan = set()
    for x in hop_le:
        y = _lam_sach_chuoi(x)
        if isinstance(y, str):
            sau_chuan.add(y.upper() if viet_hoa else y)
    return max(0, len(hop_le) - len(sau_chuan))


def nan_thanh_none(df: pd.DataFrame) -> pd.DataFrame:
    """Đổi ô trống thành None. Dùng ở bước xuất dữ liệu (cột số sẽ thành object)."""
    return df.astype(object).where(df.notna(), None)


# ----------------------------------------------------------------------
# Lớp chính
# ----------------------------------------------------------------------
class BoLamSachDuLieu:
    """Làm sạch ba bảng giải đấu, trận đấu và Elo của đồ án."""

    COT_GIAI = ("competition_id", "name", "type")
    COT_TRAN = (
        "game_id", "competition_id", "date",
        "home_club_id", "away_club_id",
        "home_club_goals", "away_club_goals",
        "home_club_name", "away_club_name",
    )
    COT_ELO = ("date", "club", "elo")

    def __init__(self, cau_hinh: CauHinh):
        """Khởi tạo bộ làm sạch với cấu hình và nạp từ điển ánh xạ tên CLB."""
        self.cau_hinh = cau_hinh
        self._thong_ke_gan_nhat: dict[str, int] = {}
        self._tu_dien_anh_xa = self._nap_tu_dien(cau_hinh)
        # Từ điển đã chuẩn hoá sẵn (khoá và giá trị) để tra nhanh
        self._tu_dien_da_chuan = {
            _lam_phang(k): _lam_phang(v) for k, v in self._tu_dien_anh_xa.items()
        }

    @staticmethod
    def _nap_tu_dien(cau_hinh) -> dict[str, str]:
        """Lấy từ điển ánh xạ tên CLB từ cấu hình hoặc từ tệp json (chỉ đọc, không ghi)."""
        truc_tiep = getattr(cau_hinh, "anh_xa_clb", None)
        if isinstance(truc_tiep, dict):
            return dict(truc_tiep)
        duong_dan = DUONG_DAN_ANH_XA_MAC_DINH
        lay_duong_dan = getattr(cau_hinh, "lay_duong_dan", None)
        if callable(lay_duong_dan):
            try:
                duong_dan = lay_duong_dan("anh_xa_clb")
            except Exception:  # cấu hình chưa có khoá này -> dùng đường dẫn mặc định
                pass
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
        """Chuẩn hoá tên CLB (bỏ dấu, bỏ FC/CF/SC/Football Club, viết thường) rồi tra từ điển ánh xạ."""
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
        """Kiểm tra bảng đầu vào có dữ liệu hay không."""
        if df is None or df.shape[0] == 0 or df.shape[1] == 0:
            raise LoiBangRong("Bảng đầu vào rỗng (không có dòng hoặc không có cột).")

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cot_bat_buoc, ten_bang: str) -> None:
        """Kiểm tra bảng có đủ các cột bắt buộc hay không."""
        thieu = [c for c in cot_bat_buoc if c not in df.columns]
        if thieu:
            raise LoiThieuCot(
                f"Bảng {ten_bang} thiếu cột {thieu}. Cột hiện có: {list(df.columns)}"
            )

    # ------------------------------------------------------------------
    # Bước làm sạch chung (không đổi df gốc)
    # ------------------------------------------------------------------
    def _lam_sach_chung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Làm sạch chung trên bản sao: cắt khoảng trắng, đổi ô rỗng thành thiếu, đổi ngày và bỏ dòng trùng."""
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
            raise LoiThieuCot(f"Cột toàn giá trị thiếu: {toan_thieu}")

        return d.drop_duplicates().reset_index(drop=True)

    # ------------------------------------------------------------------
    # Làm sạch giải đấu
    # ------------------------------------------------------------------
    def lam_sach_giai_dau(
        self,
        df_giai: pd.DataFrame
    ) -> pd.DataFrame:
        """Làm sạch bảng giải đấu: viết hoa mã giải, ép kiểu số và giữ mỗi mã giải một dòng."""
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

        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(
            df_giai, d, viet_hoa_ma_giai=True
        )
        return d

    @staticmethod
    def lay_ma_giai_hop_le(df_giai_sach: pd.DataFrame) -> set[str]:
        """Mã giải hợp lệ = mọi giải trong bảng giải đấu, trừ giải đội tuyển."""
        la_clb = df_giai_sach["type"] != LOAI_DOI_TUYEN
        return set(df_giai_sach.loc[la_clb, "competition_id"].dropna())

    # ------------------------------------------------------------------
    # Làm sạch trận đấu
    # ------------------------------------------------------------------
    def lam_sach_tran_dau(
        self,
        df_tran: pd.DataFrame,
        ma_giai_hop_le: set[str]
    ) -> pd.DataFrame:
        """Làm sạch bảng trận đấu: chỉ giữ giải hợp lệ, loại dòng sai và thêm tên CLB đã chuẩn hoá."""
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
        self._thong_ke_gan_nhat = self.tinh_thong_ke_lam_sach(
            df_tran, d, viet_hoa_ma_giai=True
        )
        return d

    # ------------------------------------------------------------------
    # Làm sạch elo
    # ------------------------------------------------------------------
    def lam_sach_elo(
        self,
        df_elo: pd.DataFrame
    ) -> pd.DataFrame:
        """Làm sạch bảng Elo: loại điểm không hợp lệ, giữ dòng sau cùng khi trùng và thêm tên CLB đã chuẩn hoá."""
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

    # ------------------------------------------------------------------
    # Làm sạch tổng thể
    # ------------------------------------------------------------------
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
        sau: pd.DataFrame,
        viet_hoa_ma_giai: bool = False,
    ) -> dict[str, int]:
        """Đếm ô thiếu, bản ghi trùng, cột đổi kiểu và biến thể chữ được gộp do chuẩn hóa."""
        chung = [c for c in truoc.columns if c in sau.columns]
        kieu_sai = sum(_loai_kieu(truoc[c]) != _loai_kieu(sau[c]) for c in chung)
        gop = 0
        for c in chung:
            if _la_cot_chu(truoc[c]) and _la_cot_chu(sau[c]):
                gop += _so_bien_the_duoc_gop(
                    truoc[c], viet_hoa=(viet_hoa_ma_giai and c == "competition_id")
                )
        for cot_goc, cot_chuan in _CAP_COT_CLB:
            if (
                cot_goc in sau.columns
                and cot_chuan in sau.columns
                and _la_cot_chu(sau[cot_goc])
                and _la_cot_chu(sau[cot_chuan])
            ):
                gop += max(
                    0, _so_gia_tri_khac(sau[cot_goc]) - _so_gia_tri_khac(sau[cot_chuan])
                )
        return {
            # số ô thiếu của bảng trước (kể cả ô chữ rỗng, 'nan', 'N/A')
            "gia_tri_thieu": int(_dem_o_thieu(truoc)),
            # số dòng trùng hoàn toàn của bảng trước
            "ban_ghi_trung": int(truoc.duplicated().sum()),
            # số cột chung bị đổi kiểu dữ liệu
            "kieu_sai": int(kieu_sai),
            # số biến thể chữ được gộp nhờ làm sạch chuỗi, viết hoa mã giải và chuẩn hóa tên CLB
            "danh_muc_chuan_hoa": int(gop),
        }

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        """Trả về bản sao thống kê của lần làm sạch gần nhất."""
        return self._thong_ke_gan_nhat.copy()

    def __repr__(self):
        """Biểu diễn chuỗi của bộ làm sạch kèm thống kê gần nhất."""
        return (
            f"BoLamSachDuLieu("
            f"thong_ke={self._thong_ke_gan_nhat})"
        )


# ----------------------------------------------------------------------
# Hai hàm công khai (vỏ mỏng)
# ----------------------------------------------------------------------
def _bo_mac_dinh() -> BoLamSachDuLieu:
    """Tạo bộ làm sạch với cấu hình mặc định."""
    return BoLamSachDuLieu(CauHinh.mac_dinh())


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Làm sạch một DataFrame bất kỳ bằng bộ làm sạch mặc định."""
    return _bo_mac_dinh().lam_sach_tong_the(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Tính thống kê so sánh bảng trước và sau khi làm sạch bằng bộ làm sạch mặc định."""
    return _bo_mac_dinh().tinh_thong_ke_lam_sach(truoc, sau)
