"""Project settings from an optional .humantouch.json file.

Looked up in the document's folder and its parents, then the current folder. Example:

    {
      "field": "medicine",            // general | academic | medicine | science | engineering | cs | social | humanities
      "genre": "academic",            // academic | general | fiction
      "citation_style": "apa",        // apa | ieee | vancouver | harvard | chicago (informational)
      "allow": ["landscape", "furthermore"],   // words never reported
      "disable": ["em-dash"]          // pattern categories never reported
    }

(Comments are not allowed in real JSON; they are shown here for explanation only.)
"""
from __future__ import annotations

import json
from pathlib import Path

DEFAULTS = {"field": "academic", "genre": "academic", "citation_style": None, "allow": [], "disable": []}
FIELDS = ("general", "academic", "medicine", "science", "engineering", "cs", "social", "humanities")


def find(start: str | None = None) -> Path | None:
    dirs = []
    if start and start != "-":
        p = Path(start).resolve()
        dirs += [p.parent, *p.parent.parents]
    dirs.append(Path.cwd())
    for d in dirs:
        f = d / ".humantouch.json"
        if f.is_file():
            return f
    return None


def load(start: str | None = None, overrides: dict | None = None) -> dict:
    cfg = dict(DEFAULTS)
    path = find(start)
    if path:
        try:
            data = json.loads(path.read_text(encoding="utf8"))
            cfg.update({k: v for k, v in data.items() if k in DEFAULTS})
            cfg["_path"] = str(path)
        except (OSError, ValueError) as e:
            cfg["_error"] = f"{path}: {e}"
    for k, v in (overrides or {}).items():
        if v is not None:
            cfg[k] = v
    if cfg["field"] not in FIELDS:
        cfg["field"] = "academic"
    cfg["allow"] = [str(w).lower() for w in cfg.get("allow") or []]
    cfg["disable"] = list(cfg.get("disable") or [])
    return cfg
