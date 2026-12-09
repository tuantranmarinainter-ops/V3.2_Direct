# -*- coding: utf-8 -*-
"""In 1 đoạn Luau để dán vào execute_luau: nạp mọi module viết hoa của tools/v32/kiem_luau (KIEM_CAU -> tên Studio KIEM, DOC_CAU, CHAY, KIEM_*, MAT_CAM...)
vào ServerStorage.KIEM_LUAU qua cầu may_kho (GET /kiem/<ten>.luau). Xoá và tạo lại cả Folder mỗi lần: Studio nhớ đệm module theo Instance.

  python -I -X utf8 tools/kho_kit/may_kho.py --cong 8786 --tap-goc .      # bật cầu trước
  python -I -X utf8 tools/v32/kiem_luau/nap_kiem.py [--cong 8786]          # in đoạn Luau
  -> dán vào execute_luau; xong: require(game.ServerStorage.KIEM_LUAU.KIEM).chay("b2", "<tập>")
"""
import argparse, sys
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

DIR = Path(__file__).resolve().parent


def ten_module():
    """Tệp .luau có tên viết hoa (KIEM, DOC_CAU, CHAY, KIEM_CHUNG...). doc_lune/kiem.luau là của lune, không nạp."""
    return sorted(p.stem for p in DIR.glob("*.luau") if p.stem == p.stem.upper())


# KIEM_CAU.luau là cửa vào Studio; tên module trong Studio là KIEM. Không đặt tệp tên KIEM.luau vì trên Windows
# trùng kiem.luau (CLI lune): hệ tệp không phân biệt hoa thường.
TEN_STUDIO = {"KIEM_CAU": "KIEM"}


def luau(cong=8786, ten=None):
    ten = ten or ten_module()
    ds = ", ".join('{"%s", "%s"}' % (t, TEN_STUDIO.get(t, t)) for t in ten)
    return f'''local SS = game:GetService("ServerStorage")
local H = game:GetService("HttpService")
local cu = SS:FindFirstChild("KIEM_LUAU")
if cu then cu:Destroy() end
local F = Instance.new("Folder"); F.Name = "KIEM_LUAU"
for _, cap in ipairs({{{ds}}}) do
	local ten = cap[1]
	local ok, s = pcall(function() return H:GetAsync("http://127.0.0.1:{cong}/kiem/" .. ten .. ".luau", true) end)
	if not ok then
		error("nap_kiem: không gọi được máy cầu may_kho cổng {cong} (" .. tostring(s) .. "). Bật: python -I -X utf8 tools/kho_kit/may_kho.py --cong {cong} --tap-goc .", 0)
	end
	local m = Instance.new("ModuleScript"); m.Name = cap[2]; m.Source = s; m.Parent = F
end
F.Parent = SS
return "KIEM_LUAU nạp " .. #F:GetChildren() .. " module"'''


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--cong", type=int, default=8786)
    a = ap.parse_args(argv)
    print(luau(a.cong))


if __name__ == "__main__":
    main()
