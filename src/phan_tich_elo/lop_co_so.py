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
        """Khoi tao nguon du lieu voi duong dan tep va danh sach cot bat buoc.
        
        Tham so:
            duong_dan: duong dan tuong doi toi tep du lieu
            cot_bat_buoc: danh sach ten cac cot phai co trong bang
        """
        self._duong_dan: Path = Path(duong_dan)
        self._cot_bat_buoc: tuple[str, ...] = tuple(cot_bat_buoc)

    @property
    def duong_dan(self) -> Path:
        """Tra ve duong dan tep du lieu.
        
        Tra ve:
             Doi tuong Path tro toi tep du lieu.
        """
        return self._duong_dan

    @property
    def cot_bat_buoc(self) -> tuple[str, ...]:
        """Tra ve danh sach cot bat buoc o dang bat bien.
        
        Tra ve:
            Tuple chua ten cac cot bat buoc.
        """
        return self._cot_bat_buoc

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu nguon va tra ve DataFrame tho.
        
        Tra ve:
            Bang du lieu tho sau khi kiem tra ton tai va cot bat buoc.
        
        Ngoai le:
            LoiTepKhongTonTai: khi tep du lieu khong ton tai.
            LoiThieuCot: khi bang thieu it nhat mot cot bat buoc.
            LoiBangRong: khi bang khong co dong du lieu nao.
        """
        pass

    def kiem_tra_ton_tai(self) -> None:
        """Kiem tra tep du lieu co ton tai va la tep hop le hay khong.
        
        Ngoai le:
            LoiTepKhongTonTai: khi duong dan khong ton tai hoac khong phai la tep.
        """
        if not self._duong_dan.exists() or not self._duong_dan.is_file():
            raise LoiTepKhongTonTai(f"Khong tim thay tep du lieu: {self._duong_dan}")

    def kiem_tra_cot(self, df: pd.DataFrame) -> None:
        """Kiem tra bang du lieu khong rong va co du cac cot bat buoc.
        
        Tham so:
            df: bang du lieu tho vua doc tu tep.

        Ngoai le:
            LoiBangRong: khi bang khong co dong du lieu nao.
            LoiThieuCot: khi bang thieu it nhat mot cot bat buoc.
        """
        if df.empty:
            raise LoiBangRong(f"Tep {self._duong_dan} khong co dong du lieu nao.")
        cot_thieu = [cot for cot in self._cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            ds_thieu = ", ".join(cot_thieu)
            raise LoiThieuCot(f"Tep {self._duong_dan} thieu cot bat buoc: {ds_thieu}")

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong phuc vu ghi nhat ky va go loi.
        
        Tra ve:
            Chuoi co dang TenLop(duong_dan='...').
        """
        return f"{type(self).__name__}(duong_dan='{self._duong_dan}')"

    def __eq__(self, other: object) -> bool:
        """So sanh hai nguon du lieu co cung loai va tro toi cung tep hay khong.

        Tham so:
            other: doi tuong can so sanh.

        Tra ve:
            True neu cung lop va cung duong dan chuan hoa; nguoc lai la False.
        """
        if not isinstance(other, NguonDuLieu) or type(self) is not type(other):
            return False
        return self._duong_dan.resolve() == other._duong_dan.resolve()       
