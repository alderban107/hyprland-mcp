"""Compatibility helpers for Hyprland's dispatch syntax.

Hyprland 0.55+ moved its configuration to Lua and `hyprctl dispatch` now
evaluates its argument as Lua code. The legacy dispatcher syntax that older
Hyprland accepted — `hyprctl dispatch movecursor 100 100` — is rejected:

    error: [string "return hl.dispatch(movecursor 100 100)"]:1: ')' expected near '100'
     → Note: dispatch in lua is a shorthand for hl.dispatch(...), your syntax
       might need to be updated.

This module translates the legacy dispatcher calls this server uses into the
Lua dispatcher equivalents, and detects at runtime which syntax the running
Hyprland understands so the same server works on both.

Legacy → Lua mapping used here:

| Legacy call                       | Lua equivalent                                |
| --------------------------------- | --------------------------------------------- |
| `workspace <name>`                | `hl.dsp.focus({ workspace = "<name>" })`       |
| `focuswindow <selector>`          | `hl.dsp.focus({ window = "<selector>" })`      |
| `closewindow <selector>`          | `hl.dsp.window.close({ window = "<selector>" })` |
| `movecursor <x> <y>`              | `hl.dsp.cursor.move({ x = <x>, y = <y> })`    |
| `togglefloating <selector>`       | `hl.dsp.window.float({ window = ..., action = "toggle" })` |
| `fullscreen <0\\|1> <selector>`   | `hl.dsp.window.fullscreen({ window = ..., action = "toggle"\\|"set"\\|"unset" })` |
| `movewindowpixel exact <x>,<y>,<sel>` | `hl.dsp.window.move({ window = ..., x = <x>, y = <y>, relative = false })` |
| `resizewindowpixel exact <w>x<h>,<sel>` | `hl.dsp.window.resize({ window = ..., x = <w>, y = <h>, relative = false })` |
| `sendshortcut <mods>, <key>, <sel>` | `hl.dsp.send_shortcut({ window = ..., mods = "<mods>", key = "<key>" })` |
| `exec <cmd>`                      | `hl.dsp.exec_cmd("<cmd>")`                    |
| `movetoworkspace <ws>,<sel>`      | `hl.dsp.window.move({ window = ..., workspace = "<ws>" })` |
"""

from __future__ import annotations

import asyncio
import re

# The legacy `sendshortcut` argument format is "MODS, KEY, WINDOW", where
# MODS is a space-separated list like "CTRL SHIFT" and WINDOW may be empty.
_SHORTCUT_RE = re.compile(
    r"^\s*(?P<mods>[^,]*),\s*(?P<key>[^,]*),\s*(?P<window>.*?)\s*$"
)

# `movewindowpixel` takes "exact <x>,<y>,<selector>" and `resizewindowpixel`
# takes "exact <w>x<h>,<selector>". The legacy dispatcher is picky about the
# separator, so accept a comma or a space between the two numbers.
_PIXEL_RE = re.compile(
    r"^\s*exact\s+(?P<x>-?\d+)\s*[, ]\s*(?P<y>-?\d+),?(?P<window>.*?)\s*$"
)
_RESIZE_RE = re.compile(
    r"^\s*exact\s+(?P<x>\d+)\s*[xX ]\s*(?P<y>\d+),?(?P<window>.*?)\s*$"
)
_WORKSPACE_MOVE_RE = re.compile(
    r"^\s*(?P<workspace>[^,]+),?(?P<window>.*?)\s*$"
)


def _lua_str(value: str) -> str:
    """Quote a value as a Lua string literal."""
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _window_param(window: str | None) -> str:
    """Render the optional `window` parameter of a Lua dispatcher table.

    Returns an empty string when there is no selector, so that callers can
    place it directly after the opening brace without producing a stray comma.
    """
    if not window:
        return ""
    return f'window = {_lua_str(window)}, '


