"""Clipboard access via wl-copy and wl-paste."""

import asyncio

from .errors import ClipboardError, require_tool


async def read() -> str:
    """Read clipboard contents as text.

    Returns an empty string when the clipboard holds nothing, rather than
    raising: `wl-paste` exits non-zero with "Nothing is copied" in that case,
    which is a normal state rather than a failure.
    """
    require_tool("wl-paste")
    proc = await asyncio.create_subprocess_exec(
        "wl-paste", "-n",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await proc.communicate()
    if proc.returncode != 0:
        message = stderr.decode().strip()
        if "nothing is copied" in message.lower():
            return ""
        raise ClipboardError(f"wl-paste failed: {message}")
    return stdout.decode()


async def write(text: str) -> None:
    """Write text to clipboard.

    `wl-copy` forks into the background to serve the clipboard, but it keeps
    the inherited stdout/stderr pipes open. Piping those and waiting for
    EOF therefore hangs forever. Detach them instead and read only the exit
    status.
    """
    require_tool("wl-copy")
    proc = await asyncio.create_subprocess_exec(
        "wl-copy",
        stdin=asyncio.subprocess.PIPE,
        stdout=asyncio.subprocess.DEVNULL,
        stderr=asyncio.subprocess.DEVNULL,
    )
    try:
        await proc.communicate(input=text.encode())
    except BrokenPipeError:
        # wl-copy exited before consuming all of stdin; the text is short
        # enough that this should not happen, but do not fail the copy.
        pass
    if proc.returncode not in (0, None):
        raise ClipboardError(f"wl-copy failed with exit code {proc.returncode}")
