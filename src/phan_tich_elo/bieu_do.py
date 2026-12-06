from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .lop_co_so import LoiCauHinh, ThieuCotError

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class BoVeBieuDo:
    """Quan ly viec dung va luu cac bieu do ket qua phan tich Elo."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao BoVeBieuDo tu doi tuong CauHinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh chua tham so dpi va nguong ve.

        Tra ve:
            Khong tra ve.

        Ngoai le:
            LoiCauHinh: Khi gia tri dpi nho hon 150.
        """
        dpi = getattr(cau_hinh, "dpi", 150)
        if dpi < 150:
            raise LoiCauHinh(f"Gia tri dpi phai >= 150, nhan duoc: {dpi}")
        self._cau_hinh = cau_hinh
        self._dpi = int(dpi)

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiem tra su ton tai cua cac cot bat buoc truoc khi ve."""
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Thieu cac cot can thiet de ve bieu do: {cot_thieu}")

    def ve_suy_giam_sach_luoi(
        self,
        df_tong_hop: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve bieu do cot ket hop duong cho ty le giu sach luoi theo nhom Elo.

        Tham so:
            df_tong_hop: Bang tong hop theo nhom chenh lech Elo.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            ThieuCotError: Khi thieu cot nhom_chenh_lech_elo,
                ty_le_giu_sach_luoi_pct hoac so_tran.
        """
        self._kiem_tra_cot(
            df_tong_hop,
            ["nhom_chenh_lech_elo", "ty_le_giu_sach_luoi_pct", "so_tran"],
        )
        duong_dan_ra = Path(duong_dan_ra)
        duong_dan_ra.parent.mkdir(parents=True, exist_ok=True)

        fig, ax = plt.subplots(figsize=(9, 5))


        # 1. Ve cot (bar) cho ty_le_giu_sach_luoi_pct theo nhom_chenh_lech_elo,
        #    dat ax.set_ylim(bottom=0).
        # 2. Ve them duong (plot) hoac gan nhan ghi chu so tran (n=...) tren tung cot.
        # 3. Dat tieu de, nhan truc x ("Nhom chenh lech Elo (diem Elo)"),
        #    nhan truc y ("Ty le giu sach luoi (%)"), va chu giai (ax.legend()).

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        plt.close(fig)
        return duong_dan_ra

    def ve_loi_the_san_nha_theo_elo(
        self,
        df_san_nha: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve bieu do cot kep so sanh ty le thang san nha va san khach theo Elo.

        Tham so:
            df_san_nha: Bang thong ke loi the san nha theo nhom chenh lech Elo.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            ThieuCotError: Khi thieu cot can thiet trong df_san_nha.
        """
        
        # 1. Xac dinh ten cot ty le thang cua doi cua duoi o san nha va san khach
        #    (khop voi output tu BoPhanTichElo.thong_ke_loi_the_san_nha cua Role 3)
        #    va goi self._kiem_tra_cot(...).
        # 2. Dung np.arange(...) lech do rong cot (width) de ve cot kep (grouped bar).
        # 3. Dat truc tung bat dau tu 0, don vi (%), tieu de, nhan truc, chu giai.
        raise NotImplementedError("Hay hoan thien phuong thuc ve_loi_the_san_nha_theo_elo")

    def ve_so_sanh_theo_giai_dau(
        self,
        df: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve bieu do cot ngang xep hang muc tang loi the san nha (pp) theo giai.

        Tham so:
            df: Bang du lieu chua thong tin giai dau va loi the san nha.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            ThieuCotError: Khi thieu cot can thiet trong df.
        """
        
        # 1. Tong hop/sap xep muc tang loi the san nha (don vi: diem phan tram - pp)
        #    cho cac giai VDQG chau Au.
        # 2. Ve bieu do cot ngang (barh) co tieu de, nhan truc (kem don vi pp), chu giai.
        raise NotImplementedError("Hay hoan thien phuong thuc ve_so_sanh_theo_giai_dau")

    def ve_phan_bo_chenh_lech_elo(
        self,
        df: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve histogram phan bo chenh lech diem Elo giua hai doi.

        Tham so:
            df: Bang du lieu chua cot chenh_lech_elo.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            ThieuCotError: Khi thieu cot chenh_lech_elo.
        """
        self._kiem_tra_cot(df, ["chenh_lech_elo"])
        duong_dan_ra = Path(duong_dan_ra)
        duong_dan_ra.parent.mkdir(parents=True, exist_ok=True)

        fig, ax = plt.subplots(figsize=(8, 4.5))
       
        # Ve ax.hist(...) cho chenh_lech_elo.dropna(), gan nhan truc
        # ("Chenh lech diem Elo (diem Elo)" va "So tran"), tieu de va chu giai.
        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        plt.close(fig)
        return duong_dan_ra


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ham cong khai ve cac bieu do tu DataFrame va luu vao thu_muc_ra.

    Tham so:
        df: Bang du lieu dau vao.
        thu_muc_ra: Thu muc luu cac tep anh .png.

    Tra ve:
        Danh sach cac duong dan Path toi tep .png da tao.

    Ngoai le:
        ThieuCotError: Khi du lieu thieu cot bat buoc de ve bieu do.
    """
    from .cau_hinh import CauHinh

    cau_hinh = CauHinh.mac_dinh()
    bo_ve = BoVeBieuDo(cau_hinh)
    dich = Path(thu_muc_ra)
    dich.mkdir(parents=True, exist_ok=True)

    
    # Goi cac phuong thuc ve cua bo_ve (lưu y: neu df truyen vao la bang du lieu
    # chua qua tong_hop theo nhom thi can chuan bi bang tong hop phu hop truoc
    # khi truyen vao ve_suy_giam_sach_luoi / ve_loi_the_san_nha_theo_elo)
    # va tra ve list[Path] cac tep .png.
    raise NotImplementedError("Hay hoan thien ham cong khai ve_bieu_do")