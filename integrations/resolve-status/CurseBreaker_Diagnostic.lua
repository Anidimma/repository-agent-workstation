-- Report only Fusion profile locations and status capabilities in ResolveDebug.
-- Resolve's menu host can suppress print(), so end with one labelled diagnostic.
local r=resolve or (Resolve and Resolve()) or bmd.scriptapp("Resolve")
local f=fusion or fu or r:Fusion()
local function detail(fn)
  local ok,v=pcall(fn)
  return ok and tostring(v) or "unavailable"
end
local info={
  "profile="..detail(function() return f:MapPath("Profile:") end),
  "profiles="..detail(function() return f:MapPath("Profiles:") end),
  "session="..detail(function() return type(f:GetPrefs("Global.ResolveLuaBridge.RLBSession")) end),
  "io="..detail(function() return type(io.open) end),
  "bmd="..type(bmd),
  "fileexists="..detail(function() return type(bmd.fileexists) end),
  "wait="..detail(function() return type(bmd.wait) end),
  "fusion="..type(f),
  "writefile="..detail(function() return type(bmd.writefile) end),
  "pref="..detail(function() return type(f.SavePrefs) end)
}
error("CB_STATUS_DIAGNOSTIC "..table.concat(info," | "))
