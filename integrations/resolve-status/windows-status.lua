-- No project access, preference changes, file reads or execution of request code.
local function windows_status()
  local r = acquire_resolve()
  assert(r, "Resolve API unavailable")
  assert(type(bmd.wait)=="function" and type(bmd.fileexists)=="function","Missing host functions")
  local path = STATE_DIR_STAMP .. "/cb-status.ready"
  local function field(value)
    return (tostring(value):gsub("[^%w._%-]","_"):sub(1,64))
  end
  local function request()
    if not file_exists(path) then return nil end
    local id = ""
    for i=0,63 do id=id..(file_exists(path..".bit"..i) and "1" or "0") end
    if file_exists(path) then return id end
  end
  local last
  while true do
    bmd.wait(0.10)
    local id=request()
    if id and id~=last then
      last=id
      local product=assert(call_string(r,"GetProductName"))
      local version=assert(call_string(r,"GetVersionString"))
      local line="CB_STATUS_V1 "..id.." "..field(product).." "..field(version).." "..tostring(bmd_call("getpid") or 0)
      if type(print)=="function" then pcall(print,line.." print END") end
      -- On hosts with muted print, only a terminating diagnostic reaches ResolveDebug.
      bmd.wait(1)
      if request()==id then error(line.." once END") end
    end
  end
end
if MODE ~= "RLB_BRIDGE_TESTING" and STATE_DIR_STAMP:match("^%a:/") then
  windows_status()
  return
end
