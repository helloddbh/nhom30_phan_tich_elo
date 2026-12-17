import re
import unicodedata

import pandas as pd

from src.phan_tich_elo.cau_hinh import CauHinh

GIA_TRI_TRONG = {"", "nan", "none", "null", "n/a", "na", "-", "--"}


def _bo_dau(s: str) -> str:
    """Bỏ dấu tiếng Việt / dấu châu Âu: 'Atlético' -> 'Atletico', 'đ' -> 'd'."""
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def _chuan_hoa_khoa(s: str) -> str:
    """Chữ thường, bỏ dấu, bỏ dấu câu, gộp khoảng trắng."""
    s = _bo_dau(str(s)).lower()
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()


class BoLamSachDuLieu:
    """Làm sạch 3 bảng: giải đấu, trận đấu, Elo.

    LƯU Ý: tên cột bên dưới là GIẢ ĐỊNH. Hãy sửa cho khớp với file CSV thật
    của bạn (xem kết quả notebook khảo sát).
    """
    COT_GIAI = {"ma": "ma_giai", "ten": "ten_giai"}
    COT_TRAN = {
        "ma_giai": "ma_giai",
        "ngay": "ngay",
        "nha": "clb_nha",
        "khach": "clb_khach",
        "ban_nha": "ban_nha",
        "ban_khach": "ban_khach",
    }
    COT_ELO = {"clb": "clb", "ngay": "ngay", "elo": "elo"}
    ELO_TOI_THIEU = 500
    ELO_TOI_DA = 2500

    def __init__(self, cau_hinh: CauHinh):
        self.cau_hinh = cau_hinh
        self.tu_dien_ten_clb: dict[str, str] = (
            getattr(cau_hinh, "tu_dien_ten_clb", None) or {}
        )
        self._thong_ke_gan_nhat: dict[str, int] = {}

    @staticmethod
    def chuan_hoa_ten_clb(
        ten: str,
        tu_dien_anh_xa: dict[str, str] | None = None
    ) -> str:
 
        if ten is None or pd.isna(ten):
            return ""
        khoa = _chuan_hoa_khoa(ten)
        if tu_dien_anh_xa:
            tra_cuu = {_chuan_hoa_khoa(k): _chuan_hoa_khoa(v)
                       for k, v in tu_dien_anh_xa.items()}
            return tra_cuu.get(khoa, khoa)
        return khoa

    def _chuan_hoa_cot_clb(self, s: pd.Series) -> pd.Series:
        """Chuẩn hoá cả cột tên CLB (chỉ tính trên giá trị duy nhất cho nhanh)."""
        anh_xa = {
            u: self.chuan_hoa_ten_clb(u, self.tu_dien_ten_clb)
            for u in s.dropna().unique()
        }
        ket_qua = s.map(anh_xa).astype("string")
        return ket_qua.where(ket_qua.fillna("") != "")

    def lam_sach_giai_dau(
        self,
        df_giai: pd.DataFrame
    ) -> pd.DataFrame:
        c = self.COT_GIAI
        d = lam_sach(df_giai)
        self._kiem_tra_cot(d, c.values(), "giải đấu")

        d[c["ma"]] = d[c["ma"]].astype("string").str.upper()
        d = d.dropna(subset=[c["ma"]])

        d = (
            d.assign(_day_du=d.notna().sum(axis=1))
            .sort_values("_day_du", ascending=False, kind="stable")
            .drop_duplicates(subset=[c["ma"]], keep="first")
            .drop(columns="_day_du")
            .sort_index()
            .reset_index(drop=True)
        )
        self._ghi_thong_ke("giai_dau", df_giai, d)
        return d

    def lam_sach_tran_dau(
        self,
        df_tran: pd.DataFrame,
        ma_giai_hop_le: set[str]
    ) -> pd.DataFrame:
        c = self.COT_TRAN
        d = lam_sach(df_tran)
        self._kiem_tra_cot(d, c.values(), "trận đấu")

        d[c["ma_giai"]] = d[c["ma_giai"]].astype("string").str.upper()
        d[c["ngay"]] = pd.to_datetime(d[c["ngay"]], errors="coerce")
        for k in ("ban_nha", "ban_khach"):
            d[c[k]] = pd.to_numeric(d[c[k]], errors="coerce")
        for k in ("nha", "khach"):
            d[c[k]] = self._chuan_hoa_cot_clb(d[c[k]])

        d = d.dropna(subset=list(c.values()))

        hop_le = {str(m).strip().upper() for m in ma_giai_hop_le}
        d = d[d[c["ma_giai"]].isin(hop_le)]

        d = d[d[c["nha"]] != d[c["khach"]]]
        d = d[(d[c["ban_nha"]] >= 0) & (d[c["ban_khach"]] >= 0)]
        d = d[(d[c["ban_nha"]] % 1 == 0) & (d[c["ban_khach"]] % 1 == 0)]
        d[[c["ban_nha"], c["ban_khach"]]] = d[[c["ban_nha"], c["ban_khach"]]].astype("int64")

        d = d.drop_duplicates(
            subset=[c["ma_giai"], c["ngay"], c["nha"], c["khach"]], keep="first"
        )
        d = d.sort_values(c["ngay"], kind="stable").reset_index(drop=True)
        self._ghi_thong_ke("tran_dau", df_tran, d)
        return d

    def lam_sach_elo(
        self,
        df_elo: pd.DataFrame
    ) -> pd.DataFrame:
        c = self.COT_ELO
        d = lam_sach(df_elo)
        self._kiem_tra_cot(d, c.values(), "Elo")

        d[c["clb"]] = self._chuan_hoa_cot_clb(d[c["clb"]])
        d[c["ngay"]] = pd.to_datetime(d[c["ngay"]], errors="coerce")
        d[c["elo"]] = pd.to_numeric(d[c["elo"]], errors="coerce")

        d = d.dropna(subset=list(c.values()))
        d = d[d[c["elo"]].between(self.ELO_TOI_THIEU, self.ELO_TOI_DA)]

        d = d.drop_duplicates(subset=[c["clb"], c["ngay"]], keep="last")
        d = d.sort_values([c["clb"], c["ngay"]], kind="stable").reset_index(drop=True)
        self._ghi_thong_ke("elo", df_elo, d)
        return d

    def lam_sach_tong_the(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:
        """Làm sạch chung cho bất kỳ bảng nào (không phụ thuộc tên cột)."""
        d = lam_sach(df)
        self._ghi_thong_ke("tong_the", df, d)
        return d

    def tinh_thong_ke_lam_sach(
        self,
        truoc: pd.DataFrame,
        sau: pd.DataFrame
    ) -> dict[str, int]:
        return thong_ke_lam_sach(truoc, sau)

    def _ghi_thong_ke(self, ten_bang: str, truoc: pd.DataFrame, sau: pd.DataFrame) -> None:
        tk = self.tinh_thong_ke_lam_sach(truoc, sau)
        self._thong_ke_gan_nhat.update({f"{ten_bang}_{k}": v for k, v in tk.items()})

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, can_co, ten_bang: str) -> None:
        thieu = [c for c in can_co if c not in df.columns]
        if thieu:
            raise KeyError(
                f"Bảng {ten_bang} thiếu cột {thieu}. Các cột hiện có: {list(df.columns)}. "
                f"Hãy sửa COT_* trong BoLamSachDuLieu cho khớp."
            )

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        return self._thong_ke_gan_nhat.copy()

    def __repr__(self):
        return (
            f"BoLamSachDuLieu("
            f"thong_ke={self._thong_ke_gan_nhat})"
        )


