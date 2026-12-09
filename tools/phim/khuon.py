"""Khuôn file của tập (pydantic v2): layout.json (SM-022, SM-126), dope_sheet.json, trang_thai.json.
    python -I -X utf8 -B tools/phim/khuon.py <file.json> [...]   tự nhận loại theo tên file; in từng lỗi; mã thoát 0 = đúng khuôn, 1 = sai.
Trong code: kiem_layout(path) / kiem_dope(path) / kiem_trang_thai(path) -> list[str] (rỗng là đạt).
layout chỉ nhận cách ghi SM-022: may.p, may.t, co (chốt 02/12). Cách cũ pos / nhin / co_canh báo lỗi."""
import json, pathlib, re, sys
from typing import Literal, Optional, Union
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import mau_may as _MM                               # 50 mẫu máy SM-210
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

CO_CANH = ('dac_ta', 'can', 'trung', 'toan', 'rong')
CHUYEN = ('dung', 'day', 'keo', 'lia', 'theo')                       # SM-150
KHAU_TT = ('storyboard', 'dope', 'trang', 'layout', '6L', '6A', '6B', 'phat_thu', 'phan_vai', 'thu_vai', 'cong')
BUOC_TT = ('dang_chay', 'cho_tra_loi', 'da_gop', 'tu_choi', 'loi_sinh', 'loi_trang', 'loi_khoa', 'san_sang_dang')
Vec3 = tuple[float, float, float]


class Mo(BaseModel):
    model_config = ConfigDict(extra='allow')       # trường thêm (mark, cheat, an, phai_thay…) giữ nguyên, không báo lỗi


# ---------- layout.json ----------
class Kho(BaseModel):                               # SM-126
    model_config = ConfigDict(extra='forbid')
    bac: Literal[2, 3, 4]
    sua: str = Field(min_length=1)
    anh_ab: str = Field(pattern=r'^ab_\d+_\d+\.jpg$')


class KeyMay(BaseModel):                             # một key máy chạy nhiều key (dung_may.py sinh từ mau_may)
    model_config = ConfigDict(extra='forbid')
    r: float = Field(ge=0, le=1)                    # mốc trong shot 0..1
    p: Vec3
    t: Vec3
    fov: float = Field(gt=0, lt=180)


def _gan(a, b, e=1e-2): return all(abs(x - y) <= e for x, y in zip(a, b))


class MayLayout(Mo):                                # SM-022: máy = p (vị trí), t (điểm ngắm); thêm p1/t1 nếu máy chạy
    p: Vec3
    t: Vec3
    p1: Optional[Vec3] = None                       # máy chạy: vị trí / điểm ngắm lúc hết shot; phải có cả hai hoặc không cái nào
    t1: Optional[Vec3] = None
    keys: Optional[list[KeyMay]] = None             # máy chạy nhiều key (mẫu máy SM-210): key đầu = p/t, key cuối = p1/t1

    @model_validator(mode='after')
    def _chay(self):
        if (self.p1 is None) != (self.t1 is None): raise ValueError('máy chạy phải có cả p1 và t1 (hoặc không cái nào)')
        k = self.keys
        if k is not None:
            if len(k) < 2: raise ValueError('keys phải có ít nhất 2 key')
            if k[0].r != 0 or k[-1].r != 1 or any(b.r < a.r for a, b in zip(k, k[1:])): raise ValueError('keys: r phải tăng dần từ 0 tới 1')
            if not (_gan(k[0].p, self.p) and _gan(k[0].t, self.t)): raise ValueError('keys: key đầu phải trùng p, t (chạy lại dung_may.py)')
            if self.p1 is None or not (_gan(k[-1].p, self.p1) and _gan(k[-1].t, self.t1)): raise ValueError('keys: key cuối phải trùng p1, t1 (chạy lại dung_may.py)')
        return self


class MauMay(BaseModel):                            # SM-210: cơ vị mở + vận kính + tham số, id đúng 50 mẫu
    model_config = ConfigDict(extra='forbid')
    co_vi: Optional[str] = None
    van_kinh: Optional[str] = None
    tham_so: dict = Field(default_factory=dict)

    @model_validator(mode='after')
    def _id(self):
        for i, nhom in ((self.co_vi, 'co_vi'), (self.van_kinh, 'van_kinh')):
            if i is not None and _MM.DS.get(i, {}).get('nhom') != nhom: raise ValueError(f'{nhom} "{i}" không có trong 50 mẫu SM-210 (không có mẫu hợp thì ghi "tự do")')
        if self.co_vi is None and self.van_kinh is None: raise ValueError('mau_may cần co_vi hoặc van_kinh (không có mẫu hợp thì ghi "tự do")')
        return self


CACH_CU = {'pos': 'may.p', 'nhin': 'may.t', 'co_canh': 'co'}   # cách ghi cũ -> cách đúng SM-022


