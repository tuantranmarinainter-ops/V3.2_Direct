"""Vật liệu mặc định cho đồ cầm tay do thu_vai.do_vat dựng sẵn (but_co, giay_moi, so_co, mic): tập không khai trong dao_cu/vat_lieu.json vẫn vẽ được.
Dùng chung: thu_vai.py, chup_3d.py, mau_gn.py (VL = {**VL_MAC_DINH, **vật liệu tập})."""
VL_MAC_DINH = {   # vật liệu mặc định cho đồ cầm tay do_vat dựng sẵn (but_co, giay_moi, so_co, mic) — tập không khai trong dao_cu/vat_lieu.json vẫn vẽ được
    'giay_moi|To': dict(mau='#e9e0c8', anh='giay_moi', nham=.9, kim=0., cu=.1), 'so_co|Bia': dict(mau='#3b5f8a', anh='bia', nham=.8, kim=0., cu=.3),
    'so_co|Ruot': dict(mau='#f2ecdc', anh='giay_ke', nham=.9, kim=0., cu=.1), 'but_co|But': dict(mau='#2f62b5', anh='nhua', nham=.3, kim=0., cu=.1),
    'but_co|Ngoi': dict(mau='#b9c2c8', anh='kim_xuoc', nham=.25, kim=.8, cu=0.), 'mic|Dau': dict(mau='#98a4ab', anh='luoi_mic', nham=.4, kim=.7, cu=.1),
    'mic|Can': dict(mau='#232a2f', anh='nhua', nham=.5, kim=0., cu=.2)}
