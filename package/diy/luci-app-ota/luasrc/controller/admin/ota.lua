--[[
LuCI - Lua Configuration Interface
Copyright 2021 jjm2473
]]--

module("luci.controller.admin.ota",package.seeall)
require "luci.util"

function index()
  if not nixio.fs.access("/bin/ota", "x") then
    return
  end

  entry({"admin", "system", "ota"}, alias("admin", "system", "ota", "index"), _("OTA"), 69)
  entry({"admin", "system", "ota", "index"}, post_on({ apply = "1" }, "action_ota"), _("OTA"), 1)
  entry({"admin", "system", "ota", "config"}, cbi("admin_system/ota_config"), _("Configuration"), 2)
  entry({"admin", "system", "ota", "check"}, post("action_check"))
  entry({"admin", "system", "ota", "download"}, post("action_download"))
  entry({"admin", "system", "ota", "progress"}, call("action_progress"))
  entry({"admin", "system", "ota", "cancel"}, post("action_cancel"))
end

local function ota_exec(cmd)
  local nixio = require "nixio"
  local fs   = require "nixio.fs"
  local rshift  = nixio.bit.rshift

  local oflags = nixio.open_flags("wronly", "creat")
  local lock, code, msg = nixio.open("/var/lock/ota_api.lock", oflags)
  if not lock then
    return 255, "", "Open stdio lock failed: " .. msg
  end

  -- Acquire lock
  local stat, code, msg = lock:lock("tlock")
  if not stat then
    lock:close()
    return 255, "", "Lock stdio failed: " .. msg
  end

  local r = os.execute(cmd .. " >/var/log/ota.stdout 2>/var/log/ota.stderr")
  local e = fs.readfile("/var/log/ota.stderr")
  local o = fs.readfile("/var/log/ota.stdout")

  fs.unlink("/var/log/ota.stderr")
  fs.unlink("/var/log/ota.stdout")

  lock:lock("ulock")
  lock:close()

  o, e = o or "", e or ""
  if r == 256 and e == "" then
    e = "os.execute failed, is /var/log full or not existed?"
  end
  -- os.execute 返回 wait 原始状态：被信号杀死时高 8 位为 0，不能当成成功
  if r % 256 ~= 0 then
    return 255, o, (e ~= "" and e .. " " or "") .. "ota killed by signal"
  end
  return rshift(r, 8), o, e
end

local function image_supported(image)
  return (os.execute("sysupgrade -T %q >/dev/null" % image) == 0)
end

local function fork_exec(command)
	local pid = nixio.fork()
	if pid > 0 then
		return
	elseif pid == 0 then
		-- change to root dir
		nixio.chdir("/")

		-- patch stdin, out, err to /dev/null
		local null = nixio.open("/dev/null", "w+")
		if null then
			nixio.dup(null, nixio.stderr)
			nixio.dup(null, nixio.stdout)
			nixio.dup(null, nixio.stdin)
			if null:fileno() > 2 then
				null:close()
			end
		end

		-- replace with target command
		nixio.exec("/bin/sh", "-c", command)
	end
end

function action_ota()
  local image_tmp = "/tmp/firmware.img"
  local http = require "luci.http"
  if http.formvalue("apply") == "1" then
    if not luci.dispatcher.test_post_security() then
      return
    end
    if not image_supported(image_tmp) then
      luci.template.render("admin_system/ota", {image_invalid = true})
      return
    end
    local keep = (http.formvalue("keep") == "1") and "" or "-n"
    -- Soft pre-OTA backup (istoreos-ops). Never blocks flash on failure/disk-full.
    local bak_note = ""
    if os.execute("test -x /usr/sbin/istoreos-bak") == 0 then
      local br = os.execute("/usr/sbin/istoreos-bak backup --reason=ota-flash >/tmp/istoreos-bak-ota.out 2>/tmp/istoreos-bak-ota.err")
      if br == 0 then
        bak_note = "<br />" .. luci.i18n.translate("Pre-OTA config backup saved under /etc/istoreos-bak/.")
      else
        bak_note = "<br />" .. luci.i18n.translate("Pre-OTA backup skipped or failed (disk full?) — flashing continues. See /tmp/istoreos-bak-ota.err")
      end
    end
    luci.template.render("admin_system/ota_flashing", {
      title = luci.i18n.translate("Flashing…"),
      msg   = luci.i18n.translate("The system is flashing now.<br /> DO NOT POWER OFF THE DEVICE!<br /> Wait a few minutes before you try to reconnect. It might be necessary to renew the address of your computer to reach the device again, depending on your settings.")
        .. "<br />" .. luci.i18n.translate("If you are not automatically redirected to the login page in 2 minutes, please try to manually entering the address or <a href='/'>click here</a> to refresh.")
        .. "<br />" .. luci.i18n.translate("If the device has an LED status indicator, you can also check it.")
        .. bak_note,
      addr  = (#keep > 0) and "192.168.1.1" or nil
    })
    fork_exec("sleep 1; [ -x /etc/init.d/pppoe-graceful-down ] && /etc/init.d/pppoe-graceful-down stop >/dev/null 2>&1 || true; /sbin/sysupgrade %s %q" %{ keep, image_tmp })
  else
    luci.template.render("admin_system/ota")
  end
end

function action_check()
  local r,o,e = ota_exec("ota check")
  local code, msg = 500, e
  if r == 0 or r == 1 or r == 2 then
    code, msg = r, o
  end
  luci.http.prepare_content("application/json")
  luci.http.write_json({ code = code, msg = msg })
end

function action_download()
  local r,_,e = ota_exec("ota download")
  luci.http.prepare_content("application/json")
  luci.http.write_json({ code = (r == 0) and 0 or 500, msg = (r == 0) and "" or e })
end

function action_progress()
  local r,o,e = ota_exec("ota progress")
  local code, msg = 500, e
  if r == 0 then
    code, msg = 0, "done"
  elseif r == 1 or r == 2 or r == 3 or r == 254 then
    code, msg = r, o
  end
  luci.http.prepare_content("application/json")
  luci.http.write_json({ code = code, msg = msg })
end

function action_cancel()
  local r,_,e = ota_exec("ota cancel")
  luci.http.prepare_content("application/json")
  luci.http.write_json({ code = (r == 0) and 0 or 500, msg = (r == 0) and "ok" or e })
end
