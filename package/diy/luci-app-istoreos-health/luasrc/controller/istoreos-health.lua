--[[
LuCI controller — 服务 → 健康巡检
]]--

module("luci.controller.istoreos-health", package.seeall)

local fs = require "nixio.fs"

function index()
	if not fs.access("/etc/config/istoreos-health") then
		return
	end
	entry({"admin", "services", "istoreos-health"}, cbi("istoreos-health"), _("Health Check"), 92).dependent = true
	entry({"admin", "services", "istoreos-health", "test_telegram"}, post("action_test_telegram")).leaf = true
	entry({"admin", "services", "istoreos-health", "run_health"}, post("action_run_health")).leaf = true
end

-- os.execute 返回 wait 原始状态：被信号杀死时低 8 位非零，不能当成成功
local function exec(cmd)
	local out, err = "/tmp/istoreos-health-luci.out", "/tmp/istoreos-health-luci.err"
	local r = os.execute(cmd .. " >" .. out .. " 2>" .. err)
	local o, e = fs.readfile(out) or "", fs.readfile(err) or ""
	fs.unlink(out)
	fs.unlink(err)
	if r % 256 ~= 0 then
		return 255, o, e
	end
	return math.floor(r / 256), o, e
end

function action_test_telegram()
	local code, o, e = exec("/usr/sbin/istoreos-health-notify test-telegram")
	o = o:gsub("bot%d+:%S+", "bot***:***")
	e = e:gsub("bot%d+:%S+", "bot***:***")
	luci.http.prepare_content("application/json")
	luci.http.write_json({ code = code, msg = (o ~= "" and o or e) })
end

function action_run_health()
	local code, o, e = exec("/usr/sbin/istoreos-health")
	luci.http.prepare_content("application/json")
	luci.http.write_json({ code = code, msg = fs.readfile("/tmp/istoreos-health.report") or o, err = e })
end