class LayoutShot(Mo):
    shot: int = Field(ge=1)
    cau: int = Field(ge=1)
    may: MayLayout
    fov: float = Field(gt=0, lt=180)
    co: Literal[CO_CANH]
    ly_do: str = Field(min_length=15)
    kho: Optional[Kho] = None
    mau_may: Optional[Union[Literal['tự do'], MauMay]] = None   # SM-210

    @model_validator(mode='after')
    def _da_dung(self):
        m = self.mau_may
        if isinstance(m, MauMay) and m.van_kinh not in (None, 'static_shot') and self.may.keys is None:
            raise ValueError(f'mau_may {m.van_kinh} chưa có keys: chạy tools/phim/dung_may.py --tap <tập>')
        return self

    @model_validator(mode='before')
    @classmethod
    def _sm022(cls, d):
        """SM-022: không ghi pos / nhin / co_canh; máy ghi {"may": {"p": [...], "t": [...]}}, cỡ ghi "co"."""
        if isinstance(d, dict):
            cu = [f'{k} (phải ghi {v})' for k, v in CACH_CU.items() if k in d]
            if cu: raise ValueError('cách ghi cũ không còn nhận: ' + ', '.join(cu))
        return d

    @field_validator('ly_do')
    @classmethod
    def _ly_do(cls, v):
        if not v.strip(): raise ValueError('ly_do rỗng')
        return v


class Layout(BaseModel):
    shots: list[LayoutShot]

    @model_validator(mode='after')
    def _khong_trung(self):
        thay, trung = set(), []
        for s in self.shots:
            if s.shot in thay: trung.append(s.shot)
            thay.add(s.shot)
        if trung: raise ValueError(f'shot trùng: {", ".join(map(str, sorted(set(trung))))}')
        return self


# ---------- dope_sheet.json ----------
class Nhip(Mo):
    t: float = Field(ge=0)
    chu: str
    anim: str
    mat: str
    tay: str
    than: str
    dau: str
    nhin: str


class Vai(Mo):
    toa_do: tuple[float, float]
    trong_khung: bool
    nen: bool
    nhip: list[Nhip]

    @model_validator(mode='after')
    def _nhip_tang(self):
        t = [n.t for n in self.nhip]
        if any(b < a for a, b in zip(t, t[1:])): raise ValueError(f'nhịp lùi giờ: {t}')
        return self


class DopeShot(Mo):
    shot: int = Field(ge=1)
    cau: int = Field(ge=1)
    start: float = Field(ge=0)
    end: float
    co: Literal[CO_CANH]
    chu: str
    cd: Literal[CHUYEN]
    ly_do: str
    loi: str
    vai: dict[str, Vai]
    dao_cu: list[dict]
    am_thanh: list[dict]
    vfx: list[dict]

    @model_validator(mode='after')
    def _gio(self):
        if self.end <= self.start: raise ValueError(f'end {self.end} không sau start {self.start}')
        return self


class DopeSheet(Mo):
    phim: str
    shot: list[DopeShot] = Field(min_length=1)

    @model_validator(mode='after')
    def _lien(self):
        S = self.shot; L = []
        so = [s.shot for s in S]
        if len(set(so)) != len(so): L.append('shot trùng: ' + ', '.join(str(n) for n in sorted({n for n in so if so.count(n) > 1})))
        for a, b in zip(S, S[1:]):
            if abs(b.start - a.end) > .005: L.append(f'giờ không liền: shot {a.shot} hết {a.end} nhưng shot {b.shot} bắt đầu {b.start}')
            if b.cau < a.cau: L.append(f'câu lùi: shot {b.shot} câu {b.cau} sau câu {a.cau}')
        if L: raise ValueError('; '.join(L))
        return self


