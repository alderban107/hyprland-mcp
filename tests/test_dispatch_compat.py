"""Tests for the Hyprland dispatch compatibility layer.

Run with: python -m pytest tests/ -q
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hyprland_mcp.dispatch_compat import legacy_to_lua  # noqa: E402


class TestLegacyToLua:
    def test_workspace(self):
        assert legacy_to_lua("workspace", "3") == 'hl.dsp.focus({ workspace = "3" })'

    def test_focuswindow(self):
        assert (
            legacy_to_lua("focuswindow", "class:firefox")
            == 'hl.dsp.focus({ window = "class:firefox" })'
        )

    def test_closewindow_without_selector(self):
        assert legacy_to_lua("closewindow", "") == "hl.dsp.window.close({})"

    def test_closewindow_with_selector(self):
        assert (
            legacy_to_lua("closewindow", "class:firefox")
            == 'hl.dsp.window.close({window = "class:firefox", })'
        )

    def test_movecursor(self):
        assert (
            legacy_to_lua("movecursor", "100 200")
            == "hl.dsp.cursor.move({ x = 100, y = 200 })"
        )

    def test_togglefloating(self):
        assert (
            legacy_to_lua("togglefloating", "")
            == 'hl.dsp.window.float({action = "toggle"})'
        )

    def test_togglefloating_with_selector(self):
        assert (
            legacy_to_lua("togglefloating", "class:firefox")
            == 'hl.dsp.window.float({window = "class:firefox", action = "toggle"})'
        )

    def test_fullscreen_toggle(self):
        assert (
            legacy_to_lua("fullscreen", "1")
            == 'hl.dsp.window.fullscreen({action = "toggle"})'
        )

    def test_fullscreen_disable(self):
        assert (
            legacy_to_lua("fullscreen", "0")
            == 'hl.dsp.window.fullscreen({action = "unset"})'
        )

    def test_movewindowpixel_comma_format(self):
        assert (
            legacy_to_lua("movewindowpixel", "exact 100,200,class:firefox")
            == 'hl.dsp.window.move({window = "class:firefox", x = 100, y = 200, relative = false})'
        )

    def test_movewindowpixel_space_format(self):
        # The server emits "exact {x} {y},{addr}" — space between coords.
        assert (
            legacy_to_lua("movewindowpixel", "exact 100 200,class:firefox")
            == 'hl.dsp.window.move({window = "class:firefox", x = 100, y = 200, relative = false})'
        )

    def test_resizewindowpixel(self):
        assert (
            legacy_to_lua("resizewindowpixel", "exact 800x600,")
            == "hl.dsp.window.resize({x = 800, y = 600, relative = false})"
        )

    def test_resizewindowpixel_space_format(self):
        # Tolerate the space-separated form too, in case a caller uses it.
        assert (
            legacy_to_lua("resizewindowpixel", "exact 800 600,")
            == "hl.dsp.window.resize({x = 800, y = 600, relative = false})"
        )

    def test_movetoworkspace(self):
        assert (
            legacy_to_lua("movetoworkspace", "3,class:firefox")
            == 'hl.dsp.window.move({window = "class:firefox", workspace = "3"})'
        )

    def test_movetoworkspace_without_selector(self):
        assert (
            legacy_to_lua("movetoworkspace", "3")
            == 'hl.dsp.window.move({workspace = "3"})'
        )

    def test_sendshortcut_with_mods(self):
        assert (
            legacy_to_lua("sendshortcut", "CTRL SHIFT, c, class:firefox")
            == 'hl.dsp.send_shortcut({window = "class:firefox", mods = "CTRL SHIFT", key = "c"})'
        )

    def test_sendshortcut_without_mods(self):
        # The server emits ", Return, " for a bare key. `mods` is still
        # required by the Lua dispatcher, so it must be present but empty.
        assert (
            legacy_to_lua("sendshortcut", ", Return, ")
            == 'hl.dsp.send_shortcut({mods = "", key = "Return"})'
        )

    def test_exec(self):
        assert (
            legacy_to_lua("exec", "firefox")
            == 'hl.dsp.exec_cmd("firefox")'
        )

    def test_unknown_command_returns_none(self):
        assert legacy_to_lua("some_new_dispatcher", "x") is None

    def test_quotes_are_escaped(self):
        result = legacy_to_lua("exec", 'say "hi"')
        assert result == 'hl.dsp.exec_cmd("say \\"hi\\"")'
