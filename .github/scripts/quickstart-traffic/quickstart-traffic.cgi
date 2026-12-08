#!/usr/bin/lua
--[[
  QuickStart homepage WAN traffic (§六十六): short request, polled ~1Hz by index.js.
  Data comes from quickstart-trafficd (/var/run/quickstart-traffic.json).
  Auth: valid LuCI sysauth cookie, checked via ubus session.get (not public).
  503 when the collector is not running, so the page clears instead of
  showing stale numbers.
]]

local DATA = "/var/run/quickstart-traffic.json"
local STALE = 5 -- seconds

local function reply(status, body)
	io.write("Status: ", status, "\r\n")
	io.write("Content-Type: application/json; charset=utf-8\r\n")
	io.write("Cache-Control: no-store\r\n\r\n")
	io.write(body)
	io.flush()
end

local function get_cookie(name)
	local cookie = os.getenv("HTTP_COOKIE") or ""
	for part in string.gmatch(cookie, "[^;]+") do
		local k, v = string.match(part, "^%s*([^=]+)%s*=%s*(.-)%s*$")
		if k == name and v and #v > 0 then
			return v
		end
	end
	return nil
end

local function sanitize_sid(sid)
	if not sid then return nil end
	if not string.match(sid, "^[%w%-_]+$") then return nil end
	if #sid < 8 or #sid > 128 then return nil end
	return sid
end

local function session_ok()
	local ok, ubus = pcall(require, "ubus")
	if not ok then return false end
	local conn = ubus.connect()
	if not conn then return false end
	local good = false
	for _, key in ipairs({"sysauth_https", "sysauth_http", "sysauth"}) do
		local sid = sanitize_sid(get_cookie(key))
		if sid then
			local res = conn:call("session", "get", { ubus_rpc_session = sid })
			if type(res) == "table" and type(res.values) == "table"
				and res.values.username then
				good = true
				break
			end
		end
	end
	conn:close()
	return good
end

if not session_ok() then
	reply("403 Forbidden", '{"error":"unauthorized"}\n')
	os.exit(0)
end

local f = io.open(DATA, "r")
local body = f and f:read("*a") or nil
if f then f:close() end

local updated = body and tonumber(string.match(body, '"updated":(%d+)'))
if not updated or math.abs(os.time() - updated) > STALE then
	reply("503 Service Unavailable", '{"error":"collector not running"}\n')
	os.exit(0)
end

reply("200 OK", body)
