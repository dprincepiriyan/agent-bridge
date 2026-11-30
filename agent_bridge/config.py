"""User defaults (~/.config/agent-bridge/config.toml) and standard paths."""
from __future__ import annotations

import json
import os
import tomllib
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from .presets import AGENTS, EFFORTS, MODES, PERMS, STOP_DEFAULT
from .roles import CUSTOM, ROLES


def _xdg(var: str, default: str) -> Path:
    return Path(os.environ.get(var) or Path.home() / default)


def config_dir() -> Path:
    return _xdg("XDG_CONFIG_HOME", ".config") / "agent-bridge"


def data_dir() -> Path:
    return _xdg("XDG_DATA_HOME", ".local/share") / "agent-bridge"


def state_dir() -> Path:
    return _xdg("XDG_STATE_HOME", ".local/state") / "agent-bridge"


def cache_dir() -> Path:
    return _xdg("XDG_CACHE_HOME", ".cache") / "agent-bridge"


def config_file() -> Path:
    return config_dir() / "config.toml"


@dataclass
class Settings:
    preset: str = "build-review"
    claude_role: str = ""     # role key from the library, "custom", or "" = follow the mode
    claude_role_text: str = ""  # text for claude_role = "custom"
    agy_role: str = ""
    agy_role_text: str = ""
    first: str = "claude"
    turns: int = 8
    perms: str = "none"
    workdir: str = ""         # "" = isolated per-run workspace
    timeout: int = 3600       # hard cap per agent call
    idle_timeout: int = 600   # stop an agent that produces no output for this long
    retries: int = 2
    max_words: int = 350
    stop_token: str = STOP_DEFAULT
    claude_model: str = ""    # "" = CLI default
    claude_effort: str = ""
    agy_model: str = ""
    agy_effort: str = ""
    verify: str = ""          # shell command that must pass before a run counts as done
    verify_timeout: int = 900
    checkpoints: bool = True  # git-commit the workdir after every turn
    judge: str = "claude"     # who writes /summary verdicts
    auto_verdict: bool = True  # write a verdict automatically when a debate ends
    notify: bool = True       # desktop notification when a run ends on its own
    notify_after: int = 30    # ...but only if it ran at least this many seconds
    progress: bool = True     # shared PROGRESS.md memory (needs file permissions: edits/auto)
    progress_every: int = 4   # show it to the speaking agent every N turns
    progress_keeper: str = "auto"  # who maintains it: auto (lead role / first speaker), claude, agy
    budget_minutes: int = 0   # pause once agents have worked this long in a conversation (0 = no limit)
    budget_turns: int = 0     # hard cap on total turns, even when you keep continuing
    budget_usage: int = 0     # pause when Claude's 5-hour usage window reaches this percent
    budget_cost: float = 0.0  # pause at this API-equivalent cost in dollars

    def validate(self) -> list[str]:
        """Fix invalid values in place; return warnings."""
        warn = []
        defaults = Settings()

        def reset(name: str, why: str):
            warn.append(f"config: {name}={getattr(self, name)!r} {why}; using {getattr(defaults, name)!r}")
            setattr(self, name, getattr(defaults, name))

        if self.preset not in MODES:
            reset("preset", "is not a known mode")
        if self.first not in AGENTS:
            reset("first", "must be claude or agy")
        if self.judge not in AGENTS:
            reset("judge", "must be claude or agy")
        if self.progress_keeper not in ("auto", *AGENTS):
            reset("progress_keeper", "must be auto, claude or agy")
        if self.perms not in PERMS:
            reset("perms", "is not a permission level")
        for a in AGENTS:
            if getattr(self, f"{a}_role") not in ("", CUSTOM, *ROLES):
                reset(f"{a}_role", "is not a known role")
            if getattr(self, f"{a}_effort") not in ("",) + EFFORTS:
                reset(f"{a}_effort", "is not an effort level")
        for name in ("turns", "timeout", "idle_timeout", "max_words", "verify_timeout", "notify_after",
                     "progress_every"):
            if not isinstance(getattr(self, name), int) or getattr(self, name) < 1:
                reset(name, "must be a positive integer")
        if not isinstance(self.retries, int) or self.retries < 0:
            reset("retries", "must be >= 0")
        for name in ("budget_minutes", "budget_turns"):
            if not isinstance(getattr(self, name), int) or getattr(self, name) < 0:
                reset(name, "must be 0 (off) or a positive integer")
        if not isinstance(self.budget_usage, int) or not 0 <= self.budget_usage <= 100:
            reset("budget_usage", "must be a percent from 0 (off) to 100")
        if not isinstance(self.budget_cost, (int, float)) or self.budget_cost < 0:
            reset("budget_cost", "must be 0 (off) or a positive number")
        if not self.stop_token.strip():
            reset("stop_token", "must not be empty")
        return warn


def convert_legacy_roles(data: dict) -> dict:
    """role_a/role_b (role text for the first/second speaker, before v0.6) → per-agent custom roles."""
    first = data.get("first") if data.get("first") in AGENTS else "claude"
    second = "agy" if first == "claude" else "claude"
    for key, agent in (("role_a", first), ("role_b", second)):
        text = data.pop(key, "")
        if isinstance(text, str) and text.strip() and not data.get(f"{agent}_role"):
            data[f"{agent}_role"], data[f"{agent}_role_text"] = CUSTOM, text.strip()
    return data


def load() -> tuple[Settings, list[str]]:
    from .roles import load_user_roles
    role_warn = load_user_roles()  # before validation, so saved settings may name your own roles
    s = Settings()
    path = config_file()
    if not path.exists():
        return s, role_warn
    try:
        data = convert_legacy_roles(tomllib.loads(path.read_text()))
    except (tomllib.TOMLDecodeError, OSError) as e:
        return s, role_warn + [f"config: could not read {path}: {e}; using defaults"]
    warn = list(role_warn)
    types = {f.name: f.type for f in fields(Settings)}
    for k, v in data.items():
        if k not in types:
            warn.append(f"config: unknown key {k!r} ignored")
            continue
        expected = {"int": int, "bool": bool, "float": (int, float)}.get(str(types[k]), str)
        if not isinstance(v, expected) or (expected is not bool and isinstance(v, bool)):
            warn.append(f"config: {k} should be {getattr(expected, '__name__', 'a number')}; ignored")
            continue
        setattr(s, k, v)
    warn += s.validate()
    return s, warn


def dumps(s: Settings) -> str:
    lines = ["# agent-bridge defaults. Edit freely or use /config save.", ""]
    for k, v in asdict(s).items():
        if isinstance(v, bool):
            val = "true" if v else "false"
        elif isinstance(v, (int, float)):
            val = repr(float(v)) if isinstance(v, float) else str(v)
        else:
            val = json.dumps(v, ensure_ascii=False)
        lines.append(f"{k} = {val}")
    return "\n".join(lines) + "\n"


def save(s: Settings) -> Path:
    path = config_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(dumps(s))
    tmp.replace(path)
    return path
