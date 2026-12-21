"""Kiem thu cac lop va ham ve bieu do trong src/phan_tich_elo/bieu_do.py."""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from phan_tich_elo.bieu_do import BoVeBieuDo, ve_bieu_do
from phan_tich_elo.cau_hinh import CauHinh
from phan_tich_elo.lop_co_so import LoiBangRong, LoiCauHinh, LoiThieuCot
from phan_tich_elo.phan_tich import BoPhanTichElo

MAU = Path(__file__).parent / "du_lieu_mau"
CAU_HINH_DICT = {
    "phan_tich": {
        "moc_chenh_lech_elo": [0, 100, 200, 300, 1000],
        "nhan_nhom_elo": ["0-100", "100-200", "200-300", "300+"],
        "ty_le_khop_toi_thieu": 0.8,
    }
}


def _tao_du_lieu_dac_trung() -> tuple[BoPhanTichElo, pd.DataFrame]:
    """Doc du lieu mau, ghep Elo va tao cac cot dac trung doi cua duoi."""
    df_tran = pd.read_csv(MAU / "tran_dau_mau.csv")
    df_elo = pd.read_csv(MAU / "elo_mau.csv")
    df_giai = pd.read_csv(MAU / "giai_dau_mau.csv")
    pt = BoPhanTichElo(CAU_HINH_DICT)
    ghep = pt.ghep_elo_vao_tran_dau(df_tran, df_elo, df_giai)
    return pt, pt.tao_dac_trung_cua_duoi(ghep)


def _tao_bo_ve() -> BoVeBieuDo:
    """Khoi tao BoVeBieuDo tu cau hinh mac dinh cau_hinh.yaml."""
    return BoVeBieuDo(CauHinh.mac_dinh())


def test_ve_bieu_do_tao_du_6_hinh(tmp_path: Path) -> None:
    """Kiem tra ham cong khai ve_bieu_do sinh du 6 tep PNG hop le."""
    _, df_dt = _tao_du_lieu_dac_trung()
    danh_sach = ve_bieu_do(df_dt, tmp_path)

    assert len(danh_sach) == 6
    for duong_dan in danh_sach:
        assert duong_dan.exists()
        assert duong_dan.suffix == ".png"
        assert duong_dan.stat().st_size > 0


def test_ve_bieu_do_khong_co_ten_giai(tmp_path: Path) -> None:
    """Khi thieu cot ten_giai van ve duoc 4 bieu do khong phu thuoc giai dau."""
    _, df_dt = _tao_du_lieu_dac_trung()
    df_khong_giai = df_dt.drop(columns=["ten_giai"])
    danh_sach = ve_bieu_do(df_khong_giai, tmp_path)

    assert len(danh_sach) == 4
    assert all(p.exists() and p.stat().st_size > 0 for p in danh_sach)


def test_ve_bieu_do_bang_rong(tmp_path: Path) -> None:
    """Truyen DataFrame rong phai phat ra LoiBangRong."""
    with pytest.raises(LoiBangRong):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_thieu_cot(tmp_path: Path) -> None:
    """Thieu cot bat buoc phai phat ra LoiThieuCot."""
    df_sai = pd.DataFrame({"game_id": [1, 2], "foo": [3, 4]})
    with pytest.raises(LoiThieuCot):
        ve_bieu_do(df_sai, tmp_path)


def test_ve_suy_giam_sach_luoi_hop_le(tmp_path: Path) -> None:
    """Ve bieu do suy giam giu sach luoi tu bang tong hop theo Elo."""
    pt, df_dt = _tao_du_lieu_dac_trung()
    bang_elo = pt.tong_hop_theo_nhom(df_dt, ["nhom_chenh_lech_elo"])
    ra = _tao_bo_ve().ve_suy_giam_sach_luoi(bang_elo, tmp_path / "sach_luoi.png")

    assert ra.exists() and ra.stat().st_size > 0


def test_ve_suy_giam_sach_luoi_thieu_cot(tmp_path: Path) -> None:
    """Thieu cot trong bang tong hop phai phat ra LoiThieuCot."""
    df_sai = pd.DataFrame({"nhom_chenh_lech_elo": ["0-100"], "so_tran": [5]})
    with pytest.raises(LoiThieuCot):
        _tao_bo_ve().ve_suy_giam_sach_luoi(df_sai, tmp_path / "loi.png")


def test_ve_loi_the_san_nha_theo_elo_hop_le(tmp_path: Path) -> None:
    """Ve bieu do cot kep loi the san nha theo nhom Elo."""
    pt, df_dt = _tao_du_lieu_dac_trung()
    bang_sn = pt.thong_ke_loi_the_san_nha(df_dt)
    ra = _tao_bo_ve().ve_loi_the_san_nha_theo_elo(bang_sn, tmp_path / "san_nha.png")

    assert ra.exists() and ra.stat().st_size > 0


def test_ve_so_sanh_theo_giai_dau_hop_le(tmp_path: Path) -> None:
    """Ve bieu do cot ngang xep hang loi the san nha theo giai dau."""
    _, df_dt = _tao_du_lieu_dac_trung()
    ra = _tao_bo_ve().ve_so_sanh_theo_giai_dau(df_dt, tmp_path / "giai_dau.png")

    assert ra.exists() and ra.stat().st_size > 0


def test_ve_phan_bo_chenh_lech_elo_cot_toan_thieu(tmp_path: Path) -> None:
    """Cot chenh_lech_elo toan gia tri thieu phai phat ra LoiBangRong."""
    df_thieu = pd.DataFrame({"chenh_lech_elo": [None, None]})
    with pytest.raises(LoiBangRong):
        _tao_bo_ve().ve_phan_bo_chenh_lech_elo(df_thieu, tmp_path / "phan_bo.png")


def test_ve_ban_do_nhiet_giai_elo_hop_le(tmp_path: Path) -> None:
    """Ve ban do nhiet ty le giu sach luoi theo giai dau va nhom Elo."""
    pt, df_dt = _tao_du_lieu_dac_trung()
    bang_giai_elo = pt.tong_hop_theo_nhom(df_dt, ["ten_giai", "nhom_chenh_lech_elo"])
    ra = _tao_bo_ve().ve_ban_do_nhiet_giai_elo(bang_giai_elo, tmp_path / "heatmap.png")

    assert ra.exists() and ra.stat().st_size > 0


def test_ve_ban_thua_trung_binh_hop_le(tmp_path: Path) -> None:
    """Ve bieu do so ban thua trung binh cua doi cua duoi theo nhom Elo."""
    pt, df_dt = _tao_du_lieu_dac_trung()
    bang_elo = pt.tong_hop_theo_nhom(df_dt, ["nhom_chenh_lech_elo"])
    ra = _tao_bo_ve().ve_ban_thua_trung_binh(bang_elo, tmp_path / "ban_thua.png")

    assert ra.exists() and ra.stat().st_size > 0


def test_bo_ve_bieu_do_dpi_khong_hop_le() -> None:
    """Khoi tao BoVeBieuDo voi dpi < 150 phai phat ra LoiCauHinh."""

    class _CauHinhDpiThap:
        dpi = 72

    with pytest.raises(LoiCauHinh):
        BoVeBieuDo(_CauHinhDpiThap())
