class LoiDuLieu(Exception):
    """Ngoai le goc cho cac loi lien quan den du lieu."""
    pass


class LoiCauHinh(LoiDuLieu):
    """Loi xay ra khi tep cau hinh thieu hoac sai gia tri."""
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