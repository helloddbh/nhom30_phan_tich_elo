"""Chuong trinh chinh chay pipeline phan tich Elo (Nhom 30)."""

from __future__ import annotations

import argparse
import json
import logging
import platform
import sys
import time
from pathlib import Path

import pandas as pd

THU_MUC_GOC = Path(__file__).resolve().parent
if str(THU_MUC_GOC) not in sys.path:
    sys.path.insert(0, str(THU_MUC_GOC))

from src.phan_tich_elo.bieu_do import ve_bieu_do
from src.phan_tich_elo.cau_hinh import CauHinh
from src.phan_tich_elo.lam_sach import BoLamSachDuLieu
from src.phan_tich_elo.lop_co_so import LoiDuLieu, LoiTepKhongTonTai
from src.phan_tich_elo.nap import nap_tat_ca_du_lieu
from src.phan_tich_elo.phan_tich import BoPhanTichElo

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")

DOI_TEN_COT_TRAN_DAU: dict[str, str] = {
    "date": "ngay_thi_dau",
    "competition_id": "ma_giai",
    "season": "mua_giai",
    "home_club_chuan_hoa": "doi_nha_chuan",
    "away_club_chuan_hoa": "doi_khach_chuan",
    "home_club_goals": "ban_thang_nha",
    "away_club_goals": "ban_thang_khach",
}

DOI_TEN_COT_GIAI_DAU: dict[str, str] = {
    "competition_id": "ma_giai",
    "name": "ten_giai",
}

DOI_TEN_COT_ELO: dict[str, str] = {
    "date": "ngay_elo",
    "club_chuan_hoa": "ten_clb_chuan",
    "elo": "diem_elo",
}


def phan_tich_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Phan tich tham so dong lenh bang argparse.

    Tham so:
        argv: Danh sach tham so truyen vao (None de lay tu sys.argv).

    Tra ve:
        Doi tuong Namespace chua giai_doan va cau_hinh.
    """
    bo_phan_tich = argparse.ArgumentParser(
        description="Chay pipeline phan tich diem Elo cac giai VDQG chau Au.",
    )
    bo_phan_tich.add_argument(
        "--giai-doan",
        choices=CAC_GIAI_DOAN,
        default="tat-ca",
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do, hoac tat-ca.",
    )
    bo_phan_tich.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan toi tep cau hinh YAML (mac dinh: cau_hinh.yaml).",
    )
    return bo_phan_tich.parse_args(argv)


def thiet_lap_nhat_ky(duong_dan_log: Path) -> logging.Logger:
    """Thiet lap ghi nhat ky chi tiet vao tep log thay vi in ra man hinh.

    Tham so:
        duong_dan_log: Duong dan tep nhat ky (vd: ket_qua/nhat_ky.log).

    Tra ve:
        Doi tuong Logger da cau hinh.
    """
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("phan_tich_elo")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    dinh_dang = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    ghi_tep = logging.FileHandler(duong_dan_log, mode="a", encoding="utf-8")
    ghi_tep.setFormatter(dinh_dang)
    logger.addHandler(ghi_tep)
    return logger


def chuan_hoa_ten_cot_cho_phan_tich(
    df_tran_sach: pd.DataFrame,
    df_giai_sach: pd.DataFrame,
    df_elo_sach: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Chuyen doi ten cot tu dau ra tieng Anh (lam_sach.py) sang tieng Viet (phan_tich.py).

    Tham so:
        df_tran_sach: Bang tran dau da lam sach.
        df_giai_sach: Bang giai dau da lam sach.
        df_elo_sach: Bang diem Elo da lam sach.

    Tra ve:
        Bo 3 DataFrame (tran_dau, giai_dau, elo) da doi ten cot khop BoPhanTichElo.
    """
    tran_pt = df_tran_sach.rename(columns=DOI_TEN_COT_TRAN_DAU).copy()
    giai_pt = df_giai_sach.rename(columns=DOI_TEN_COT_GIAI_DAU).copy()
    elo_pt = df_elo_sach.rename(columns=DOI_TEN_COT_ELO).copy()
    return tran_pt, giai_pt, elo_pt


