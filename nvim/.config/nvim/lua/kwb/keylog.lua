-- ============================================================================
-- Key-frequency counter (temporary, for docs/keyboard-analysis.md)
-- ============================================================================
-- Counts typed keys per mode and merges the totals into
-- stdpath("state")/keylog.json when nvim exits. In modes where keys are text
-- (insert, replace, command-line, terminal) only special and modifier keys are
-- counted, never letters, so no text can be rebuilt from the file. "minutes"
-- counts distinct clock minutes with at least one key, a rough active-time
-- denominator. Remove this module (and its require in init.lua) once the
-- measurement window in TODO.md closes.
-- ============================================================================

local M = {}

local path = vim.fs.joinpath(vim.fn.stdpath("state"), "keylog.json")
local counts = {}
local minutes = {}
local text_modes = { i = true, c = true, t = true }

local function mode_class()
    local m = vim.api.nvim_get_mode().mode
    if m:sub(1, 2) == "no" then
        return "o"
    end
    local c = m:sub(1, 1)
    if c == "R" then
        return "i"
    elseif c == "V" or c == "\22" then
        return "v"
    end
    return c
end

local function record(_, typed)
    if typed == nil or typed == "" then
        return
    end
    local key = vim.fn.keytrans(typed)
    local mode = mode_class()
    if text_modes[mode] and (key:sub(1, 1) ~= "<" or key == "<Space>" or key == "<lt>") then
        return
    end
    local bucket = counts[mode]
    if not bucket then
        bucket = {}
        counts[mode] = bucket
    end
    bucket[key] = (bucket[key] or 0) + 1
    minutes[math.floor(os.time() / 60)] = true
end

local function save()
    local data = { minutes = 0, modes = {} }
    local fd = io.open(path, "r")
    if fd then
        local ok, old = pcall(vim.json.decode, fd:read("*a"))
        fd:close()
        if ok and type(old) == "table" then
            data = old
            data.modes = data.modes or {}
        end
    end
    for mode, bucket in pairs(counts) do
        local dst = data.modes[mode] or {}
        for key, n in pairs(bucket) do
            dst[key] = (dst[key] or 0) + n
        end
        data.modes[mode] = dst
    end
    data.minutes = (data.minutes or 0) + vim.tbl_count(minutes)
    fd = io.open(path, "w")
    if fd then
        fd:write(vim.json.encode(data))
        fd:close()
    end
end

function M.setup()
    vim.on_key(record, vim.api.nvim_create_namespace("kwb-keylog"))
    vim.api.nvim_create_autocmd("VimLeavePre", {
        group = vim.api.nvim_create_augroup("kwb-keylog", { clear = true }),
        callback = save,
    })
end

return M
