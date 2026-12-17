local http = require "luci.http"
local fs = require "nixio.fs"

module("luci.controller.quickstart", package.seeall)

function index()
    -- istoreos: always register home/network entries (avoid pgrep race → 首页跳概况、网口配置消失)
    local uci = require "luci.model.uci".cursor()
    entry({"admin", "quickstart"}, template("quickstart/home"), "首页", 1).leaf = true
    entry({"admin", "quickstart_traffic"}, call("traffic_data")).dependent = false
    entry({"admin", "quickstart_action", "health"}, post("action_health")).dependent = false
    entry({"admin", "quickstart_action", "backup"}, post("action_backup")).dependent = false
    entry({"admin", "quickstart_action", "reboot"}, post("action_reboot")).dependent = false
    entry({"admin", "network_guide"}, call("networkguide_index"), "网络向导", 2)
    entry({"admin", "network_guide", "pages"}, call("quickstart_index", {index={"admin", "network_guide", "pages"}})).leaf = true
    entry({"admin", "network", "interfaceconfig"}, call("quickstart_index", {index={"admin", "network"}}), "网口配置", 11).leaf = true
    if luci.sys.call("pgrep quickstart >/dev/null") == 0 then
        if uci:get("quickstart", "main", "wifi_menu") == "1" then
            entry({"admin", "quickwifi"}, call("quickwifi_index"), "无线", 3)
            entry({"admin", "quickwifi", "pages"}, call("quickstart_index", {index={"admin", "quickwifi", "pages"}})).leaf = true
        end
        if fs.access("/usr/lib/lua/luci/view/quickstart/main_dev.htm") then
            entry({"admin", "quickstart_dev"}, call("quickstart_dev", {index={"admin", "quickstart_dev"}})).leaf = true
        end

        entry({"admin", "nas", "quickstart"}).dependent = false
        entry({"admin", "nas", "quickstart", "auto_setup"}, post("auto_setup"))
        entry({"admin", "nas", "quickstart", "setup_result"}, call("setup_result"))
    end
    if not fs.access("/usr/share/luci/menu.d/luci-app-dockerman.json") then
        entry({"admin", "services", "dockerman"}, call("redirect_dockerman")).leaf = true
    end
end

function networkguide_index()
    http.redirect(luci.dispatcher.build_url("admin", "network_guide", "pages", "network"))
end

function quickwifi_index()
    http.redirect(luci.dispatcher.build_url("admin", "quickwifi", "pages", "quickwifi"))
end

function redirect_dockerman(path, ...)
    local newargs = {}
    if path ~= nil then
        newargs = {path == "configuration" and "config" or path, ...}
    end
    http.redirect(luci.dispatcher.build_url("admin", "docker", unpack(newargs)))
end

local function vue_lang()
    local i18n = require("luci.i18n")
    local lang = i18n.translate("quickstart_vue_lang")
    if lang == "quickstart_vue_lang" or lang == "" then
        lang = "en"
    end
    return lang
end

function quickstart_index(param)
    luci.template.render("quickstart/main", {prefix=luci.dispatcher.build_url(unpack(param.index)),lang=vue_lang()})
end

function quickstart_dev(param)
    luci.template.render("quickstart/main_dev", {prefix=luci.dispatcher.build_url(unpack(param.index)),lang=vue_lang()})
end

function auto_setup()
    local packages = http.formvalue("packages")
    local pkgs = ""
    if type(packages) == "table" then
        if #packages > 0 then
            for _, v in pairs(packages) do
                pkgs = pkgs .. " " .. luci.util.shellquote(v)
            end
        end
    elseif packages ~= nil and packages ~= "" then
        pkgs = luci.util.shellquote(packages)
    end

    local ret
    if pkgs == "" then
        ret = {
            success = 1,
            scope = "params",
            error = "Parameter 'packages' undefined!",
        }
    else
        local cmd = "/usr/libexec/quickstart/auto_setup.sh " .. pkgs
        cmd = "/etc/init.d/tasks task_add auto_setup " .. luci.util.shellquote(cmd)
        local r = os.execute(cmd .. " >/var/log/auto_setup.stdout 2>/var/log/auto_setup.stderr")
        local e = fs.readfile("/var/log/auto_setup.stderr")
        local o = fs.readfile("/var/log/auto_setup.stdout")

        fs.unlink("/var/log/auto_setup.stderr")
        fs.unlink("/var/log/auto_setup.stdout")
        e = e or ""
        if r == 256 and e == "" then
            e = "os.execute exit code 1"
        end
        ret = {
            success = nixio.bit.rshift(r, 8),
            scope = "taskd",
            error = e,
            detail = o,
        }
    end
    http.prepare_content("application/json")
    http.write_json(ret)
end

function setup_result()
    local status = require("luci.model.tasks").status("auto_setup")
    http.prepare_content("application/json")
    if not status.running and status.exit_code == 404 then
        http.write_json({success = 404, scope = "taskd", error = "task not found"})
        return
    end

    local function read_list(name)
        local text = fs.readfile("/var/log/auto_setup." .. name) or ""
        local items = {}
        for item in text:gmatch("[^\n]+") do
            items[#items + 1] = item
        end
        -- Keep absent and empty results out of the JSON response.
        return #items > 0 and items or nil
    end

    http.write_json({
        success = 0,
        result = {
            ongoing = status.running,
            packages = read_list("input"),
            success = read_list("success"),
            failed = read_list("failed"),
        },
    })
end

function action_health()
    if not luci.dispatcher.test_post_security() then return end
    local r = os.execute("/usr/sbin/istoreos-health >/dev/null 2>&1")
    local rc = r % 256 ~= 0 and 255 or nixio.bit.rshift(r, 8)
    local report = fs.readfile("/tmp/istoreos-health.report") or ""
    http.prepare_content("application/json")
    http.write_json({ code = rc, report = report })
end

function action_backup()
    if not luci.dispatcher.test_post_security() then return end
    local r = os.execute("/usr/sbin/istoreos-bak backup --reason=home-quick >/tmp/istoreos-bak-home.out 2>&1")
    local rc = r % 256 ~= 0 and 255 or nixio.bit.rshift(r, 8)
    local out = fs.readfile("/tmp/istoreos-bak-home.out") or ""
    fs.unlink("/tmp/istoreos-bak-home.out")
    http.prepare_content("application/json")
    http.write_json({ code = rc, output = out })
end

function action_reboot()
    if not luci.dispatcher.test_post_security() then return end
    os.execute("(sleep 1; [ -x /etc/init.d/pppoe-graceful-down ] && /etc/init.d/pppoe-graceful-down stop >/dev/null 2>&1 || true; exec /sbin/reboot) </dev/null >/dev/null 2>&1 &")
    http.prepare_content("application/json")
    http.write_json({ code = 0 })
end

function traffic_data()
    local body = fs.readfile("/var/run/quickstart-traffic.json")
    local updated = body and tonumber(body:match('"updated":(%d+)'))
    if not updated or math.abs(os.time() - updated) > 5 then
        http.status(503, "Service Unavailable")
        body = '{"error":"collector not running"}\n'
    end
    http.prepare_content("application/json")
    http.header("Cache-Control", "no-store")
    http.write(body)
end
