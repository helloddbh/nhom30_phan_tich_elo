import pandas as pd
import unicodedata
from src.phan_tich_elo.cau_hinh import CauHinh

class BoLamSachDuLieu:

    def __init__(self, cau_hinh: CauHinh):
        self.cau_hinh = cau_hinh
        self.thong_ke_gan_nhat = {}

    @staticmethod
    def chuan_hoa_ten_clb(
        ten: str,
        tu_dien_anh_xa: dict[str, str] | None = None
    ) -> str:
        pass

    def lam_sach_giai_dau(
        self,
        df_giai: pd.DataFrame
    ) -> pd.DataFrame:
        pass

    def lam_sach_tran_dau(
        self,
        df_tran: pd.DataFrame,
        ma_giai_hop_le: set[str]
    ) -> pd.DataFrame:
        pass

    def lam_sach_elo( 
        self, 
        df_elo: pd.DataFrame
    ) -> pd.DataFrame:
        pass

    def lam_sach_tong_the(
        self, 
        df: pd.DataFrame
        ) -> pd.DataFrame:
        pass

    def tinh_thong_ke_lam_sach(
        self,
        truoc: pd.DataFrame, 
        sau: pd.DataFrame
    ) -> dict[str, int]:
        pass

    @property
    def thong_ke_gan_nhat(self) -> dict[str, int]:
        return self._thong_ke_gan_nhat.copy()

    def __repr__(self):
        return (
            f"BoLamSachDuLieu("
            f"thong_ke={self._thong_ke_gan_nhat})"
        )

def lam_sach(df):
    pass

def thong_ke_lam_sach(truoc,sau):
    pass