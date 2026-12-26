-- No connection to a real application. Exercise the template against stub objects.
local script=assert(loadfile("integrations/resolve-status/CurseBreaker_MediaTest.lua.in"))
local projectName="unrelated"
local tracks={{},{}}
local project, timeline, pool, folder = {},{},{},{}
local imports=0
local rendered=false
local host={GetProjectManager=function() return {GetCurrentProject=function() return project end} end}
function project:GetName() return projectName end
function project:GetUniqueId() return "p1" end
function project:IsRenderingInProgress() return false end
function project:GetTimelineCount() return 0 end
function project:GetMediaPool() return pool end
function project:GetRenderFormats() return {MP4="mp4"} end
function project:GetRenderCodecs() return {["H.264"]="h264"} end
function project:GetCurrentTimeline() return timeline end
function project:SetCurrentRenderMode(i) return i==1 end
function project:SetCurrentRenderFormatAndCodec(f,c) return f=="mp4" and c=="h264" end
function project:SetRenderSettings(s) return s.ExportVideo and s.ExportAudio and s.FormatWidth==1280 end
function project:AddRenderJob() return "new-job" end
function project:StartRendering(ids) assert(#ids==1 and ids[1]=="new-job");rendered=true;return true end
function pool:GetRootFolder() return folder end
function folder:GetSubFolderList() return {__flags=1} end
function folder:GetClipList() return {__flags=1} end
function pool:AddSubFolder() return folder end
function pool:SetCurrentFolder() return true end
function pool:ImportMedia(list) imports=imports+1;return list end
function pool:CreateEmptyTimeline() return timeline end
function timeline:GetUniqueId() return "t1" end
function timeline:GetStartFrame() return 86400 end
function timeline:GetSettings() return {timelineFrameRate="24"} end
function timeline:GetItemListInTrack(kind) return tracks[kind=="video" and 1 or 2] end
function pool:AppendToTimeline(items)
  local item=items[1]
  local track=tracks[item.mediaType]
  assert(item.recordFrame==86400+144*#track)
  track[#track+1]=item
  return {{GetEnd=function() return 86544 end}}
end
setfenv(script,{resolve=host,assert=assert,type=type,ipairs=ipairs,pairs=pairs,
  pcall=pcall,error=error,print=print,tostring=tostring,tonumber=tonumber,math=math,string=string})
assert(not pcall(script) and imports==0)
projectName="CurseBreaker_MCP_Test"
script()
assert(imports==3 and rendered)
print("PASS: project guard, imports, audio positioning, still, single job")
