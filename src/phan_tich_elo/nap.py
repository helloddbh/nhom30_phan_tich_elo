"""Nap cac tep du lieu tho CSV va JSON anh xa CLB phuc vu phan tich Elo."""

import json
import logging
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    LoiBangRong,
    LoiDuLieu,
    LoiTepKhongTonTai,
    NguonDuLieu,
)

logger = logging.getLogger(__name__)


class NguonCSV(NguonDuLieu):
    """Lop trung gian doc tep CSV bang pandas va kiem tra tinh hop le co ban."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: list[str],
        ma_hoa: str = "utf-8-sig",
    ) -> None:
        """Khoi tao nguon CSV voi duong dan, danh sach cot bat buoc va ma hoa.

        Tham so:
            duong_dan: duong dan tuong doi toi tep CSV.
            cot_bat_buoc: danh sach ten cac cot phai co trong bang.
            ma_hoa: bang ma ky tu khi doc tep (mac dinh utf-8-sig).
        """
        super().__init__(duong_dan=duong_dan, cot_bat_buoc=cot_bat_buoc)
        self._ma_hoa: str = ma_hoa

    def doc(self) -> pd.DataFrame:
        """Doc tep CSV thanh DataFrame, kiem tra ton tai, rong va du cot.

        Tra ve:
            Bang du lieu tho pd.DataFrame.

        Ngoai le:
            LoiTepKhongTonTai: khi tep CSV khong ton tai.
            LoiBangRong: khi tep rong hoac khong co dong du lieu nao.
            LoiThieuCot: khi bang thieu it nhat mot cot bat buoc.
            LoiDuLieu: khi tep CSV bi hong dinh dang hoac loi ma hoa.
        """
        self.kiem_tra_ton_tai()
        try:
            df = pd.read_csv(
                self._duong_dan,
                encoding=self._ma_hoa,
                low_memory=False,
            )
        except pd.errors.EmptyDataError as loi:
            raise LoiBangRong(
                f"Tep {self._duong_dan} rong, khong co tieu de hoac du lieu."
            ) from loi
        except (pd.errors.ParserError, UnicodeDecodeError) as loi:
            raise LoiDuLieu(
                f"Khong the doc tep CSV {self._duong_dan}: {loi}"
            ) from loi

        self.kiem_tra_cot(df)
        logger.info("Da nap %s: %d dong, %d cot", self, df.shape[0], df.shape[1])
        return df


class NapTranDau(NguonCSV):
    """Nguon du lieu tran dau tho tu tep games.csv."""

    COT_BAT_BUOC: tuple[str, ...] = (
        "game_id",
        "competition_id",
        "season",
        "date",
        "home_club_id",
        "away_club_id",
        "home_club_goals",
        "away_club_goals",
        "home_club_name",
        "away_club_name",
    )

    def __init__(
        self,
        duong_dan: str | Path,
        ma_hoa: str = "utf-8-sig",
    ) -> None:
        """Khoi tao nguon nap bang tran dau.

        Tham so:
            duong_dan: duong dan tuong doi toi tep tran dau CSV.
            ma_hoa: bang ma ky tu khi doc tep (mac dinh utf-8-sig).
        """
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=list(self.COT_BAT_BUOC),
            ma_hoa=ma_hoa,
        )


class NapGiaiDau(NguonCSV):
    """Nguon du lieu giai dau tho tu tep competitions.csv."""

    COT_BAT_BUOC: tuple[str, ...] = (
        "competition_id",
        "name",
        "type",
        "country_name",
    )

    def __init__(
        self,
        duong_dan: str | Path,
        ma_hoa: str = "utf-8-sig",
    ) -> None:
        """Khoi tao nguon nap bang giai dau.

        Tham so:
            duong_dan: duong dan tuong doi toi tep giai dau CSV.
            ma_hoa: bang ma ky tu khi doc tep (mac dinh utf-8-sig).
        """
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=list(self.COT_BAT_BUOC),
            ma_hoa=ma_hoa,
        )


class NapElo(NguonCSV):
    """Nguon du lieu diem Elo tho tu tep EloRatings.csv."""

    COT_BAT_BUOC: tuple[str, ...] = (
        "date",
        "club",
        "country",
        "elo",
    )

    def __init__(
        self,
        duong_dan: str | Path,
        ma_hoa: str = "utf-8-sig",
    ) -> None:
        """Khoi tao nguon nap bang diem Elo.

        Tham so:
            duong_dan: duong dan tuong doi toi tep diem Elo CSV.
            ma_hoa: bang ma ky tu khi doc tep (mac dinh utf-8-sig).
        """
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=list(self.COT_BAT_BUOC),
            ma_hoa=ma_hoa,
        )


class NapAnhXaJson(NguonDuLieu):
    """Nguon du lieu bang anh xa ten CLB dinh dang JSON."""

    COT_BAT_BUOC: tuple[str, ...] = ("ten_goc", "ten_chuan")

    def __init__(
        self,
        duong_dan: str | Path,
        ma_hoa: str = "utf-8-sig",
    ) -> None:
        """Khoi tao nguon nap tep JSON anh xa ten cau lac bo.

        Tham so:
            duong_dan: duong dan tuong doi toi tep anh_xa_clb.json.
            ma_hoa: bang ma ky tu khi doc tep (mac dinh utf-8-sig).
        """
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=list(self.COT_BAT_BUOC),
        )
        self._ma_hoa: str = ma_hoa

    def doc(self) -> pd.DataFrame:
        """Doc tep JSON anh xa ten CLB va tra ve DataFrame 2 cot.

        Tra ve:
            Bang gom 2 cot 'ten_goc' va 'ten_chuan'.

        Ngoai le:
            LoiTepKhongTonTai: khi tep JSON khong ton tai.
            LoiBangRong: khi tu dien JSON rong.
            LoiDuLieu: khi tep sai cu phap JSON hoac khong phai tu dien.
        """
        self.kiem_tra_ton_tai()
        try:
            with open(self._duong_dan, mode="r", encoding=self._ma_hoa) as f:
                du_lieu = json.load(f)
        except (json.JSONDecodeError, UnicodeDecodeError) as loi:
            raise LoiDuLieu(
                f"Tep JSON {self._duong_dan} khong hop le: {loi}"
            ) from loi

        if not isinstance(du_lieu, dict):
            raise LoiDuLieu(
                f"Tep {self._duong_dan} phai co cau truc tu dien o cap ngoai cung."
            )

        df = pd.DataFrame(
            {
                "ten_goc": list(du_lieu.keys()),
                "ten_chuan": list(du_lieu.values()),
            }
        )
        self.kiem_tra_cot(df)
        logger.info("Da nap %s: %d dong, %d cot", self, df.shape[0], df.shape[1])
        return df


def _chon_nguon_csv(tep: Path) -> NguonCSV:
    """Chon lop nap CSV phu hop dua tren luoc do cot cua tep dau vao."""
    if not tep.exists() or not tep.is_file():
        raise LoiTepKhongTonTai(f"Khong tim thay tep du lieu: {tep}")

    try:
        cot_hien_co = set(
            pd.read_csv(tep, nrows=0, encoding="utf-8-sig").columns
        )
    except pd.errors.EmptyDataError as loi:
        raise LoiBangRong(
            f"Tep {tep} rong, khong co tieu de hoac du lieu."
        ) from loi
    except (pd.errors.ParserError, UnicodeDecodeError) as loi:
        raise LoiDuLieu(f"Khong the doc tep CSV {tep}: {loi}") from loi

    cot_tran_dau = {
        "game_id",
        "home_club_id",
        "away_club_id",
        "home_club_goals",
        "away_club_goals",
        "home_club_name",
        "away_club_name",
    }
    cot_elo = {"club", "elo", "country"}
    cot_giai_dau = {"competition_id", "type", "country_name", "sub_type"}

    if cot_hien_co & cot_tran_dau:
        return NapTranDau(tep)
    if cot_hien_co & cot_elo:
        return NapElo(tep)
    if cot_hien_co & cot_giai_dau:
        return NapGiaiDau(tep)

    ten_thuong = tep.name.lower()
    if "elo" in ten_thuong:
        return NapElo(tep)
    if "competition" in ten_thuong or "giai" in ten_thuong:
        return NapGiaiDau(tep)
    return NapTranDau(tep)


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap mot tep du lieu tho (CSV hoac JSON) thanh DataFrame.

    Tham so:
        duong_dan: duong dan tuong doi toi tep du lieu tho.

    Tra ve:
        Bang du lieu tho pd.DataFrame sau khi kiem tra cau truc co ban.

    Ngoai le:
        LoiTepKhongTonTai: khi tep du lieu khong ton tai.
        LoiBangRong: khi tep rong hoac khong co dong du lieu nao.
        LoiThieuCot: khi bang thieu it nhat mot cot bat buoc.
        LoiDuLieu: khi tep bi hong dinh dang hoac loi ma hoa.
    """
    tep = Path(duong_dan)
    if tep.suffix.lower() == ".json":
        return NapAnhXaJson(tep).doc()
    return _chon_nguon_csv(tep).doc()