def loc_giai_doan_tran_dau(
    df_tran: pd.DataFrame,
    nam_bat_dau: int,
    nam_ket_thuc: int,
) -> pd.DataFrame:
    """Loc cac tran dau nam trong giai doan nam_bat_dau..nam_ket_thuc.

    Tham so:
        df_tran: Bang tran dau da lam sach (co cot 'season' hoac 'date').
        nam_bat_dau: Nam bat dau hop le (bao gom).
        nam_ket_thuc: Nam ket thuc hop le (bao gom).

    Tra ve:
        Bang tran dau sau khi loc theo thoi gian.
    """
    if "season" in df_tran.columns:
        nam = pd.to_numeric(df_tran["season"], errors="coerce")
        if nam.notna().any():
            return df_tran[(nam >= nam_bat_dau) & (nam <= nam_ket_thuc)].reset_index(drop=True)
    if "date" in df_tran.columns:
        ngay = pd.to_datetime(df_tran["date"], errors="coerce")
        return df_tran[
            (ngay.dt.year >= nam_bat_dau) & (ngay.dt.year <= nam_ket_thuc)
        ].reset_index(drop=True)
    return df_tran.copy()


def _chuyen_chuoi_tuong_doi(duong_dan: Path) -> str:
    """Chuyen Path sang chuoi POSIX tuong doi (vd: ket_qua/hinh/01.png)."""
    return duong_dan.as_posix()


def _ghi_tom_tat(
    cau_hinh: CauHinh,
    ket_qua: dict[str, object],
    so_dong_tho: int,
    so_dong_sach: int,
    thong_ke_lam_sach: dict[str, int],
    danh_sach_hinh: list[Path],
    danh_sach_bang: list[Path],
    thoi_gian_chay_giay: float,
) -> None:
    """Ghi tep ket_qua/tom_tat.json chua so lieu chinh va duong dan ket qua.

    Tham so:
        cau_hinh: Doi tuong CauHinh.
        ket_qua: Tu dien ket qua tu BoPhanTichElo.tra_loi_cau_hoi_nghien_cuu.
        so_dong_tho: Tong so dong bang tran dau tho.
        so_dong_sach: Tong so dong sau khi ghep va tao dac trung.
        thong_ke_lam_sach: Tu dien 4 khoa thong ke lam sach.
        danh_sach_hinh: Danh sach tep bieu do PNG.
        danh_sach_bang: Danh sach tep bang ket qua CSV.
        thoi_gian_chay_giay: Thoi gian thuc thi tinh bang giay.
    """
    tep_tom_tat = cau_hinh.lay_duong_dan("tep_tom_tat")
    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)

    noi_dung = {
        "nhom": str(cau_hinh.lay("thong_tin_nhom", "nhom", "")),
        "thanh_vien": list(cau_hinh.lay("thong_tin_nhom", "thanh_vien", [])),
        "cau_hoi": str(cau_hinh.lay("thong_tin_nhom", "cau_hoi", "")).strip(),
        "nguon_du_lieu": [
            {
                "ten": "tran dau Transfermarkt",
                "loai": "csv",
                "duong_dan": _chuyen_chuoi_tuong_doi(cau_hinh.lay_duong_dan("raw_games")),
            },
            {
                "ten": "giai dau Transfermarkt",
                "loai": "csv",
                "duong_dan": _chuyen_chuoi_tuong_doi(cau_hinh.lay_duong_dan("raw_competitions")),
            },
            {
                "ten": "diem Elo ClubElo",
                "loai": "csv",
                "duong_dan": _chuyen_chuoi_tuong_doi(cau_hinh.lay_duong_dan("raw_elo")),
            },
        ],
        "so_dong_tho": int(so_dong_tho),
        "so_dong_sach": int(so_dong_sach),
        "thong_ke_lam_sach": thong_ke_lam_sach,
        "ket_qua": ket_qua,
        "hinh": [_chuyen_chuoi_tuong_doi(p) for p in danh_sach_hinh],
        "bang": [_chuyen_chuoi_tuong_doi(p) for p in danh_sach_bang],
        "seed": cau_hinh.seed,
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(thoi_gian_chay_giay, 2),
    }

    with open(tep_tom_tat, mode="w", encoding="utf-8") as f:
        json.dump(noi_dung, f, ensure_ascii=False, indent=2)


