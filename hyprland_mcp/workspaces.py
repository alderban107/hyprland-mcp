"""Helpers for Hyprland's workspace identity.

Hyprland reports two kinds of workspace in `hyprctl -j workspaces`:

- **numeric** workspaces ("1", "50", "150") carry an integer `id` field.
- **named** workspaces ("game", "discord", "osu") have no `id` at all — only
  `address` and `name`, both holding the workspace's name.

Code that assumes `id` is always present raises `KeyError: 'id'` on any
machine that uses named workspaces. These helpers keep the numeric id when it
exists and fall back to the name otherwise.
"""


def workspace_id(workspace: dict) -> str:
    """Return a stable identifier for a workspace.

    Numeric workspaces yield their integer id as a string; named workspaces
    yield their name.
    """
    if "id" in workspace:
        return str(workspace["id"])
    return str(workspace.get("name", workspace.get("address", "")))


def workspace_id_suffix(workspace: dict) -> str:
    """Return the ``" (id: N)"`` annotation for a workspace, if it has a numeric id.

    Named workspaces get an empty suffix, since they have no id to show.
    """
    if "id" in workspace:
        return f" (id: {workspace['id']})"
    return ""


def workspace_sort_key(workspace: dict) -> tuple:
    """Sort key ordering numeric workspaces first (by id), then named ones.

    The numeric component is ``-1`` for named workspaces so they sort after
    every numbered workspace.
    """
    if "id" in workspace:
        return (0, workspace["id"], "")
    return (1, 0, str(workspace.get("name", "")))


def workspace_matches(workspace: dict, wanted: int | str) -> bool:
    """Whether a workspace matches a filter given as a number or a name.

    Accepts either the numeric id or the workspace name, so callers can filter
    by "50" or by "game" regardless of how Hyprland represents that workspace.
    """
    if isinstance(wanted, int) or (isinstance(wanted, str) and wanted.isdigit()):
        return str(wanted) == workspace_id(workspace)
    return str(wanted) == str(workspace.get("name", ""))
