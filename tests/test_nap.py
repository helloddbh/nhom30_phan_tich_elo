"""Kiem thu cac lop va ham trong lop_co_so.py, cau_hinh.py va nap.py."""

import copy
import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from phan_tich_elo.cau_hinh import CauHinh
from phan_tich_elo.lop_co_so import (
    LoiBangRong,
    LoiCauHinh,
    LoiDuLieu,
    LoiTepKhongTonTai,
    LoiThieuCot,
)
from phan_tich_elo.nap import (
    NapAnhXaJson,
    NapElo,
    NapGiaiDau,
    NapTranDau,
    nap_anh_xa_clb,
    nap_du_lieu,
    nap_tat_ca_du_lieu,
)

MAU = Path(__file__).parent / "du_lieu_mau"


def _tao_dict_cau_hinh_mau() -> dict:
    """Tra ve tu dien cau hinh hop le tro toi cac tep mau tuong doi."""
    return {
        "thong_tin_nhom": {
            "nhom": "30",
            "lop": "25KDL1",
            "ten_goi": "phan_tich_elo",
            "thanh_vien": ["25280105"],
            "cau_hoi": "Cau hoi kiem thu?",
        },
        "duong_dan": {
            "raw_games": "tests/du_lieu_mau/raw_games_mau.csv",
            "raw_competitions": "tests/du_lieu_mau/raw_competitions_mau.csv",
            "raw_elo": "tests/du_lieu_mau/raw_elo_mau.csv",
            "anh_xa_clb": "tests/du_lieu_mau/anh_xa_clb_mau.json",
        },
        "loc_du_lieu": {
            "ma_giai_hop_le": ["GB1", "ES1"],
            "nam_bat_dau": 2012,
            "nam_ket_thuc": 2026,
        },
        "phan_tich": {
            "moc_chenh_lech_elo": [0, 100, 200, 1000],
            "nhan_nhom_elo": ["0-100", "100-200", ">200"],
            "ty_le_khop_toi_thieu": 0.85,
        },
        "bieu_do": {"dpi": 150, "kich_thuoc_mac_dinh": [10, 6]},
        "tai_lap": {"seed": 20262},
    }


def test_nap_du_lieu_tran_dau_hop_le() -> None:
    """Ham cong khai nap_du_lieu doc dung tep games CSV mau."""
    df = nap_du_lieu(MAU / "raw_games_mau.csv")
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 2
    assert set(NapTranDau.COT_BAT_BUOC).issubset(df.columns)


def test_nap_du_lieu_giai_dau_hop_le() -> None:
    """Ham cong khai nap_du_lieu doc dung tep competitions CSV mau."""
    df = nap_du_lieu(MAU / "raw_competitions_mau.csv")
    assert len(df) == 2
    assert set(NapGiaiDau.COT_BAT_BUOC).issubset(df.columns)


def test_nap_du_lieu_elo_hop_le() -> None:
    """Ham cong khai nap_du_lieu doc dung tep EloRatings CSV mau."""
    df = nap_du_lieu(MAU / "raw_elo_mau.csv")
    assert len(df) == 2
    assert set(NapElo.COT_BAT_BUOC).issubset(df.columns)


def test_nap_du_lieu_json_hop_le() -> None:
    """Ham cong khai nap_du_lieu doc dung tep anh xa JSON thanh DataFrame."""
    df = nap_du_lieu(MAU / "anh_xa_clb_mau.json")
    assert len(df) == 2
    assert list(df.columns) == ["ten_goc", "ten_chuan"]

    tu_dien = nap_anh_xa_clb(MAU / "anh_xa_clb_mau.json")
    assert tu_dien["Arsenal FC"] == "Arsenal"


