"""Kiểm thử BoLamSachDuLieu và hai hàm công khai lam_sach, thong_ke_lam_sach."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

# Cho phép `from src....` khi chạy pytest từ bất kỳ thư mục nào
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.phan_tich_elo.lam_sach import (  # noqa: E402
    BoLamSachDuLieu,
    LoiBangRong,
    LoiThieuCot,
    lam_sach,
    thong_ke_lam_sach,
)

DU_LIEU_MAU = Path(__file__).resolve().parent / "du_lieu_mau"


def doc_mau(ten_tep: str, **kwargs) -> pd.DataFrame:
    return pd.read_csv(DU_LIEU_MAU / ten_tep, **kwargs)


@pytest.fixture
def bo() -> BoLamSachDuLieu:
    """Bộ làm sạch với từ điển ánh xạ nhỏ, không phụ thuộc cau_hinh.yaml."""
    cau_hinh = SimpleNamespace(anh_xa_clb={"Manchester City": "Man City"})
    return BoLamSachDuLieu(cau_hinh)


@pytest.fixture
def mau_chung() -> pd.DataFrame:
    # dtype=str + keep_default_na=False: giữ nguyên ô rỗng và 'N/A' để kiểm thử ô thiếu dạng chữ
    return doc_mau("mau_chung.csv", dtype=str, keep_default_na=False)


# ----------------------------------------------------------------------
# 1. Dữ liệu thường + tính bất biến
# ----------------------------------------------------------------------
def test_lam_sach_du_lieu_thuong(bo, mau_chung):
    goc = mau_chung.copy(deep=True)

    ket_qua_1 = lam_sach(mau_chung)
    ket_qua_2 = lam_sach(mau_chung)

    # không sửa df gốc
    pd.testing.assert_frame_equal(mau_chung, goc)
    # gọi 2 lần ra kết quả bằng nhau
    pd.testing.assert_frame_equal(ket_qua_1, ket_qua_2)

    # 7 dòng, trừ 1 dòng trùng hoàn toàn
    assert len(ket_qua_1) == 6
    # khoảng trắng đã được cắt, 'N/A' thành ô thiếu, ngày đã đổi kiểu
    assert "Liverpool" in set(ket_qua_1["clb"].dropna())
    assert "Chelsea" in set(ket_qua_1["clb"].dropna())
    assert ket_qua_1["clb"].isna().sum() == 1
    assert pd.api.types.is_datetime64_any_dtype(ket_qua_1["date"])


# ----------------------------------------------------------------------
# 2. Bảng rỗng
# ----------------------------------------------------------------------
def test_lam_sach_bang_rong(bo, mau_chung):
    with pytest.raises(LoiBangRong):
        lam_sach(pd.DataFrame())
    with pytest.raises(LoiBangRong):
        lam_sach(mau_chung.iloc[0:0])          # có cột nhưng không có dòng
    with pytest.raises(LoiBangRong):
        bo.lam_sach_elo(pd.DataFrame())


# ----------------------------------------------------------------------
# 3. Cột toàn thiếu / thiếu cột bắt buộc
# ----------------------------------------------------------------------
def test_lam_sach_cot_toan_thieu(bo):
    df = pd.DataFrame({"a": [1, 2, 3], "b": [np.nan, np.nan, np.nan]})
    with pytest.raises(LoiThieuCot):
        lam_sach(df)

    # cột toàn ô chữ rỗng cũng tính là toàn thiếu
    df_rong_chu = pd.DataFrame({"a": [1, 2], "b": ["", "  "]})
    with pytest.raises(LoiThieuCot):
        lam_sach(df_rong_chu)

    # thiếu cột bắt buộc của bảng trận đấu
    tran = doc_mau("lam_sach_tran_dau_mau.csv").drop(columns=["date"])
    with pytest.raises(LoiThieuCot):
        bo.lam_sach_tran_dau(tran, {"GB1"})


# ----------------------------------------------------------------------
# 4. Thống kê bất biến: so với 4 con số tính tay trên tệp mẫu nhỏ
# ----------------------------------------------------------------------
def test_thong_ke_lam_sach_bat_bien(mau_chung):
    """Kiểm tra 4 con số thống kê tính tay trên tệp mẫu mau_chung.csv."""
    # Tính tay trên mau_chung.csv (7 dòng, 4 cột):
    #   gia_tri_thieu      = 3  (date rỗng ở id 4, clb 'N/A' và diem rỗng ở id 5)
    #   ban_ghi_trung      = 1  (dòng id 2 xuất hiện 2 lần)
    #   kieu_sai           = 1  (cột date: chữ -> datetime)
    #   danh_muc_chuan_hoa = 1  ('Chelsea  ' gộp vào 'Chelsea'; ô trống không tính)
    truoc = mau_chung
    sau = lam_sach(truoc)
    thong_ke = thong_ke_lam_sach(truoc, sau)

    assert set(thong_ke) == {"gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    assert thong_ke == {
        "gia_tri_thieu": 3,
        "ban_ghi_trung": 1,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 1,
    }
    assert all(isinstance(v, int) for v in thong_ke.values())


# ----------------------------------------------------------------------
# Các kiểm thử bổ sung cho 3 bảng thật
# ----------------------------------------------------------------------
@pytest.mark.parametrize(
    "ten, mong_doi",
    [
        ("FC Barcelona", "barcelona"),
        ("Atlético Madrid CF", "atletico madrid"),
        ("Bayern Football Club", "bayern"),
        ("Bayern München", "bayern munchen"),
        ("Beşiktaş", "besiktas"),
        ("1.FC Köln", "1 fc koln"),       # 'FC' ở giữa tên không bị bỏ
        ("  Real   Madrid  ", "real madrid"),
        (None, ""),
        (np.nan, ""),
    ],
)
def test_chuan_hoa_ten_clb(ten, mong_doi):
    assert BoLamSachDuLieu.chuan_hoa_ten_clb(ten) == mong_doi


def test_chuan_hoa_ten_clb_tra_tu_dien():
    tu_dien = {"Manchester City": "Man City"}
    assert BoLamSachDuLieu.chuan_hoa_ten_clb("Manchester City FC", tu_dien) == "man city"
    assert BoLamSachDuLieu.chuan_hoa_ten_clb("Chelsea FC", tu_dien) == "chelsea"


def test_lam_sach_giai_dau_va_ma_hop_le(bo):
    df = doc_mau("lam_sach_giai_dau_mau.csv")
    goc = df.copy(deep=True)
    giai = bo.lam_sach_giai_dau(df)

    pd.testing.assert_frame_equal(df, goc)
    assert sorted(giai["competition_id"]) == ["CL", "EURO", "GB1"]   # 'gb1' trùng 'GB1'
    assert bo.lay_ma_giai_hop_le(giai) == {"GB1", "CL"}              # bỏ giải đội tuyển


def test_lam_sach_tran_dau(bo):
    giai = bo.lam_sach_giai_dau(doc_mau("lam_sach_giai_dau_mau.csv"))
    df = doc_mau("lam_sach_tran_dau_mau.csv")
    goc = df.copy(deep=True)

    tran = bo.lam_sach_tran_dau(df, bo.lay_ma_giai_hop_le(giai))

    pd.testing.assert_frame_equal(df, goc)                  # không sửa df gốc
    assert list(tran["game_id"]) == [1, 2, 3]               # loại: giải đội tuyển, ngày sai,
    #                                                         hai đội trùng, tỉ số âm, thiếu tên, trùng dòng
    assert tran.loc[0, "home_club_chuan_hoa"] == "man city"  # đi qua từ điển ánh xạ
    assert tran.loc[0, "away_club_chuan_hoa"] == "chelsea"
    assert tran["home_club_goals"].dtype == np.int64
    assert pd.api.types.is_datetime64_any_dtype(tran["date"])
    pd.testing.assert_frame_equal(                          # gọi 2 lần ra kết quả bằng nhau
        tran, bo.lam_sach_tran_dau(df, bo.lay_ma_giai_hop_le(giai))
    )
    assert set(bo.thong_ke_gan_nhat) == {
        "gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"
    }


def test_lam_sach_elo(bo):
    df = doc_mau("lam_sach_elo_mau.csv")
    goc = df.copy(deep=True)
    elo = bo.lam_sach_elo(df)

    pd.testing.assert_frame_equal(df, goc)
    assert list(elo["club_chuan_hoa"]) == ["chelsea", "man city"]
    assert list(elo["elo"]) == [1850, 1901]                 # 'abc' bị loại; cùng ngày giữ dòng sau
    pd.testing.assert_frame_equal(elo, bo.lam_sach_elo(df))


def test_thong_ke_gan_nhat_la_ban_sao(bo):
    bo.lam_sach_elo(doc_mau("lam_sach_elo_mau.csv"))
    tk = bo.thong_ke_gan_nhat
    tk["gia_tri_thieu"] = -1
    assert bo.thong_ke_gan_nhat["gia_tri_thieu"] != -1
    assert "BoLamSachDuLieu(" in repr(bo)


def test_tu_dien_lay_tu_cau_hinh_lay_duong_dan(tmp_path):
    tep = tmp_path / "anh_xa.json"
    tep.write_text(json.dumps({"Manchester City": "Man City"}), encoding="utf-8")

    class CauHinhGia:
        def lay_duong_dan(self, khoa):
            assert khoa == "anh_xa_clb"
            return tep

    bo = BoLamSachDuLieu(CauHinhGia())
    assert bo.chuan_hoa_ten_clb("Manchester City FC", bo._tu_dien_anh_xa) == "man city"


def test_tu_dien_khi_cau_hinh_thieu_khoa():
    class CauHinhThieuKhoa:
        def lay_duong_dan(self, khoa):
            raise KeyError(khoa)

    bo = BoLamSachDuLieu(CauHinhThieuKhoa())      # không báo lỗi, quay về đường dẫn mặc định
    assert isinstance(bo._tu_dien_anh_xa, dict)
