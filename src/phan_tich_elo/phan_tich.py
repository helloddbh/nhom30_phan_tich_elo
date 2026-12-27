"""Mo-dun hop nhat du lieu Elo va thong ke mo ta doi cua duoi."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
import pandas as pd
import yaml

from .cau_hinh import CauHinh

from .lop_co_so import (
    LoiBangRong,
    LoiCauHinh,
    LoiDuLieu,
    LoiGhepBang,
    LoiThieuCot,
)

LOGGER = logging.getLogger(__name__)
DUONG_DAN_CAU_HINH_MAC_DINH = Path("cau_hinh.yaml")


class BoPhanTichElo:
    """Lop hop nhat du lieu tran dau voi diem Elo va tinh thong ke mo ta."""

    COT_TRAN_DAU = [
        "game_id",
        "ngay_thi_dau",
        "ma_giai",
        "mua_giai",
        "doi_nha_chuan",
        "doi_khach_chuan",
        "ban_thang_nha",
        "ban_thang_khach",
    ]
    COT_GIAI_DAU = ["ma_giai", "ten_giai"]
    COT_ELO = ["ngay_elo", "ten_clb_chuan", "diem_elo"]
    COT_DAC_TRUNG_CO_BAN = [
        "elo_chu_nha",
        "elo_doi_khach",
        "ban_thang_nha",
        "ban_thang_khach",
    ]
    COT_DAC_TRUNG_DAY_DU = [
        "chenh_lech_elo",
        "nhom_chenh_lech_elo",
        "cua_duoi_san_nha",
        "cua_duoi_giu_sach_luoi",
        "cua_duoi_thang",
        "cua_duoi_hoa",
        "ban_thua_cua_duoi",
    ]

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bo phan tich tu cau hinh."""
        self.cau_hinh = cau_hinh
        if isinstance(cau_hinh, CauHinh):
            moc_elo = cau_hinh.moc_chenh_lech_elo
            nhan_elo = cau_hinh.nhan_nhom_elo
            ty_le_min = cau_hinh.ty_le_khop_toi_thieu
        elif isinstance(cau_hinh, dict):
            nhom_pt = cau_hinh.get("phan_tich")
            if not isinstance(nhom_pt, dict):
                raise LoiCauHinh("thieu nhom 'phan_tich' trong cau hinh")
            moc_elo = nhom_pt.get("moc_chenh_lech_elo")
            nhan_elo = nhom_pt.get("nhan_nhom_elo")
            ty_le_min = nhom_pt.get("ty_le_khop_toi_thieu")
        else:
            raise LoiCauHinh("cau_hinh phai la CauHinh hoac dict")
        if ( not isinstance(moc_elo, list) or not isinstance(nhan_elo, list) or len(moc_elo) != len(nhan_elo) + 1):
            raise LoiCauHinh("sai cac dieu kien o muc ghep elo")
        else:
            self.moc_chenh_lech_elo = [float (x) for x in moc_elo]
            self.nhan_nhom_elo = [str(x) for x in nhan_elo]
        for i in range(len(moc_elo) - 1): 
            if moc_elo[i+1] <= moc_elo[i]: 
                raise LoiCauHinh("moc elo chua sap tang dan")
        if not isinstance(ty_le_min, (float, int)) or not (0 < ty_le_min <=1): raise LoiCauHinh("ty le khop toi thieu khong hop le")
        else: self.ty_le_khop_toi_thieu = float(ty_le_min)
        
        self._df_ket_qua = None
        self._so_tran_truoc_ghep = 0
        self._so_tran_sau_ghep = 0
            

    def __len__(self) -> int:
        """Tra ve so tran dau hop le hien dang luu."""
        if self._df_ket_qua is None:
            return 0
        return len(self._df_ket_qua)

    def __repr__(self) -> str:
        """Tra ve chuoi tom tat trang thai bo phan tich."""
        return f"BoPhanTichElo(so_tran={len(self)}, " f"ty_le_khop_elo={self.ty_le_khop_elo:.4f})"

    @property
    def ty_le_khop_elo(self) -> float:
        """Tra ve ty le tran dau ghep thanh cong diem Elo (0.0 - 1.0)."""
        return (self._so_tran_sau_ghep / self._so_tran_truoc_ghep) if self._so_tran_truoc_ghep != 0 else 0.0

    @property
    def du_lieu_hop_nhat(self) -> pd.DataFrame:
        if self._df_ket_qua is None:
            raise LoiBangRong("chua co du lieu hop nhat")  
        else: return self._df_ket_qua.copy()

    @staticmethod
    def xac_dinh_ket_qua_cua_duoi(df: pd.DataFrame) -> pd.DataFrame:
        """Xac dinh vi tri san va ket qua thi dau cua doi cua duoi."""
        cot_thieu = [cot for cot in BoPhanTichElo.COT_DAC_TRUNG_CO_BAN  if cot not in df.columns]
            #COT_DAC_TRUNG_CO_BAN = elo_chu_nha, elo_doi_khach, ban_thang_nha, ban_thang_khach        
        if cot_thieu:
            raise LoiThieuCot(f"Thieu cot bat buoc: {', '.join(cot_thieu)}")
        
        ket_qua = df.copy()
        ket_qua["cua_duoi_san_nha"] = ket_qua["elo_chu_nha"] < ket_qua["elo_doi_khach"]
        
        ban_thang_cua_duoi = np.where(ket_qua["cua_duoi_san_nha"], ket_qua["ban_thang_nha"], ket_qua["ban_thang_khach"])
        ket_qua["ban_thua_cua_duoi"] = np.where(ket_qua["cua_duoi_san_nha"], ket_qua["ban_thang_khach"], ket_qua["ban_thang_nha"]).astype(int)
        
        ket_qua["cua_duoi_giu_sach_luoi"] = (ket_qua["ban_thua_cua_duoi"] == 0)
        
        ket_qua["cua_duoi_thang"] = (ban_thang_cua_duoi > ket_qua["ban_thua_cua_duoi"])
        
        ket_qua["cua_duoi_hoa"] = (ban_thang_cua_duoi == ket_qua["ban_thua_cua_duoi"])
        return ket_qua

    def ghep_elo_vao_tran_dau(
        self,
        df_tran: pd.DataFrame,
        df_elo: pd.DataFrame,
        df_giai: pd.DataFrame,
    ) -> pd.DataFrame:
        """Ghep ten giai dau va diem Elo gan nhat truoc ngay thi dau."""
        for bang, ds_cot in [(df_tran, self.COT_TRAN_DAU), (df_elo, self.COT_ELO), (df_giai, self.COT_GIAI_DAU)]:
            if bang is None or bang.empty:
                raise LoiBangRong("Bang du lieu dau vao bi rong")
            cot_thieu = [cot for cot in ds_cot if cot not in bang.columns]
            if cot_thieu:
                raise LoiThieuCot(f"Thieu cot bat buoc: {', '.join(cot_thieu)}")

        ghep = df_tran.copy()
        elo = df_elo[self.COT_ELO].copy()
        self._so_tran_truoc_ghep = len(ghep)

        tra_giai = dict(zip(df_giai["ma_giai"], df_giai["ten_giai"]))
        ghep["ten_giai"] = ghep["ma_giai"].map(tra_giai)

        ghep["ngay_thi_dau"] = pd.to_datetime(ghep["ngay_thi_dau"], errors="coerce")
        ghep = ghep.dropna(subset=["ngay_thi_dau"])
        ghep = ghep.sort_values("ngay_thi_dau").reset_index(drop=True)

        elo["ngay_elo"] = pd.to_datetime(elo["ngay_elo"], errors="coerce")
        elo = elo.dropna(subset=["ngay_elo", "diem_elo"])
        elo = elo.sort_values("ngay_elo").reset_index(drop=True)

        for cot_doi, cot_elo_moi in [("doi_nha_chuan", "elo_chu_nha"), ("doi_khach_chuan", "elo_doi_khach")]:
            ghep = ghep.sort_values("ngay_thi_dau").reset_index(drop=True)
            ghep = pd.merge_asof(
                ghep, elo, left_on="ngay_thi_dau", right_on="ngay_elo",
                left_by=cot_doi, right_by="ten_clb_chuan", 
                direction="backward",
            )
            ghep = ghep.rename(columns={"diem_elo": cot_elo_moi})
            ghep = ghep.drop(columns=["ngay_elo", "ten_clb_chuan"])

        ghep = ghep.dropna(subset=["elo_chu_nha", "elo_doi_khach"]).reset_index(drop=True)
        self._so_tran_sau_ghep = len(ghep)
        self._df_ket_qua = ghep

        if self.ty_le_khop_elo < self.ty_le_khop_toi_thieu:
            raise LoiGhepBang(f"Ty le khop elo {self.ty_le_khop_elo:.2%} thap hon nguong {self.ty_le_khop_toi_thieu:.2%}.")

        return ghep



    def tao_dac_trung_cua_duoi(self, df_hop_nhat: pd.DataFrame) -> pd.DataFrame:
        """Tao cac cot chenh lech Elo va ket qua doi cua duoi."""
        if df_hop_nhat is None or df_hop_nhat.empty:
            raise LoiBangRong("Bang hop nhat bi trong")
        cot_thieu = []
        for cot in BoPhanTichElo.COT_DAC_TRUNG_CO_BAN:
        #COT_DAC_TRUNG_CO_BAN = elo_chu_nha, elo_doi_khach, ban_thang_nha, ban_thang_khach        
            if cot not in df_hop_nhat.columns:
                 cot_thieu.append(cot)
        if cot_thieu:
            raise LoiThieuCot(f"Thieu cot bat buoc: {', '.join(cot_thieu)}")
        df = df_hop_nhat.copy()
        df= df.dropna(subset=self.COT_DAC_TRUNG_CO_BAN)
        df = df[df["elo_chu_nha"] != df["elo_doi_khach"]].copy()
        if df.empty:
            raise LoiBangRong("Bang hop nhat bi trong")
        df["chenh_lech_elo"] = (df["elo_chu_nha"] - df["elo_doi_khach"]).abs()
        df["nhom_chenh_lech_elo"] = pd.cut(df["chenh_lech_elo"], bins=self.moc_chenh_lech_elo, labels=self.nhan_nhom_elo, include_lowest=False,)
        df = self.xac_dinh_ket_qua_cua_duoi(df).reset_index(drop = True)
        self._df_ket_qua = df 
        return df
        

    def tong_hop_theo_nhom(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop thong ke mo ta doi cua duoi theo cac cot chi dinh."""
        if not theo:
            raise LoiThieuCot("Danh sach cot gom nhom khong duoc rong.")
        if df is None or df.empty:
            raise LoiBangRong("Bang du lieu dau vao bi rong.")
        du_cot = all(cot in df.columns for cot in self.COT_DAC_TRUNG_DAY_DU)
        du_lieu = df.copy() if du_cot else self.tao_dac_trung_cua_duoi(df)
        for cot in theo:
            if cot not in du_lieu.columns:
                raise LoiThieuCot(f"Thieu cot gom nhom: {cot}")
            if du_lieu[cot].isna().all():
                raise LoiBangRong(f"Cot gom nhom '{cot}' toan gia tri thieu.")
        if "nhom_chenh_lech_elo" in theo:
            nhan_co_san = list(du_lieu["nhom_chenh_lech_elo"].dropna().unique())
            thu_tu = [n for n in self.nhan_nhom_elo if n in nhan_co_san]
            for n in nhan_co_san:
                if n not in thu_tu:
                    thu_tu.append(n)
            du_lieu["nhom_chenh_lech_elo"] = pd.Categorical(
                du_lieu["nhom_chenh_lech_elo"].astype(object), categories=thu_tu, ordered=True)
        dong_ket_qua = []
        for khoa, nhom_df in du_lieu.groupby(theo, observed = False):
            if nhom_df.empty:
                continue
            so_tran = len(nhom_df)
            dong = {}
            if len(theo) == 1:
                dong[theo[0]] = khoa[0] if isinstance(khoa, tuple) else khoa
            else:
                for ten_cot, gia_tri in zip(theo, khoa):
                    dong[ten_cot] = gia_tri
            dong["so_tran"] = so_tran
            dong["ty_le_giu_sach_luoi"] = round(float(nhom_df["cua_duoi_giu_sach_luoi"].sum()) / so_tran * 100, 2)
            dong["ty_le_thang"] = round(float(nhom_df["cua_duoi_thang"].sum()) / so_tran * 100, 2)
            dong["ty_le_hoa"] = round(float(nhom_df["cua_duoi_hoa"].sum()) / so_tran * 100, 2)
            dong["ban_thua_tb"] = round(float(nhom_df["ban_thua_cua_duoi"].sum()) / so_tran, 2)
            dong["chenh_lech_elo_tb"] = round(float(nhom_df["chenh_lech_elo"].sum()) / so_tran, 2)

            dong_ket_qua.append(dong)

        return pd.DataFrame(dong_ket_qua)

    def thong_ke_loi_the_san_nha(self, df: pd.DataFrame) -> pd.DataFrame:
        """So sanh ty le thang san nha vs san khach theo nhom Elo."""
        bang = self.tong_hop_theo_nhom(df, ["nhom_chenh_lech_elo", "cua_duoi_san_nha"])

        tra_cuu = {}
        for nhom, cd_san_nha, so_tran, tl_thang in zip(
            bang["nhom_chenh_lech_elo"],
            bang["cua_duoi_san_nha"],
            bang["so_tran"],
            bang["ty_le_thang"],
        ):
            tra_cuu[(nhom, bool(cd_san_nha))] = (int(so_tran), float(tl_thang))

        ds_nhom = list(self.nhan_nhom_elo)
        for nhom in bang["nhom_chenh_lech_elo"].unique():
            if nhom not in ds_nhom:
                ds_nhom.append(nhom)

        dong_ket_qua = []
        for nhom in ds_nhom:
            so_tran_nha, tl_nha = tra_cuu.get((nhom, True), (0, 0.0))
            so_tran_khach, tl_khach = tra_cuu.get((nhom, False), (0, 0.0))
            if so_tran_nha == 0 and so_tran_khach == 0:
                continue
            dong_ket_qua.append(
                {
                    "nhom_chenh_lech_elo": nhom,
                    "so_tran_san_nha": so_tran_nha,
                    "so_tran_san_khach": so_tran_khach,
                    "ty_le_thang_san_nha": tl_nha,
                    "ty_le_thang_san_khach": tl_khach,
                    "chenh_lech_diem_phan_tram": round(tl_nha - tl_khach, 2),
                }
            )
        return pd.DataFrame(dong_ket_qua)

    def tra_loi_cau_hoi_nghien_cuu(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac chi so chinh tra loi cau hoi nghien cuu."""
        if df is None or df.empty:
            raise LoiBangRong("Thieu du lieu dau vao.")
        du_cot = all(cot in df.columns for cot in self.COT_DAC_TRUNG_DAY_DU)
        du_lieu = df.copy() if du_cot else self.tao_dac_trung_cua_duoi(df)
        
        bang_elo = self.tong_hop_theo_nhom(du_lieu, ["nhom_chenh_lech_elo"])
        ds_sach_luoi = list(bang_elo["ty_le_giu_sach_luoi"])
        sach_luoi_thap_nhat = float(ds_sach_luoi[0])
        sach_luoi_cao_nhat = float(ds_sach_luoi[-1])
        muc_giam_sach_luoi = round(sach_luoi_thap_nhat - sach_luoi_cao_nhat, 2)
        
        bang_sn = self.tong_hop_theo_nhom(du_lieu, ["cua_duoi_san_nha"])
        tra_san = dict(zip(bang_sn["cua_duoi_san_nha"], bang_sn["ty_le_thang"]))
        tl_nha = float(tra_san.get(True, 0.0))
        tl_khach = float(tra_san.get(False, 0.0))
        muc_tang_san_nha = round(tl_nha - tl_khach, 2)

        giai_cao_nhat = "Khong xac dinh"
        if "ten_giai" in du_lieu.columns and not du_lieu["ten_giai"].isna().all():
            bang_giai = self.tong_hop_theo_nhom(du_lieu, ["ten_giai", "cua_duoi_san_nha"])
            tra_giai = {}
            for ten, san_nha, tl_thang in zip(
                bang_giai["ten_giai"],
                bang_giai["cua_duoi_san_nha"],
                bang_giai["ty_le_thang"],
            ):
                tra_giai[(ten, bool(san_nha))] = float(tl_thang)

            loi_the_cao_nhat = None
            for ten in bang_giai["ten_giai"].unique():
                hieu_so = tra_giai.get((ten, True), 0.0) - tra_giai.get((ten, False), 0.0)
                if loi_the_cao_nhat is None or hieu_so > loi_the_cao_nhat:
                    loi_the_cao_nhat = hieu_so
                    giai_cao_nhat = str(ten)
        return {
            "tong_so_tran_phan_tich": len(du_lieu),
            "ty_le_sach_luoi_nhom_thap_nhat": sach_luoi_thap_nhat,
            "ty_le_sach_luoi_nhom_cao_nhat": sach_luoi_cao_nhat,
            "muc_giam_sach_luoi": muc_giam_sach_luoi,
            "ty_le_thang_cua_duoi_san_nha": tl_nha,
            "ty_le_thang_cua_duoi_san_khach": tl_khach,
            "muc_tang_loi_the_san_nha": muc_tang_san_nha,
            "giai_dau_loi_the_san_nha_cao_nhat": giai_cao_nhat,
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop thong ke mo ta theo danh sach cot chi dinh."""
    bo_phan_tich = BoPhanTichElo(CauHinh.mac_dinh())
    return bo_phan_tich.tong_hop_theo_nhom(df, theo )
    


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac con so chinh tra loi cau hoi phan tich cua do an."""
    bo_phan_tich = BoPhanTichElo(CauHinh.mac_dinh())
    return bo_phan_tich.tra_loi_cau_hoi_nghien_cuu(df)

