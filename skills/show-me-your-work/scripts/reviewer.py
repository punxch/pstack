"""Resolve Codex trail review arguments from the role settings and available IDs."""

import json
from pathlib import Path
import sys


def resolve(settings, available):
    lines = [line.partition(":") for line in settings.splitlines()]

    def setting(key, default=None):
        values = [value.strip() for name, sep, value in lines if sep and name.strip() == key]
        if len(values) > 1:
            raise ValueError(f"Duplicate {key} setting")
        return values[0] if values else default

    role = "trail reviewer"
    model = setting(role)
    if model is None:
        role = "swarm workers"
        model = setting(role, "claude-opus-5-5-high-fast")
    if model in ("inherit-parent", "auto"):
        return {"fork_turns": "none"}
    if not model or "," in model or len(model.split()) != 1:
        raise ValueError(f"Expected one model for {role}")
    if model not in available:
        raise ValueError(f"{role} model {model} is unavailable")

    effort = setting("# " + role)
    if effort is None:
        budget = setting("# budget", "large").partition(" ")[0]
        effort = {"large": "high", "medium": "medium", "small": "low"}.get(budget)
    if effort not in ("low", "medium", "high", "xhigh"):
        raise ValueError(f"Invalid effort or budget for {role}")
    return {"fork_turns": "none", "model": model, "reasoning_effort": effort}


def read_settings():
    path = Path.home() / ".agents" / "pstack-models.md"
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


if __name__ == "__main__":
    try:
        print(json.dumps(resolve(read_settings(), sys.argv[1:])))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
