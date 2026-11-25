local plugin_root = vim.fs.normalize(vim.fn.fnamemodify(debug.getinfo(1, "S").source:sub(2), ":h:h:h"))
local anya_python = plugin_root .. "/.venv/bin/python3"
if vim.fn.executable(anya_python) == 1 then
  vim.g.python3_host_prog = anya_python
end

local config = {
  start_in_insert = false,
  image_clip = {},
}

local M = {
  config = config,
}

-- Lazy-load submodules on first access
setmetatable(M, {
  __index = function(t, key)
    local ok, mod = pcall(require, "anya." .. key)
    if ok then
      rawset(t, key, mod)
      return mod
    end
    return nil
  end,
})

function M.setup(opts)
  opts = opts or {}
  for k, v in pairs(opts) do
    config[k] = v
  end
end

return M
