"""Nap cac tep du lieu tho CSV va anh xa CLB phuc vu phan tich Elo."""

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
        logger.info(
            "Da nap %s: %d dong, %d cot",
            self,
            df.shape[0],
            df.shape[1],
        )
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
        """Khoi tao nguon nap bang tran dau."""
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
        """Khoi tao nguon nap bang giai dau."""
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
        """Khoi tao nguon nap bang diem Elo."""
        super().__init__(
            duong_dan=duong_dan,
            cot_bat_buoc=list(self.COT_BAT_BUOC),
            ma_hoa=ma_hoa,
        )


def nap_anh_xa_clb(duong_dan: str | Path) -> dict[str, Any]:
    """Doc tep JSON anh xa ten cau lac bo giua Transfermarkt va ClubElo.

    Tham so:
        duong_dan: duong dan tuong doi toi tep anh_xa_clb.json.

    Tra ve:
        Tu dien anh xa ten cau lac bo.

    Ngoai le:
        LoiTepKhongTonTai: khi tep JSON khong ton tai.
        LoiDuLieu: khi tep sai cu phap JSON hoac khong phai tu dien.
    """
    tep = Path(duong_dan)
    if not tep.exists() or not tep.is_file():
        raise LoiTepKhongTonTai(f"Khong tim thay tep anh xa CLB: {tep}")

    try:
        with open(tep, mode="r", encoding="utf-8-sig") as f:
            du_lieu = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as loi:
        raise LoiDuLieu(f"Tep JSON {tep} khong hop le: {loi}") from loi

    if not isinstance(du_lieu, dict):
        raise LoiDuLieu(f"Tep {tep} phai co cau truc tu dien o cap ngoai cung.")

    logger.info("Da nap anh xa CLB tu %s: %d muc", tep, len(du_lieu))
    return du_lieu


def nap_du_lieu(cau_hinh: CauHinh | None = None) -> dict[str, pd.DataFrame]:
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