def chay_giai_doan_nap(
    cau_hinh: CauHinh,
    logger: logging.Logger,
) -> dict[str, pd.DataFrame]:
    """Thuc thi giai doan nap du lieu tho tu data/raw/.

    Tham so:
        cau_hinh: Doi tuong CauHinh.
        logger: Doi tuong Logger ghi nhat ky.

    Tra ve:
        Tu dien chua 3 DataFrame tho: 'tran_dau', 'giai_dau', 'elo'.
    """
    logger.info("Bat dau giai doan: nap")
    du_lieu_tho = nap_tat_ca_du_lieu(cau_hinh)
    logger.info(
        "Nap xong: tran_dau=%d dong, giai_dau=%d dong, elo=%d dong",
        len(du_lieu_tho["tran_dau"]),
        len(du_lieu_tho["giai_dau"]),
        len(du_lieu_tho["elo"]),
    )
    print("[xong] nap")
    return du_lieu_tho


def chay_giai_doan_lam_sach(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    du_lieu_tho: dict[str, pd.DataFrame] | None = None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, int]]:
    """Thuc thi giai doan lam sach du lieu va luu vao data/interim/.

    Tham so:
        cau_hinh: Doi tuong CauHinh.
        logger: Doi tuong Logger ghi nhat ky.
        du_lieu_tho: Tu dien du lieu tho (neu None se tu nap).

    Tra ve:
        Bo (df_tran_sach, df_giai_sach, df_elo_sach, thong_ke_tran_dau).
    """
    logger.info("Bat dau giai doan: lam-sach")
    if du_lieu_tho is None:
        du_lieu_tho = nap_tat_ca_du_lieu(cau_hinh)

    bo_lam_sach = BoLamSachDuLieu(cau_hinh)

    df_giai_tho = du_lieu_tho["giai_dau"]
    df_giai_sach = bo_lam_sach.lam_sach_giai_dau(df_giai_tho)
    logger.info(
        "Lam sach giai_dau: vao=%d, ra=%d, bi_loai=%d, thong_ke=%s",
        len(df_giai_tho),
        len(df_giai_sach),
        len(df_giai_tho) - len(df_giai_sach),
        bo_lam_sach.thong_ke_gan_nhat,
    )

    ma_giai_clb = bo_lam_sach.lay_ma_giai_hop_le(df_giai_sach)
    ma_giai_cau_hinh = {ma.strip().upper() for ma in cau_hinh.ma_giai_hop_le}
    ma_giai_hop_le = ma_giai_clb & ma_giai_cau_hinh

    df_tran_tho = du_lieu_tho["tran_dau"]
    df_tran_sach = bo_lam_sach.lam_sach_tran_dau(df_tran_tho, ma_giai_hop_le)
    thong_ke_tran = bo_lam_sach.thong_ke_gan_nhat
    df_tran_sach = loc_giai_doan_tran_dau(
        df_tran_sach,
        cau_hinh.nam_bat_dau,
        cau_hinh.nam_ket_thuc,
    )
    logger.info(
        "Lam sach tran_dau: vao=%d, ra=%d, bi_loai=%d, thong_ke=%s",
        len(df_tran_tho),
        len(df_tran_sach),
        len(df_tran_tho) - len(df_tran_sach),
        thong_ke_tran,
    )

    df_elo_tho = du_lieu_tho["elo"]
    df_elo_sach = bo_lam_sach.lam_sach_elo(df_elo_tho)
    logger.info(
        "Lam sach elo: vao=%d, ra=%d, bi_loai=%d, thong_ke=%s",
        len(df_elo_tho),
        len(df_elo_sach),
        len(df_elo_tho) - len(df_elo_sach),
        bo_lam_sach.thong_ke_gan_nhat,
    )

    thu_muc_interim = cau_hinh.lay_duong_dan("thu_muc_interim")
    thu_muc_interim.mkdir(parents=True, exist_ok=True)
    df_tran_sach.to_csv(cau_hinh.lay_duong_dan("interim_tran_dau"), index=False)
    df_giai_sach.to_csv(cau_hinh.lay_duong_dan("interim_giai_dau"), index=False)
    df_elo_sach.to_csv(cau_hinh.lay_duong_dan("interim_elo"), index=False)

    print("[xong] lam-sach")
    return df_tran_sach, df_giai_sach, df_elo_sach, thong_ke_tran