def legacy_to_lua(command: str, args: str = "") -> str | None:
    """Translate a legacy dispatch call into Lua dispatcher syntax.

    Returns None when the call has no known Lua equivalent, in which case the
    caller should try the legacy syntax directly.
    """
    args = (args or "").strip()

    if command == "workspace" and args:
        return f"hl.dsp.focus({{ workspace = {_lua_str(args)} }})"

    if command == "focuswindow" and args:
        return f"hl.dsp.focus({{ window = {_lua_str(args)} }})"

    if command == "closewindow":
        return f"hl.dsp.window.close({{{_window_param(args)}}})"

    if command == "movecursor":
        parts = args.split()
        if len(parts) >= 2:
            x, y = parts[0], parts[1]
            return f"hl.dsp.cursor.move({{ x = {x}, y = {y} }})"
        return None

    if command == "togglefloating":
        return (
            "hl.dsp.window.float({"
            f"{_window_param(args)}action = \"toggle\""
            "})"
        )

    if command == "fullscreen":
        # Legacy form: `fullscreen <0|1> [window]`, where 0 = leave
        # fullscreen and 1 = toggle fullscreen.
        parts = args.split(None, 1)
        state = parts[0] if parts else "1"
        window = parts[1].strip() if len(parts) > 1 else ""
        action = "unset" if state == "0" else "toggle"
        return (
            "hl.dsp.window.fullscreen({"
            f"{_window_param(window)}action = \"{action}\""
            "})"
        )

    if command == "movewindowpixel":
        match = _PIXEL_RE.match(args)
        if match:
            return (
                "hl.dsp.window.move({"
                f"{_window_param(match.group('window'))}"
                f"x = {match.group('x')}, y = {match.group('y')}, relative = false"
                "})"
            )
        return None

    if command == "resizewindowpixel":
        match = _RESIZE_RE.match(args)
        if match:
            return (
                "hl.dsp.window.resize({"
                f"{_window_param(match.group('window'))}"
                f"x = {match.group('x')}, y = {match.group('y')}, relative = false"
                "})"
            )
        return None

    if command == "movetoworkspace":
        match = _WORKSPACE_MOVE_RE.match(args)
        if match:
            return (
                "hl.dsp.window.move({"
                f"{_window_param(match.group('window'))}"
                f"workspace = {_lua_str(match.group('workspace'))}"
                "})"
            )
        return None

    if command == "sendshortcut":
        match = _SHORTCUT_RE.match(args)
        if match:
            mods = match.group("mods").strip()
            key = match.group("key").strip()
            window = match.group("window").strip()
            # `mods` is required by hl.dsp.send_shortcut even when empty —
            # omitting it fails with "'mods' is required".
            return (
                "hl.dsp.send_shortcut({"
                f"{_window_param(window)}mods = {_lua_str(mods)}, "
                f"key = {_lua_str(key)}"
                "})"
            )
        return None

    if command == "exec" and args:
        return f"hl.dsp.exec_cmd({_lua_str(args)})"

    return None


async def _run_dispatch(payload: list[str]) -> tuple[int, str, str]:
    """Run hyprctl dispatch with the given argv tail, returning (code, out, err)."""
    proc = await asyncio.create_subprocess_exec(
        "hyprctl", "dispatch", *payload,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    return proc.returncode, stdout.decode(), stderr.decode()


def _is_lua_syntax_error(message: str) -> bool:
    """Whether an error message indicates the Lua dispatcher syntax was rejected."""
    lowered = message.lower()
    return (
        "hl.dispatch" in message
        or "expected a dispatcher" in lowered
        or "')' expected" in message
        or "dispatcher function" in lowered
    )


async def dispatch_compat(command: str, args: str = "") -> str:
    """Run a dispatch, using Lua dispatcher syntax when the system requires it.

    Falls back to the legacy syntax when no Lua equivalent is known.
    """
    lua = legacy_to_lua(command, args)
    if lua is None:
        code, out, err = await _run_dispatch([command, args] if args else [command])
        if code != 0:
            raise RuntimeError(f"hyprctl dispatch {command} {args} failed: {err.strip()}")
        return out.strip()

    code, out, err = await _run_dispatch([lua])
    if code == 0:
        return out.strip()

    # The Lua form was rejected — most likely this Hyprland only understands
    # the legacy syntax. Retry with it before giving up.
    if _is_lua_syntax_error(err) or _is_lua_syntax_error(out):
        code, out, err = await _run_dispatch([command, args] if args else [command])
        if code == 0:
            return out.strip()
        raise RuntimeError(f"hyprctl dispatch {command} {args} failed: {err.strip()}")

    raise RuntimeError(f"hyprctl dispatch {command} {args} failed: {err.strip()}")