# ---------- trang_thai.json ----------
class TrangThaiKhau(Mo):
    buoc: Literal[BUOC_TT]
    cho: str
    gio: str = Field(pattern=r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$')
    vong: Optional[int] = Field(None, ge=1)
    tran: Optional[int] = Field(None, ge=1)
    nang: Optional[int] = Field(None, ge=0)
    nhe: Optional[int] = Field(None, ge=0)
    phieu_mat: list[str] = []

    @model_validator(mode='after')
    def _tran(self):
        if self.vong and self.vong > (self.tran or 2) and self.buoc not in ('tu_choi',):
            raise ValueError(f'vòng {self.vong} vượt trần {self.tran or 2}')
        return self


class TrangThai(BaseModel):
    khau: dict[Literal[KHAU_TT], TrangThaiKhau]


# ---------- kiểm ----------
def _viet(e: ValidationError, ten, ds=None):
    """Lỗi pydantic -> câu tiếng Việt có số shot."""
    L = []
    for x in e.errors():
        loc = list(x['loc']); noi = []
        if ds is not None and len(loc) >= 2 and loc[0] in ('shots', 'shot') and isinstance(loc[1], int):
            s = ds[loc[1]] if loc[1] < len(ds) else {}; noi.append(f'shot {s.get("shot", "?") if isinstance(s, dict) else "?"}'); loc = loc[2:]
        elif loc and loc[0] == 'khau': noi.append(f'khâu {loc[1]}' if len(loc) > 1 else 'khâu'); loc = loc[2:]
        if x['type'] == 'missing' and loc and isinstance(loc[-1], int):   # vd pos.2: thiếu phần tử thứ 3 của bộ 3 toạ độ
            L.append(f'{ten}: ' + ' '.join(noi + ['.'.join(str(c) for c in loc[:-1])]) + f': thiếu toạ độ thứ {loc[-1] + 1}'); continue
        o = '.'.join(str(c) for c in loc)
        msg = x['msg'].replace('Value error, ', ''); c = x.get('ctx') or {}
        msg = {'missing': 'thiếu ô bắt buộc', 'literal_error': f'giá trị lạ "{x.get("input")}", phải là {c.get("expected", "")}'.replace(' or ', ' hoặc '),
               'string_pattern_mismatch': f'sai mẫu "{x.get("input")}" (mẫu {c.get("pattern")})',
               'string_too_short': f'quá ngắn ({len(str(x.get("input")))} ký tự, cần ≥ {c.get("min_length")})',
               'too_short': f'quá ít phần tử (cần ≥ {c.get("min_length")})', 'too_long': f'thừa phần tử (tối đa {c.get("max_length")})',
               'tuple_too_short': 'thiếu toạ độ', 'tuple_too_long': 'thừa toạ độ', 'extra_forbidden': 'ô lạ, không có trong khuôn',
               'float_parsing': 'phải là số', 'int_parsing': 'phải là số nguyên', 'int_from_float': 'phải là số nguyên',
               'greater_than_equal': f'phải ≥ {c.get("ge")}', 'greater_than': f'phải > {c.get("gt")}', 'less_than': f'phải < {c.get("lt")}',
               'bool_parsing': 'phải là true/false', 'dict_type': 'phải là object', 'list_type': 'phải là danh sách',
               'string_type': 'phải là chữ'}.get(x['type'], msg)
        L.append(f'{ten}: ' + ' '.join(noi + ([o] if o else [])) + f': {msg}')
    return L


def _doc(path, ten):
    p = pathlib.Path(path)
    if not p.exists(): return None, [f'thiếu {ten} ({p})']
    try: return json.loads(p.read_text(encoding='utf8')), []
    except json.JSONDecodeError as e: return None, [f'{ten}: JSON hỏng dòng {e.lineno} cột {e.colno}: {e.msg}']


def kiem_layout(path) -> list[str]:
    d, L = _doc(path, 'layout.json')
    if L: return L
    ds = d if isinstance(d, list) else d.get('shots') if isinstance(d, dict) else None
    if not isinstance(ds, list): return ['layout.json: phải là danh sách hoặc {"shots": [...]}']
    so = [x.get('shot') for x in ds if isinstance(x, dict)]
    trung = sorted({n for n in so if so.count(n) > 1}, key=str)
    L = [f'layout.json: shot trùng: {", ".join(map(str, trung))}'] if trung else []   # báo cả khi shot còn lỗi khác
    try: Layout(shots=ds)
    except ValidationError as e: L += [x for x in _viet(e, 'layout.json', ds) if 'shot trùng' not in x]
    return L


def kiem_dope(path) -> list[str]:
    d, L = _doc(path, 'dope_sheet.json')
    if L: return L
    try: DopeSheet.model_validate(d); return []
    except ValidationError as e: return _viet(e, 'dope_sheet.json', d.get('shot') if isinstance(d, dict) else None)


def kiem_trang_thai(path) -> list[str]:
    d, L = _doc(path, 'trang_thai.json')
    if L: return L
    try: TrangThai(khau=d); return []
    except ValidationError as e: return _viet(e, 'trang_thai.json')


KIEM = {'layout': kiem_layout, 'dope_sheet': kiem_dope, 'trang_thai': kiem_trang_thai}


def main(a=None):
    a = sys.argv[1:] if a is None else a
    if not a: print(__doc__); return 2
    tong = 0
    for f in a:
        k = next((v for t, v in KIEM.items() if re.search(t, pathlib.Path(f).stem)), None)
        if not k: print(f'{f}: không biết loại (tên phải chứa layout / dope_sheet / trang_thai)'); tong += 1; continue
        L = k(f); tong += len(L)
        print(f'{f}: ' + ('ĐÚNG KHUÔN' if not L else f'{len(L)} lỗi'))
        for x in L: print('  ' + x)
    return 1 if tong else 0


if __name__ == '__main__': sys.exit(main())
