local bridge = assert(loadfile("integrations/resolve-status/CurseBreaker_Status.lua.in"))("RLB_BRIDGE_TESTING")
print("Lua compiled. Bridge version "..bridge.VERSION)
local r = bridge.acquire_resolve()
if not r then print("NO_LOCAL_RESOLVE"); return end
print("API: "..r:GetProductName().." "..r:GetVersionString())
local p = r:GetProjectManager():GetCurrentProject()
if not p or p:GetName() ~= "CurseBreaker_MCP_Test" then print("TEST_PROJECT_NOT_ACTIVE"); return end
print("TEST_PROJECT_ACTIVE")
local f = r:Fusion()
if f then print("Profile: "..tostring(f:MapPath("Profile:"))) end
