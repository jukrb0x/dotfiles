local terminal = "com.superlogical.terminal"
local prefix_mode = "tmux-prefix"
local resize_mode = "tmux-resize"

local function terminal_handles_prefix()
  local process = rex.block.call(terminal, "process")
  local foreground = process and process.foreground
  return foreground and (foreground.name == "tmux" or foreground.name == "ssh")
end

rex.mode(prefix_mode, { exclusive = true })
rex.mode(resize_mode, { exclusive = true })

rex.action{
  name = "tmux_style_prefix",
  title = "tmux-style Prefix",
  run = function()
    if terminal_handles_prefix() then
      rex.block.call(terminal, "write", { data = "\1" })
    else
      rex.client.queue("client.mode.enter", { name = prefix_mode, once = true })
    end
  end,
}

rex.bind("ctrl+[KeyA]", "tmux_style_prefix")
rex.bind("ctrl+shift+[KeyA]", "pane.send_key", { key = "ctrl+a" })

for key, direction in pairs({ h = "left", j = "down", k = "up", l = "right" }) do
  rex.bind(prefix_mode .. "/" .. key, "pane.focus", { direction = direction })
  local resize_key = "/shift+" .. key
  local resize_args = { direction = direction, amount = 2 }
  rex.bind(prefix_mode .. resize_key, "pane.resize", resize_args)
  rex.bind(resize_mode .. resize_key, "pane.resize", resize_args)
end

rex.bind(resize_mode .. "/escape", "client.mode.exit")

local bindings = {
  ["ctrl+[KeyA]"] = { "pane.send_key", { key = "ctrl+a" } },
  ["ctrl+b"] = { "pane.send_key", { key = "ctrl+b" } },
  ["ctrl+c"] = { "session.new" },
  ["ctrl+h"] = { "client.tab.previous" },
  ["ctrl+l"] = { "client.tab.next" },
  c = { "client.tab.new" },
  e = { "client.tab.new" },
  s = { "session.switch" },
  w = { "pane.go_to" },
  r = { "client.config.reload" },
  ["shift+r"] = { "client.mode.enter", { name = resize_mode } },
  z = { "pane.zoom" },
  [","] = { "client.tab.rename" },
  ["shift+4"] = { "session.rename" },
  ["["] = { "pane.copy_mode.enter" },
  enter = { "pane.copy_mode.enter" },
  ["-"] = { "pane.split", { direction = "down" } },
  ["shift+'"] = { "pane.split", { direction = "down" } },
  ["shift+-"] = { "pane.split", { direction = "right" } },
  ["shift+5"] = { "pane.split", { direction = "right" } },
  ["shift+."] = { "pane.move", { direction = "down" } },
  ["shift+,"] = { "pane.move", { direction = "up" } },
  o = { "pane.focus_next" },
  [";"] = { "pane.focus_previous" },
  ["shift+1"] = { "pane.move_to_new_tab" },
}

for index = 0, 9 do
  bindings[tostring(index)] = { "client.tab.goto", { index = index == 0 and 10 or index } }
end

for key, binding in pairs(bindings) do
  rex.bind(prefix_mode .. "/" .. key, binding[1], binding[2])
end
