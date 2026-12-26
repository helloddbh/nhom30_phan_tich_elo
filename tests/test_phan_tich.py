import sys
from pathlib import Path

import pandas as pd
import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from phan_tich_elo.lop_co_so import LoiBangRong, LoiThieuCot
from phan_tich_elo.phan_tich import BoPhanTichElo, tong_hop, tra_loi_cau_hoi

MAU = Path(__file__).parent / "du_lieu_mau"
CAU_HINH = {
    "phan_tich": {
        "moc_chenh_lech_elo": [0, 100, 200, 300, 1000],
        "nhan_nhom_elo": ["0-100", "100-200", "200-300", "300+"],
        "ty_le_khop_toi_thieu": 0.8,
    }
}
def doc_mau():
    return (
        pd.read_csv(MAU / "tran_dau_mau.csv"),
        pd.read_csv(MAU / "elo_mau.csv"),
        pd.read_csv(MAU / "giai_dau_mau.csv"),
    )


def test_ghep_elo_hop_le():
    df_tran, df_elo, df_giai = doc_mau()
    pt = BoPhanTichElo(CAU_HINH)
    ghep = pt.ghep_elo_vao_tran_dau(df_tran, df_elo, df_giai)

    elo_nha = dict(zip(ghep["game_id"], ghep["elo_chu_nha"]))
    elo_khach = dict(zip(ghep["game_id"], ghep["elo_doi_khach"]))

    assert elo_nha[1] == 1900.0
    assert elo_khach[1] == 1550.0

    assert elo_nha[2] == 1520.0
    assert elo_khach[2] == 1950.0

    assert len(pt) == 6
    assert pt.ty_le_khop_elo == 1.0


def test_tong_hop_hop_le():
    df_tran, df_elo, df_giai = doc_mau()
    pt = BoPhanTichElo(CAU_HINH)
    ghep = pt.ghep_elo_vao_tran_dau(df_tran, df_elo, df_giai)

    bang = tong_hop(ghep, ["nhom_chenh_lech_elo"])
    assert bang["so_tran"].sum() == 6
    assert bang["ty_le_giu_sach_luoi"].between(0, 100).all()
    assert bang["ty_le_thang"].between(0, 100).all()
    assert bang["ty_le_hoa"].between(0, 100).all()


def test_tong_hop_thieu_cot():
    df_tran, df_elo, df_giai = doc_mau()
    pt = BoPhanTichElo(CAU_HINH)
    ghep = pt.ghep_elo_vao_tran_dau(df_tran, df_elo, df_giai)

    with pytest.raises(LoiThieuCot):
        tong_hop(ghep, ["cot_khong_ton_tai"])


def test_tra_loi_cau_hoi_hop_le():
    df_tran, df_elo, df_giai = doc_mau()
    pt = BoPhanTichElo(CAU_HINH)
    ghep = pt.ghep_elo_vao_tran_dau(df_tran, df_elo, df_giai)

    ket_qua = tra_loi_cau_hoi(ghep)
    assert ket_qua["tong_so_tran_phan_tich"] == 6
    assert ket_qua["ty_le_thang_cua_duoi_san_nha"] == 50.0
    assert ket_qua["ty_le_thang_cua_duoi_san_khach"] == 50.0


def test_tra_loi_cau_hoi_bang_rong():
    with pytest.raises(LoiBangRong):
        tra_loi_cau_hoi(pd.DataFrame())
