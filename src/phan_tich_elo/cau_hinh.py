"""Doc va kiem tra tinh hop le cua tep cau hinh YAML cho du an."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinh, LoiTepKhongTonTai


class CauHinh:
    """Quan ly toan bo duong dan va tham so doc tu tep cau_hinh.yaml."""

    CAC_MUC_BAT_BUOC: tuple[str, ...] = (
        "thong_tin_nhom",
        "duong_dan",
        "loc_du_lieu",
        "phan_tich",
        "bieu_do",
        "tai_lap",
    )

    def __init__(self, du_lieu: dict[str, Any], duong_dan_tep: str | Path | None = None) -> None:
        """Khoi tao doi tuong cau hinh tu tu dien du lieu.
        
        Tham so:
            du_lieu: tu dien chua cac muc cau hinh da doc tu YAML.
            duong_dan_tep: duong dan tep cau hinh nguon (neu co doc tu tep).
        
        Ngoai le:
            LoiCauHinh: khi du_lieu rong hoac khong phai tu dien.
        """
        if not isinstance(du_lieu, dict) or not du_lieu:
            raise LoiCauHinh("Noi dung cau hinh phai la tu dien khong rong.")
        self._du_lieu: dict[str, Any] = du_lieu
        self._duong_dan_tep: Path | None = (
            Path(duong_dan_tep) if duong_dan_tep is not None else None
        )
        self.kiem_tra_hop_le()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path = "cau_hinh.yaml") -> "CauHinh":
        """Doc tep YAML va tra ve doi tuong CauHinh da khoi tao.
        
        Tham so:
            duong_dan: duong dan tuong doi toi tep cau_hinh.yaml.
            
        Tra ve:
            Doi tuong CauHinh chua du lieu tu tep.
            
        Ngoai le:
            LoiTepKhongTonTai: khi tep cau hinh khong ton tai.
            LoiCauHinh: khi tep sai cu phap YAML hoac noi dung khong hop le.
        """
        tep = Path(duong_dan)
        if not tep.exists() or not tep.is_file():
            raise LoiTepKhongTonTai(f"Khong tim thay tep cau hinh: {tep}")
        try:
            with open(tep, mode="r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except yaml.YAMLError as loi:
            raise LoiCauHinh(f"Tep cau hinh {tep} bi sai cu phap YAML: {loi}") from loi

        if not isinstance(du_lieu, dict):
            raise LoiCauHinh(f"Tep cau hinh {tep} phai co cau truc tu dien o cap ngoai cung.")

        return cls(du_lieu=du_lieu, duong_dan_tep=tep)

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Doc tep cau hinh mac dinh cau_hinh.yaml tai thu muc goc.
        
        Tra ve:
            Doi tuong CauHinh doc tu cau_hinh.yaml
        
        Ngoai le:
            LoiTepKhongTonTai: khi tep cau_hinh.yaml khong ton tai.
            LoiCauHinh: khi noi dung tep cau hinh khong hop le.
        """
        return cls.tu_tep("cau_hinh.yaml")

    def kiem_tra_hop_le(self) -> None:
        """Kiem tra du cac muc bat buoc va tinh hop le cua tham so cau hinh.
        
        Ngoai le:
            LoiCauHinh: khi thieu muc, sai kieu du lieu hoac tham so ngoai mien.
        """
        muc_thieu = [muc for muc in self.CAC_MUC_BAT_BUOC if muc not in self._du_lieu]
        if muc_thieu:
            ds_thieu = ", ".join(muc_thieu)
            raise LoiCauHinh(f"Thieu muc bat buoc trong cau hinh: {ds_thieu}")

        for muc in self.CAC_MUC_BAT_BUOC:
            if not isinstance(self._du_lieu[muc], dict):
                raise LoiCauHinh(f"Muc '{muc}' trong cau hinh phai la tu dien.")

        for khoa, gia_tri in self._du_lieu["duong_dan"].items():
            if not isinstance(gia_tri, str) or not gia_tri.strip():
                raise LoiCauHinh(f"Duong dan '{khoa}' phai la chuoi khong rong.")
            if Path(gia_tri).is_absolute():
                raise LoiCauHinh(f"Duong dan '{khoa}' khong duoc la duong dan tuyet doi: {gia_tri}")

        loc = self._du_lieu["loc_du_lieu"]
        ma_giai = loc.get("ma_giai_hop_le")
        if not isinstance(ma_giai, list) or not ma_giai:
            raise LoiCauHinh("ma_giai_hop_le phai la danh sach khong rong.")
        nam_bd = loc.get("nam_bat_dau")
        nam_kt = loc.get("nam_ket_thuc")
        if (isinstance(nam_bd, bool) or isinstance(nam_kt, bool) or not (isinstance(nam_bd, int) and isinstance(nam_kt, int))):
            raise LoiCauHinh("nam_bat_dau va nam_ket_thuc phai la so nguyen.")
        if nam_bd > nam_kt:
            raise LoiCauHinh(f"nam_bat_dau ({nam_bd}) khong duoc lon hon nam_ket_thuc ({nam_kt}).")

        pt = self._du_lieu["phan_tich"]
        moc = pt.get("moc_chenh_lech_elo")
        nhan = pt.get("nhan_nhom_elo")
        if not isinstance(moc, list) or len(moc) < 2:
            raise LoiCauHinh("moc_chenh_lech_elo phai la danh sach co it nhat 2 moc.")
        if not all(moc[i] < moc[i + 1] for i in range(len(moc) - 1)):
            raise LoiCauHinh("moc_chenh_lech_elo phai tang dan nghiem ngat.")
        if not isinstance(nhan, list) or len(nhan) != len(moc) - 1:
            raise LoiCauHinh("So luong nhan_nhom_elo phai bang so moc tru 1.")
        ty_le = pt.get("ty_le_khop_toi_thieu")
        if (isinstance(ty_le, bool) or not isinstance(ty_le, (int, float)) or not (0 < ty_le <= 1)):
            raise LoiCauHinh("ty_le_khop_toi_thieu phai nam trong khoang (0, 1].")

        dpi = self._du_lieu["bieu_do"].get("dpi")
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < 150:
            raise LoiCauHinh(f"Gia tri dpi phai la so nguyen >= 150, nhan: {dpi}")

        seed = self._du_lieu["tai_lap"].get("seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise LoiCauHinh("Gia tri seed phai la so nguyen.")

    def lay_duong_dan(self, ten_khoa: str) -> Path:
        """Tra ve duong dan Path theo ten khoa trong muc duong_dan.
        
        Tham so:
            ten_khoa: ten khoa duong dan trong cau_hinh.yaml (vd: 'raw_games').
        
        Tra ve:
            Doi tuong Path tuong ung.
            
        Ngoai le:
            LoiCauHinh: khi ten_khoa khong ton tai trong muc duong_dan.
        """
        duong_dan = self._du_lieu["duong_dan"]
        if ten_khoa not in duong_dan:
            raise LoiCauHinh(f"Khong tim thay khoa '{ten_khoa}' trong duong_dan.")
        return Path(duong_dan[ten_khoa])

    def lay(self, muc: str, khoa: str, mac_dinh: Any = None) -> Any:
        """Tra cuu mot gia tri bat ky theo ten muc va ten khoa.
        
        Tham so:
            muc: ten muc cap 1 trong cau_hinh.yaml.
            khoa: ten khoa ben trong muc do.
            mac_dinh: gia tri tra ve neu muc hoac khoa khong ton tai.
            
        Tra ve:
            Gia tri cau hinh tim thay hoac mac_dinh.
        """
        noi_dung_muc = self._du_lieu.get(muc)
        if not isinstance(noi_dung_muc, dict):
            return mac_dinh
        return noi_dung_muc.get(khoa, mac_dinh)

    @property
    def ma_giai_hop_le(self) -> list[str]:
        """Tra ve ban sao danh sach ma giai dau hop le."""
        return list(self._du_lieu["loc_du_lieu"]["ma_giai_hop_le"])

    @property
    def nam_bat_dau(self) -> int:
        """Tra ve nam bat dau loc du lieu."""
        return int(self._du_lieu["loc_du_lieu"]["nam_bat_dau"])

    @property
    def nam_ket_thuc(self) -> int:
        """Tra ve nam ket thuc loc du lieu."""
        return int(self._du_lieu["loc_du_lieu"]["nam_ket_thuc"])

    @property
    def moc_chenh_lech_elo(self) -> list[int | float]:
        """Tra ve ban sao danh sach cac moc chia nhom chenh lech Elo."""
        return list(self._du_lieu["phan_tich"]["moc_chenh_lech_elo"])

    @property
    def nhan_nhom_elo(self) -> list[str]:
        """Tra ve ban sao danh sach nhan cua cac nhom chenh lech Elo."""
        return list(self._du_lieu["phan_tich"]["nhan_nhom_elo"])

    @property
    def ty_le_khop_toi_thieu(self) -> float:
        """Tra ve nguong ty le khop Elo toi thieu (0 < ty_le <= 1)."""
        return float(self._du_lieu["phan_tich"]["ty_le_khop_toi_thieu"])

    @property
    def dpi(self) -> int:
        """Tra ve do phan giai dpi khi luu bieu do."""
        return int(self._du_lieu["bieu_do"]["dpi"])

    @property
    def seed(self) -> int:
        """Tra ve hat giong ngau nhien de dam bao tinh tai lap."""
        return int(self._du_lieu["tai_lap"]["seed"])

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta ngan gon cua doi tuong CauHinh."""
        nguon = str(self._duong_dan_tep) if self._duong_dan_tep else "tu_dien"
        return (
            f"CauHinh(nguon={nguon!r}, "
            f"nam={self.nam_bat_dau}-{self.nam_ket_thuc}, "
            f"dpi={self.dpi}, seed={self.seed})"
        )


    
    