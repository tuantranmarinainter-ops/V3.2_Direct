local RS = game:GetService("ReplicatedStorage")
local function thu(cha, ten) local f = cha:FindFirstChild(ten) if not f then f = Instance.new("Folder") f.Name = ten f.Parent = cha end return f end
local K = thu(RS, "KIT_LOI")
local T = thu(K, "Mat") local s = T:FindFirstChild("mat_cam") if not s then s = Instance.new("ModuleScript") s.Name = "mat_cam" s.Parent = T end
s.Source = [====[
return [==[
cam * 25 28 29 64 69 74
]==]
]====]
return "mat_cam ok " .. #s.Source