def nap_anh_xa_clb(duong_dan: str | Path) -> dict[str, Any]:
    """Doc tep JSON anh xa ten cau lac bo va tra ve dang tu dien.

    Tham so:
        duong_dan: duong dan tuong doi toi tep anh_xa_clb.json.

    Tra ve:
        Tu dien anh xa ten cau lac bo.

    Ngoai le:
        LoiTepKhongTonTai: khi tep JSON khong ton tai.
        LoiBangRong: khi tep JSON rong.
        LoiDuLieu: khi tep sai cu phap JSON hoac khong phai tu dien.
    """
    df = NapAnhXaJson(duong_dan).doc()
    return dict(zip(df["ten_goc"], df["ten_chuan"]))


def nap_tat_ca_du_lieu(
    cau_hinh: CauHinh | None = None,
) -> dict[str, pd.DataFrame]:
    """Nap tron bo 3 bang du lieu tho theo duong dan trong cau_hinh.yaml.

    Tham so:
        cau_hinh: doi tuong CauHinh; neu None se tu doc cau_hinh.yaml mac dinh.

    Tra ve:
        Tu dien gom 3 khoa 'tran_dau', 'giai_dau', 'elo' ung voi 3 DataFrame tho.
    """
    ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

    nguon_tran_dau = NapTranDau(ch.lay_duong_dan("raw_games"))
    nguon_giai_dau = NapGiaiDau(ch.lay_duong_dan("raw_competitions"))
    nguon_elo = NapElo(ch.lay_duong_dan("raw_elo"))

    return {
        "tran_dau": nguon_tran_dau.doc(),
        "giai_dau": nguon_giai_dau.doc(),
        "elo": nguon_elo.doc(),
    }