def test_nap_du_lieu_ten_tep_khac_cung_luoc_do(tmp_path: Path) -> None:
    """Tep khac ten nhung cung luoc do cot van nap thanh cong."""
    tep_moi = tmp_path / "du_lieu_bat_ky_123.csv"
    tep_moi.write_text(
        (MAU / "raw_elo_mau.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    df = nap_du_lieu(tep_moi)
    assert len(df) == 2
    assert "elo" in df.columns


def test_nap_du_lieu_tep_khong_ton_tai(tmp_path: Path) -> None:
    """Duong dan khong ton tai phai phat ra LoiTepKhongTonTai."""
    with pytest.raises(LoiTepKhongTonTai):
        nap_du_lieu(tmp_path / "khong_ton_tai.csv")


def test_nap_du_lieu_tep_rong_0_byte(tmp_path: Path) -> None:
    """Tep CSV rong 0 byte phai phat ra LoiBangRong."""
    tep_rong = tmp_path / "rong.csv"
    tep_rong.write_text("", encoding="utf-8")
    with pytest.raises(LoiBangRong):
        nap_du_lieu(tep_rong)


def test_nap_du_lieu_bang_rong_chi_co_tieu_de(tmp_path: Path) -> None:
    """Tep CSV chi co dong tieu de, khong co dong du lieu phai phat ra LoiBangRong."""
    tep_tieu_de = tmp_path / "elo_rong.csv"
    tep_tieu_de.write_text("date,club,country,elo\n", encoding="utf-8")
    with pytest.raises(LoiBangRong):
        nap_du_lieu(tep_tieu_de)


def test_nap_du_lieu_thieu_cot_bat_buoc(tmp_path: Path) -> None:
    """Tep CSV thieu cot bat buoc phai phat ra LoiThieuCot."""
    tep_thieu = tmp_path / "elo_thieu_cot.csv"
    tep_thieu.write_text("date,club,country\n2024-01-01,Arsenal,ENG\n", encoding="utf-8")
    with pytest.raises(LoiThieuCot):
        nap_du_lieu(tep_thieu)


def test_nap_du_lieu_json_sai_cu_phap_va_rong(tmp_path: Path) -> None:
    """Tep JSON loi cu phap phat ra LoiDuLieu, tu dien rong phat ra LoiBangRong."""
    tep_loi = tmp_path / "sai.json"
    tep_loi.write_text("{sai cu phap", encoding="utf-8")
    with pytest.raises(LoiDuLieu):
        nap_du_lieu(tep_loi)

    tep_rong = tmp_path / "rong.json"
    tep_rong.write_text("{}", encoding="utf-8")
    with pytest.raises(LoiBangRong):
        nap_du_lieu(tep_rong)


def test_nguon_du_lieu_phuong_thuc_dac_biet_va_property() -> None:
    """Kiem tra __eq__, __repr__ va cac @property cua NguonDuLieu."""
    n1 = NapElo(MAU / "raw_elo_mau.csv")
    n2 = NapElo(MAU / "raw_elo_mau.csv")
    n3 = NapAnhXaJson(MAU / "anh_xa_clb_mau.json")

    assert n1 == n2
    assert n1 != n3
    assert n1.duong_dan == MAU / "raw_elo_mau.csv"
    assert n1.cot_bat_buoc == NapElo.COT_BAT_BUOC
    assert "NapElo" in repr(n1)


def test_nap_tat_ca_du_lieu_tu_cau_hinh_mau() -> None:
    """Ham nap_tat_ca_du_lieu nap du 3 bang theo duong dan trong CauHinh."""
    ch = CauHinh(_tao_dict_cau_hinh_mau())
    ket_qua = nap_tat_ca_du_lieu(ch)

    assert set(ket_qua.keys()) == {"tran_dau", "giai_dau", "elo"}
    assert all(len(df) == 2 for df in ket_qua.values())


def test_cau_hinh_mac_dinh_hop_le() -> None:
    """CauHinh.mac_dinh() doc thanh cong cau_hinh.yaml o thu muc goc."""
    ch = CauHinh.mac_dinh()
    assert ch.dpi >= 150
    assert ch.nam_bat_dau <= ch.nam_ket_thuc
    assert len(ch.ma_giai_hop_le) == 7
    assert "CauHinh(" in repr(ch)


def test_cau_hinh_tham_so_khong_hop_le() -> None:
    """CauHinh phat ra LoiCauHinh khi dpi thap, nam nguoc hoac duong dan tuyet doi."""
    du_lieu_dpi = copy.deepcopy(_tao_dict_cau_hinh_mau())
    du_lieu_dpi["bieu_do"]["dpi"] = 72
    with pytest.raises(LoiCauHinh):
        CauHinh(du_lieu_dpi)

    du_lieu_nam = copy.deepcopy(_tao_dict_cau_hinh_mau())
    du_lieu_nam["loc_du_lieu"]["nam_bat_dau"] = 2027
    with pytest.raises(LoiCauHinh):
        CauHinh(du_lieu_nam)

    du_lieu_abs = copy.deepcopy(_tao_dict_cau_hinh_mau())
    du_lieu_abs["duong_dan"]["raw_games"] = str(Path.cwd().resolve() / "games.csv")
    with pytest.raises(LoiCauHinh):
        CauHinh(du_lieu_abs)