def _doc_csv_bat_buoc(duong_dan: Path) -> pd.DataFrame:
    """Doc tep CSV bat buoc, nem LoiTepKhongTonTai neu khong ton tai."""
    if not duong_dan.exists() or not duong_dan.is_file():
        raise LoiTepKhongTonTai(
            f"Khong tim thay tep trung gian: {duong_dan}. Hay chay giai doan truoc do."
        )
    return pd.read_csv(duong_dan)


def chay_giai_doan_phan_tich(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    du_lieu_sach: tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame] | None = None,
) -> tuple[pd.DataFrame, dict[str, object], list[Path]]:
    """Thuc thi giai doan ghep Elo, phan tich thong ke va luu ket_qua/bang/.

    Tham so:
        cau_hinh: Doi tuong CauHinh.
        logger: Doi tuong Logger ghi nhat ky.
        du_lieu_sach: Bo (df_tran_sach, df_giai_sach, df_elo_sach) hoac None de doc tu interim.

    Tra ve:
        Bo (df_dac_trung, ket_qua, danh_sach_bang).
    """
    logger.info("Bat dau giai doan: phan-tich")
    if du_lieu_sach is None:
        df_tran_sach = _doc_csv_bat_buoc(cau_hinh.lay_duong_dan("interim_tran_dau"))
        df_giai_sach = _doc_csv_bat_buoc(cau_hinh.lay_duong_dan("interim_giai_dau"))
        df_elo_sach = _doc_csv_bat_buoc(cau_hinh.lay_duong_dan("interim_elo"))
    else:
        df_tran_sach, df_giai_sach, df_elo_sach = du_lieu_sach

    df_tran_pt, df_giai_pt, df_elo_pt = chuan_hoa_ten_cot_cho_phan_tich(
        df_tran_sach, df_giai_sach, df_elo_sach
    )

    bo_phan_tich = BoPhanTichElo(cau_hinh)
    df_ghep = bo_phan_tich.ghep_elo_vao_tran_dau(df_tran_pt, df_elo_pt, df_giai_pt)
    df_dac_trung = bo_phan_tich.tao_dac_trung_cua_duoi(df_ghep)

    duong_dan_processed = cau_hinh.lay_duong_dan("processed")
    duong_dan_processed.parent.mkdir(parents=True, exist_ok=True)
    df_dac_trung.to_csv(duong_dan_processed, index=False)

    thu_muc_bang = cau_hinh.lay_duong_dan("thu_muc_bang")
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    danh_sach_bang: list[Path] = []

    tep_elo = thu_muc_bang / "tong_hop_theo_elo.csv"
    bo_phan_tich.tong_hop_theo_nhom(df_dac_trung, ["nhom_chenh_lech_elo"]).to_csv(
        tep_elo, index=False
    )
    danh_sach_bang.append(tep_elo)

    tep_san_nha = thu_muc_bang / "loi_the_san_nha_theo_elo.csv"
    bo_phan_tich.thong_ke_loi_the_san_nha(df_dac_trung).to_csv(tep_san_nha, index=False)
    danh_sach_bang.append(tep_san_nha)

    if "ten_giai" in df_dac_trung.columns and not df_dac_trung["ten_giai"].isna().all():
        tep_giai_elo = thu_muc_bang / "tong_hop_giai_va_elo.csv"
        bo_phan_tich.tong_hop_theo_nhom(
            df_dac_trung, ["ten_giai", "nhom_chenh_lech_elo"]
        ).to_csv(tep_giai_elo, index=False)
        danh_sach_bang.append(tep_giai_elo)

    ket_qua = bo_phan_tich.tra_loi_cau_hoi_nghien_cuu(df_dac_trung)
    ket_qua["ty_le_khop_elo"] = round(bo_phan_tich.ty_le_khop_elo * 100, 2)

    logger.info(
        "Phan tich xong: vao=%d, ra=%d, bi_loai=%d, ty_le_khop_elo=%.2f%%",
        len(df_tran_pt),
        len(df_dac_trung),
        len(df_tran_pt) - len(df_dac_trung),
        bo_phan_tich.ty_le_khop_elo * 100,
    )
    print("[xong] phan-tich")
    return df_dac_trung, ket_qua, danh_sach_bang