def lam_sach(df):
    """Làm sạch chung: chuẩn hoá tên cột, cắt khoảng trắng, đổi ô 'rỗng' thành NA,
    bỏ dòng trùng lặp hoàn toàn."""
    d = df.copy()
    d.columns = [_chuan_hoa_khoa(c).replace(" ", "_") for c in d.columns]

    for col in d.columns:
        if d[col].dtype == object or pd.api.types.is_string_dtype(d[col]):
            s = (
                d[col].astype("string")
                .str.normalize("NFC")
                .str.strip()
                .str.replace(r"\s+", " ", regex=True)
            )
            la_trong = s.str.lower().isin(GIA_TRI_TRONG).fillna(False)
            d[col] = s.mask(la_trong)

    return d.drop_duplicates().reset_index(drop=True)


def thong_ke_lam_sach(truoc, sau):
    return {
        "so_dong_truoc": int(len(truoc)),
        "so_dong_sau": int(len(sau)),
        "so_dong_bi_loai": int(len(truoc) - len(sau)),
        "so_o_trong_truoc": int(truoc.isna().sum().sum()),
        "so_o_trong_sau": int(sau.isna().sum().sum()),
        "so_dong_trung_truoc": int(truoc.duplicated().sum()),
        "so_dong_trung_sau": int(sau.duplicated().sum()),
    }