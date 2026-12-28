from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .lop_co_so import LoiBangRong, LoiCauHinh, LoiThieuCot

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
        kich_thuoc = (
            cau_hinh.lay("bieu_do", "kich_thuoc_mac_dinh", [10, 6])
            if hasattr(cau_hinh, "lay")
            else [10, 6]
        )
        if isinstance(kich_thuoc, (list, tuple)) and len(kich_thuoc) == 2:
            self._kich_thuoc_mac_dinh = (float(kich_thuoc[0]), float(kich_thuoc[1]))
        else:
            self._kich_thuoc_mac_dinh = (10.0, 6.0)

    @staticmethod
    def _kiem_tra_cot(df: pd.DataFrame, cac_cot: list[str]) -> None:
        """Kiem tra bang khong rong va du cac cot bat buoc truoc khi ve."""
        if df is None or df.empty:
            raise LoiBangRong("Bang du lieu de ve bieu do bi rong.")
        cot_thieu = [cot for cot in cac_cot if cot not in df.columns]
        if cot_thieu:
            raise LoiThieuCot(f"Thieu cac cot can thiet de ve bieu do: {cot_thieu}")

    @staticmethod
    def _chuan_bi_duong_dan(duong_dan_ra: Path) -> Path:
        """Chuyen sang Path va tao thu muc cha neu chua ton tai."""
        dich = Path(duong_dan_ra)
        dich.parent.mkdir(parents=True, exist_ok=True)
        return dich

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
            LoiBangRong: Khi df_tong_hop rong.
            LoiThieuCot: Khi thieu cot nhom_chenh_lech_elo,
                ty_le_giu_sach_luoi hoac so_tran.
        """
        self._kiem_tra_cot(
            df_tong_hop,
            ["nhom_chenh_lech_elo", "ty_le_giu_sach_luoi", "so_tran"],
        )
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        nhan = df_tong_hop["nhom_chenh_lech_elo"].astype(str).tolist()
        ty_le = df_tong_hop["ty_le_giu_sach_luoi"].astype(float).to_numpy()
        so_tran = df_tong_hop["so_tran"].astype(int).to_numpy()
        x = np.arange(len(nhan))

        fig, ax = plt.subplots(figsize=self._kich_thuoc_mac_dinh)
        cac_cot = ax.bar(
            x,
            ty_le,
            width=0.62,
            color="#4C78A8",
            alpha=0.85,
            label="Tỷ lệ giữ sạch lưới (%)",
        )
        ax.plot(
            x,
            ty_le,
            color="#E45756",
            marker="o",
            linewidth=2.0,
            label="Xu hướng",
        )

        ax.set_xticks(x)
        ax.set_xticklabels(nhan)
        # Giu truc tung bat dau tu 0 de khong gay hieu nham khi so sanh do cao cot
        ax.set_ylim(bottom=0, top=max(10.0, float(np.nanmax(ty_le)) * 1.22))
        ax.set_xlabel("Nhóm chênh lệch Elo (điểm Elo)")
        ax.set_ylabel("Tỷ lệ giữ sạch lưới (%)")
        ax.set_title("Tỷ lệ giữ sạch lưới của đội cửa dưới theo nhóm chênh lệch Elo")
        ax.grid(axis="y", linestyle="--", alpha=0.35)

        khoang_dem = max(0.8, float(np.nanmax(ty_le)) * 0.03)
        for cot, gt, n in zip(cac_cot, ty_le, so_tran):
            ax.text(
                cot.get_x() + cot.get_width() / 2,
                gt + khoang_dem,
                f"{gt:.1f}%\n(n={n:,})",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

        ax.legend()
        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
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
            LoiBangRong: Khi df_san_nha rong.
            LoiThieuCot: Khi thieu cot can thiet trong df_san_nha.
        """
        self._kiem_tra_cot(
            df_san_nha,
            [
                "nhom_chenh_lech_elo",
                "ty_le_thang_san_nha",
                "ty_le_thang_san_khach",
            ],
        )
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        nhan = df_san_nha["nhom_chenh_lech_elo"].astype(str).tolist()
        tl_nha = df_san_nha["ty_le_thang_san_nha"].astype(float).to_numpy()
        tl_khach = df_san_nha["ty_le_thang_san_khach"].astype(float).to_numpy()
        if "chenh_lech_diem_phan_tram" in df_san_nha.columns:
            chenh_lech = df_san_nha["chenh_lech_diem_phan_tram"].astype(float).to_numpy()
        else:
            chenh_lech = tl_nha - tl_khach

        x = np.arange(len(nhan))
        do_rong = 0.36

        fig, ax = plt.subplots(figsize=self._kich_thuoc_mac_dinh)
        ax.bar(
            x - do_rong / 2,
            tl_nha,
            width=do_rong,
            color="#54A24B",
            label="Sân nhà",
        )
        ax.bar(
            x + do_rong / 2,
            tl_khach,
            width=do_rong,
            color="#F58518",
            label="Sân khách",
        )

        gia_tri_max = max(float(np.nanmax(tl_nha)), float(np.nanmax(tl_khach)), 1.0)
        ax.set_ylim(bottom=0, top=gia_tri_max * 1.24)
        khoang_dem = max(0.6, gia_tri_max * 0.03)
        for i, (nha, khach, cl) in enumerate(zip(tl_nha, tl_khach, chenh_lech)):
            dinh = max(nha, khach)
            ax.text(
                i,
                dinh + khoang_dem,
                f"{cl:+.1f} pp",
                ha="center",
                va="bottom",
                fontsize=8.5,
                color="#333333",
            )

        ax.set_xticks(x)
        ax.set_xticklabels(nhan)
        ax.set_xlabel("Nhóm chênh lệch Elo (điểm Elo)")
        ax.set_ylabel("Tỷ lệ thắng của đội cửa dưới (%)")
        ax.set_title("So sánh tỷ lệ thắng sân nhà và sân khách của đội cửa dưới theo Elo")
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.legend()

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
        plt.close(fig)
        return duong_dan_ra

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
            LoiBangRong: Khi df rong.
            LoiThieuCot: Khi thieu cot can thiet trong df.
        """
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        if "chenh_lech_diem_phan_tram" in df.columns and "ten_giai" in df.columns:
            self._kiem_tra_cot(df, ["ten_giai", "chenh_lech_diem_phan_tram"])
            bang = df[["ten_giai", "chenh_lech_diem_phan_tram"]].dropna().copy()
        else:
            self._kiem_tra_cot(df, ["ten_giai", "cua_duoi_san_nha", "cua_duoi_thang"])
            tam = df[["ten_giai", "cua_duoi_san_nha", "cua_duoi_thang"]].dropna().copy()
            nhom = (
                tam.groupby(["ten_giai", "cua_duoi_san_nha"], observed=False)["cua_duoi_thang"]
                .mean()
                .mul(100.0)
                .unstack(fill_value=0.0)
            )
            tl_nha = nhom[True] if True in nhom.columns else 0.0
            tl_khach = nhom[False] if False in nhom.columns else 0.0
            bang = pd.DataFrame(
                {
                    "ten_giai": nhom.index.astype(str),
                    "chenh_lech_diem_phan_tram": (tl_nha - tl_khach).round(2).to_numpy(),
                }
            )

        if bang.empty:
            raise LoiBangRong("Khong co du lieu giai dau hop le de ve bieu do.")

        bang = bang.sort_values("chenh_lech_diem_phan_tram", ascending=True).reset_index(drop=True)
        ten_giai = bang["ten_giai"].astype(str).tolist()
        gia_tri = bang["chenh_lech_diem_phan_tram"].astype(float).to_numpy()
        mau = ["#4C78A8" if v >= 0 else "#E45756" for v in gia_tri]

        fig, ax = plt.subplots(figsize=self._kich_thuoc_mac_dinh)
        cac_thanh = ax.barh(ten_giai, gia_tri, color=mau, label="Lợi thế sân nhà (pp)")
        # Moc 0 phan biet giai co loi the san nha duong (>=0) hay am (<0)
        ax.axvline(0, color="#444444", linewidth=1.0, linestyle="--")

        bien = max(1.0, float(np.nanmax(np.abs(gia_tri))))
        ax.set_xlim(
            left=min(0.0, float(np.nanmin(gia_tri))) - bien * 0.22,
            right=max(0.0, float(np.nanmax(gia_tri))) + bien * 0.25,
        )
        for thanh, v in zip(cac_thanh, gia_tri):
            offset = bien * 0.03
            x_text = v + offset if v >= 0 else v - offset
            ax.text(
                x_text,
                thanh.get_y() + thanh.get_height() / 2,
                f"{v:+.2f} pp",
                va="center",
                ha="left" if v >= 0 else "right",
                fontsize=9,
            )

        ax.set_xlabel("Chênh lệch tỷ lệ thắng sân nhà − sân khách (điểm phần trăm, pp)")
        ax.set_ylabel("Giải đấu")
        ax.set_title("Xếp hạng lợi thế sân nhà của đội cửa dưới theo giải đấu")
        ax.grid(axis="x", linestyle="--", alpha=0.35)
        ax.legend()

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
        plt.close(fig)
        return duong_dan_ra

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
            LoiBangRong: Khi df rong hoac khong co gia tri hop le.
            LoiThieuCot: Khi thieu cot chenh_lech_elo.
        """
        self._kiem_tra_cot(df, ["chenh_lech_elo"])
        du_lieu = df["chenh_lech_elo"].dropna().astype(float)
        if du_lieu.empty:
            raise LoiBangRong("Cot chenh_lech_elo khong co gia tri hop le.")
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        # Chon so cot histogram theo can bac hai so mau, gioi han trong [6, 30]
        so_cot = int(min(30, max(6, np.sqrt(len(du_lieu)))))
        trung_binh = float(du_lieu.mean())
        trung_vi = float(du_lieu.median())

        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        ax.hist(
            du_lieu,
            bins=so_cot,
            color="#72B7B2",
            edgecolor="white",
            alpha=0.9,
            label="Số trận",
        )
        ax.axvline(
            trung_binh,
            color="#E45756",
            linestyle="--",
            linewidth=1.6,
            label=f"Trung bình: {trung_binh:.1f}",
        )
        ax.axvline(
            trung_vi,
            color="#4C78A8",
            linestyle="-.",
            linewidth=1.6,
            label=f"Trung vị: {trung_vi:.1f}",
        )

        ax.set_xlabel("Chênh lệch điểm Elo (điểm Elo)")
        ax.set_ylabel("Số trận")
        ax.set_title("Phân bố chênh lệch điểm Elo giữa hai đội")
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.legend()

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
        plt.close(fig)
        return duong_dan_ra

    def ve_ban_do_nhiet_giai_elo(
        self,
        df: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve ban do nhiet ty le giu sach luoi theo giai dau va nhom chenh lech Elo.

        Tham so:
            df: Bang chi tiet chua ten_giai, nhom_chenh_lech_elo, cua_duoi_giu_sach_luoi
                hoac bang tong hop chua ty_le_giu_sach_luoi.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            LoiBangRong: Khi df rong hoac khong tao duoc ma tran hop le.
            LoiThieuCot: Khi thieu cot can thiet de lap ban do nhiet.
        """
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        if "ty_le_giu_sach_luoi" in df.columns:
            self._kiem_tra_cot(df, ["ten_giai", "nhom_chenh_lech_elo", "ty_le_giu_sach_luoi"])
            bang = df[["ten_giai", "nhom_chenh_lech_elo", "ty_le_giu_sach_luoi"]].dropna().copy()
            ma_tran = bang.pivot_table(
                index="ten_giai",
                columns="nhom_chenh_lech_elo",
                values="ty_le_giu_sach_luoi",
                aggfunc="mean",
                observed=False,
            )
        else:
            self._kiem_tra_cot(df, ["ten_giai", "nhom_chenh_lech_elo", "cua_duoi_giu_sach_luoi"])
            bang = df[["ten_giai", "nhom_chenh_lech_elo", "cua_duoi_giu_sach_luoi"]].dropna().copy()
            ma_tran = (
                bang.pivot_table(
                    index="ten_giai",
                    columns="nhom_chenh_lech_elo",
                    values="cua_duoi_giu_sach_luoi",
                    aggfunc="mean",
                    observed=False,
                )
                * 100.0
            )

        if ma_tran.empty:
            raise LoiBangRong("Khong co du lieu hop le de ve ban do nhiet.")

        nhan_cau_hinh = getattr(self._cau_hinh, "nhan_nhom_elo", None)
        if nhan_cau_hinh:
            thu_tu_cot = [nhan for nhan in nhan_cau_hinh if nhan in ma_tran.columns]
            if thu_tu_cot:
                ma_tran = ma_tran[thu_tu_cot]

        du_lieu_so = ma_tran.to_numpy(dtype=float)
        chieu_cao = max(4.8, 0.72 * len(ma_tran.index) + 2.2)
        fig, ax = plt.subplots(figsize=(self._kich_thuoc_mac_dinh[0], chieu_cao))
        # Neo thang mau bat dau tu 0% de do dam nhat phan anh dung ty le
        anh = ax.imshow(du_lieu_so, cmap="YlGnBu", aspect="auto", vmin=0.0)

        ax.set_xticks(np.arange(len(ma_tran.columns)))
        ax.set_xticklabels([str(c) for c in ma_tran.columns])
        ax.set_yticks(np.arange(len(ma_tran.index)))
        ax.set_yticklabels([str(i) for i in ma_tran.index])

        gt_hop_le = du_lieu_so[~np.isnan(du_lieu_so)]
        # Chon mau chu trang/den dua tren do dam cua o de de doc so lieu
        nguong_mau = float(np.max(gt_hop_le)) * 0.55 if gt_hop_le.size > 0 else 50.0
        for r in range(du_lieu_so.shape[0]):
            for c in range(du_lieu_so.shape[1]):
                val = du_lieu_so[r, c]
                if np.isnan(val):
                    ax.text(c, r, "—", ha="center", va="center", color="#666666", fontsize=9)
                else:
                    mau_chu = "white" if val >= nguong_mau else "#1F2937"
                    ax.text(
                        c, r, f"{val:.1f}%", ha="center", va="center", color=mau_chu, fontsize=9
                    )

        thanh_mau = fig.colorbar(anh, ax=ax)
        thanh_mau.set_label("Tỷ lệ giữ sạch lưới (%)")

        ax.set_xlabel("Nhóm chênh lệch Elo (điểm Elo)")
        ax.set_ylabel("Giải đấu")
        ax.set_title("Bản đồ nhiệt tỷ lệ giữ sạch lưới theo giải đấu và nhóm chênh lệch Elo")

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
        plt.close(fig)
        return duong_dan_ra

    def ve_ban_thua_trung_binh(
        self,
        df_tong_hop: pd.DataFrame,
        duong_dan_ra: Path,
    ) -> Path:
        """Ve bieu do cot so ban thua trung binh cua doi cua duoi theo nhom Elo.

        Tham so:
            df_tong_hop: Bang tong hop chua nhom_chenh_lech_elo, ban_thua_tb, so_tran.
            duong_dan_ra: Duong dan tep .png dau ra.

        Tra ve:
            Duong dan Path toi tep .png da luu.

        Ngoai le:
            LoiBangRong: Khi df_tong_hop rong.
            LoiThieuCot: Khi thieu cot bat buoc trong df_tong_hop.
        """
        self._kiem_tra_cot(
            df_tong_hop,
            ["nhom_chenh_lech_elo", "ban_thua_tb", "so_tran"],
        )
        duong_dan_ra = self._chuan_bi_duong_dan(duong_dan_ra)

        nhan = df_tong_hop["nhom_chenh_lech_elo"].astype(str).tolist()
        ban_thua = df_tong_hop["ban_thua_tb"].astype(float).to_numpy()
        so_tran = df_tong_hop["so_tran"].astype(int).to_numpy()
        x = np.arange(len(nhan))

        fig, ax = plt.subplots(figsize=self._kich_thuoc_mac_dinh)
        cac_cot = ax.bar(
            x,
            ban_thua,
            width=0.62,
            color="#E45756",
            alpha=0.88,
            label="Bàn thua trung bình / trận",
        )
        ax.plot(
            x,
            ban_thua,
            color="#4C78A8",
            marker="o",
            linewidth=2.0,
            label="Xu hướng",
        )

        gt_max = max(0.5, float(np.nanmax(ban_thua)))
        ax.set_ylim(bottom=0, top=gt_max * 1.24)
        khoang_dem = max(0.03, gt_max * 0.03)
        for cot, gt, n in zip(cac_cot, ban_thua, so_tran):
            ax.text(
                cot.get_x() + cot.get_width() / 2,
                gt + khoang_dem,
                f"{gt:.2f}\n(n={n:,})",
                ha="center",
                va="bottom",
                fontsize=8.5,
            )

        ax.set_xticks(x)
        ax.set_xticklabels(nhan)
        ax.set_xlabel("Nhóm chênh lệch Elo (điểm Elo)")
        ax.set_ylabel("Số bàn thua trung bình / trận")
        ax.set_title("Số bàn thua trung bình của đội cửa dưới theo nhóm chênh lệch Elo")
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.legend()

        fig.tight_layout()
        fig.savefig(duong_dan_ra, dpi=self._dpi)
        # Dong figure sau khi luu de giai phong bo nho khi ve nhieu bieu do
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
        LoiBangRong: Khi du lieu dau vao rong.
        LoiThieuCot: Khi du lieu thieu cot bat buoc de ve bieu do.
    """
    from .cau_hinh import CauHinh
    from .phan_tich import BoPhanTichElo

    if df is None or df.empty:
        raise LoiBangRong("Bang du lieu dau vao bi rong.")

    cau_hinh = CauHinh.mac_dinh()
    bo_ve = BoVeBieuDo(cau_hinh)
    bo_phan_tich = BoPhanTichElo(cau_hinh)

    dich = Path(thu_muc_ra)
    dich.mkdir(parents=True, exist_ok=True)

    du_cot = all(cot in df.columns for cot in bo_phan_tich.COT_DAC_TRUNG_DAY_DU)
    du_lieu = df.copy() if du_cot else bo_phan_tich.tao_dac_trung_cua_duoi(df)

    bang_elo = bo_phan_tich.tong_hop_theo_nhom(du_lieu, ["nhom_chenh_lech_elo"])
    bang_san_nha = bo_phan_tich.thong_ke_loi_the_san_nha(du_lieu)

    danh_sach_tep: list[Path] = [
        bo_ve.ve_suy_giam_sach_luoi(bang_elo, dich / "01_suy_giam_sach_luoi.png"),
        bo_ve.ve_loi_the_san_nha_theo_elo(bang_san_nha, dich / "02_loi_the_san_nha_theo_elo.png"),
        bo_ve.ve_phan_bo_chenh_lech_elo(du_lieu, dich / "04_phan_bo_chenh_lech_elo.png"),
        bo_ve.ve_ban_thua_trung_binh(bang_elo, dich / "06_ban_thua_trung_binh.png"),
    ]

    if "ten_giai" in du_lieu.columns and not du_lieu["ten_giai"].isna().all():
        danh_sach_tep.insert(
            2,
            bo_ve.ve_so_sanh_theo_giai_dau(du_lieu, dich / "03_so_sanh_theo_giai_dau.png"),
        )
        bang_giai_elo = bo_phan_tich.tong_hop_theo_nhom(
            du_lieu, ["ten_giai", "nhom_chenh_lech_elo"]
        )
        danh_sach_tep.insert(
            4,
            bo_ve.ve_ban_do_nhiet_giai_elo(
                bang_giai_elo, dich / "05_ban_do_nhiet_giai_elo.png"
            ),
        )

    return danh_sach_tep
