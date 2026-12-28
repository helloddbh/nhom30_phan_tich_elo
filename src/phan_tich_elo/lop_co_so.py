"""Cac lop ngoai le va lop truu tuong dung chung cho du an."""

from abc import ABC, abstractmethod
from pathlib import Path

import pandas as pd


class LoiDuLieu(Exception):
    """Ngoai le goc cho cac loi lien quan den du lieu."""
    pass


class LoiCauHinh(LoiDuLieu):
    """Loi xay ra khi tep cau hinh thieu hoac sai gia tri."""
    pass


class LoiTepKhongTonTai(LoiDuLieu):
    """Loi xay ra khi tep du lieu dau vao khong ton tai."""
    pass


class LoiThieuCot(LoiDuLieu):
    """Loi xay ra khi bang du lieu thieu cot bat buoc."""
    pass


class LoiBangRong(LoiDuLieu):
    """Loi xay ra khi bang du lieu rong."""
    pass


class LoiGhepBang(LoiDuLieu):
    """Loi xay ra khi ghep cac bang du lieu bi loi."""
    pass


class NguonDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien chung cho moi nguon du lieu dau vao."""
    def __init__(self, duong_dan: str | Path, cot_bat_buoc: list[str]) -> None:
        """Khoi tao nguon du lieu voi duong dan tep va danh sach cot bat buoc."""
        self._duong_dan: Path = Path(duong_dan)
        self._cot_bat_buoc: tuple[str, ...] = tuple(cot_bat_buoc)

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep du lieu."""
        return self._duong_dan

    @property
    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve danh sach cot bat buoc o dang bat bien."""
        return self._cot_bat_buoc

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve DataFrame tho."""
        pass

    def kiem_tra_ton_tai(self) -> None:
        """Kiem tra tep du lieu co ton tai va la tep hop le hay khong."""
        if not self._duong_dan.exists() or not self._duong_dan.is_file():
            raise LoiTepKhongTonTai(f"Khong tim thay tep du lieu: {self._duong_dan}")

    def kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra bang du lieu khong rong va co du cac cot bat buoc."""
        if df.empty:
            raise LoiBangRong(f"Tep {self._duong_dan} khong co dong du lieu nao.")
        cot_thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            ds_thieu = ", ".join(cot_thieu)
            raise LoiThieuCot(f"Tep {self._duong_dan} thieu cot bat buoc: {ds_thieu}")

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong phuc vu ghi nhat ky va go loi."""
        return f"{type(self).__name__}(duong_dan='{self._duong_dan}')"

    def __eq__(self, other: object) -> bool:
        """So sanh hai nguon du lieu co cung loai va tro toi cung tep hay khong."""
        if not isinstance(other, NguonDuLieu) or type(self) is not type(other):
            return False
        return self._duong_dan.resolve() == other._duong_dan.resolve()       