def chay_giai_doan_bieu_do(
    cau_hinh: CauHinh,
    logger: logging.Logger,
    df_dac_trung: pd.DataFrame | None = None,
) -> list[Path]:
    """Thuc thi giai doan ve va luu cac bieu do vao ket_qua/hinh/.

    Tham so:
        cau_hinh: Doi tuong CauHinh.
        logger: Doi tuong Logger ghi nhat ky.
        df_dac_trung: Bang du lieu sach (neu None se doc tu data/processed/).

    Tra ve:
        Danh sach duong dan Path toi cac tep .png da tao.
    """
    logger.info("Bat dau giai doan: bieu-do")
    if df_dac_trung is None:
        df_dac_trung = _doc_csv_bat_buoc(cau_hinh.lay_duong_dan("processed"))

    thu_muc_hinh = cau_hinh.lay_duong_dan("thu_muc_hinh")
    danh_sach_hinh = ve_bieu_do(df_dac_trung, thu_muc_hinh)
    logger.info("Da xuat %d bieu do vao %s", len(danh_sach_hinh), thu_muc_hinh)
    print("[xong] bieu-do")
    return danh_sach_hinh


def main(argv: list[str] | None = None) -> int:
    """Ham diem vao chinh khi chay 'python chay.py --giai-doan ...'.

    Tham so:
        argv: Danh sach tham so dong lenh (None de lay tu sys.argv).

    Tra ve:
        Ma thoat 0 neu thanh cong, 1 neu gap loi du lieu hoac cau hinh.
    """
    tham_so = phan_tich_tham_so(argv)
    bat_dau = time.perf_counter()
    try:
        cau_hinh = CauHinh.tu_tep(tham_so.cau_hinh)
        logger = thiet_lap_nhat_ky(cau_hinh.lay_duong_dan("tep_nhat_ky"))
        logger.info("Khoi chay giai doan='%s', cau_hinh='%s'", tham_so.giai_doan, tham_so.cau_hinh)

        giai_doan = tham_so.giai_doan
        if giai_doan == "nap":
            chay_giai_doan_nap(cau_hinh, logger)
        elif giai_doan == "lam-sach":
            chay_giai_doan_lam_sach(cau_hinh, logger)
        elif giai_doan == "phan-tich":
            chay_giai_doan_phan_tich(cau_hinh, logger)
        elif giai_doan == "bieu-do":
            chay_giai_doan_bieu_do(cau_hinh, logger)
        elif giai_doan == "tat-ca":
            # 1. Nap 3 bang du lieu tho tu data/raw/
            du_lieu_tho = chay_giai_doan_nap(cau_hinh, logger)
            # 2. Lam sach, loc pham vi va luu vao data/interim/
            df_tran_sach, df_giai_sach, df_elo_sach, thong_ke_tran = chay_giai_doan_lam_sach(
                cau_hinh, logger, du_lieu_tho
            )
            # 3. Chuan hoa ten cot, ghep Elo, tinh thong ke va luu data/processed/
            df_dac_trung, ket_qua, danh_sach_bang = chay_giai_doan_phan_tich(
                cau_hinh, logger, (df_tran_sach, df_giai_sach, df_elo_sach)
            )
            # 4. Ve va luu 6 bieu do PNG vao ket_qua/hinh/
            danh_sach_hinh = chay_giai_doan_bieu_do(cau_hinh, logger, df_dac_trung)
            # 5. Xuat tep tong hop ket_qua/tom_tat.json
            _ghi_tom_tat(
                cau_hinh=cau_hinh,
                ket_qua=ket_qua,
                so_dong_tho=len(du_lieu_tho["tran_dau"]),
                so_dong_sach=len(df_dac_trung),
                thong_ke_lam_sach=thong_ke_tran,
                danh_sach_hinh=danh_sach_hinh,
                danh_sach_bang=danh_sach_bang,
                thoi_gian_chay_giay=time.perf_counter() - bat_dau,
            )
        return 0
    except LoiDuLieu as loi:
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except Exception as loi:
        print(f"[loi] Khong the hoan thanh giai doan '{tham_so.giai_doan}': {loi}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
