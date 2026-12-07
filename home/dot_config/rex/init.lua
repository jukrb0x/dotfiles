local terminal = "com.superlogical.terminal"
local prefix_mode = "tmux-prefix"
local repeat_seconds = 0.6
local repeat_by_client = {}

local function terminal_handles_prefix()
  local process = rex.block.call(terminal, "process")
  local foreground = process and process.foreground
  return foreground and (foreground.name == "tmux" or foreground.name == "ssh")
end

rex.mode(prefix_mode, { exclusive = true })

rex.action{
  name = "tmux_style_prefix",
  title = "tmux-style Prefix",
  run = function(ctx)
    repeat_by_client[ctx.client_id] = nil
    if terminal_handles_prefix() then
      rex.client.queue("pane.send_key", { key = "ctrl+a" })
    else
      rex.client.queue("client.mode.enter", { name = prefix_mode, once = true })
    end
  end,
}

rex.bind("ctrl+[KeyA]", "tmux_style_prefix")
rex.bind("ctrl+shift+[KeyA]", "pane.send_key", { key = "ctrl+a" })

local repeat_keys = {}
for key, direction in pairs({ h = "left", j = "down", k = "up", l = "right" }) do
  repeat_keys[key] = { "pane.focus", { direction = direction } }
  repeat_keys["shift+" .. key] = { "pane.resize", { direction = direction, amount = 2 } }
end
repeat_keys["ctrl+h"] = { "client.tab.previous" }
repeat_keys["ctrl+l"] = { "client.tab.next" }

rex.action{
  name = "tmux_style_repeat",
  title = "Repeat tmux-style Navigation",
  args = { key = "string", continuing = "boolean?" },
  repeats = true,
  run = function(ctx, args)
    local now = os.clock()
    local previous = repeat_by_client[ctx.client_id]
    if args.continuing and (
      not previous or previous.session ~= ctx.session_id or now > previous.deadline
      or terminal_handles_prefix()
    ) then
      repeat_by_client[ctx.client_id] = nil
      rex.client.queue("pane.send_key", { key = args.key })
      return
    end

    local binding = repeat_keys[args.key]
    repeat_by_client[ctx.client_id] = {
      session = ctx.session_id,
      deadline = now + repeat_seconds,
    }
    rex.client.queue(binding[1], binding[2])
  end,
}

for key in pairs(repeat_keys) do
  rex.bind(prefix_mode .. "/" .. key, "tmux_style_repeat", { key = key })
  rex.bind(key, "tmux_style_repeat", { key = key, continuing = true })
end

local bindings = {
  ["ctrl+[KeyA]"] = { "pane.send_key", { key = "ctrl+a" } },
  ["ctrl+b"] = { "pane.send_key", { key = "ctrl+b" } },
  ["ctrl+c"] = { "session.new" },
  c = { "client.tab.new" },
  e = { "client.tab.new" },
  s = { "session.switch" },
  w = { "pane.go_to" },
  r = { "client.config.reload" },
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
