"""
Daily Reflection Tree — deterministic agent.

Loads the tree from tree/reflection-tree.json and walks it. No LLM calls, no
randomness: identical answer sequences always yield identical reflections and
the same final summary. Fixed options only — no free-text input.

Usage (interactive):
    python agent/reflect.py

Usage (scripted / replay a transcript):
    python agent/reflect.py --answers 1,3,2,4,1,2,3,1,2  --transcript out.md
    python agent/reflect.py --tree ../tree/reflection-tree.json

The --answers flag takes 1-indexed option numbers for each question node, in
the order they are reached. It is used to generate the sample transcripts.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


# --- Loading & validation ---------------------------------------------------

REQUIRED_NODE_TYPES = {"start", "question", "decision", "reflection", "bridge", "summary", "end"}


@dataclass
class Tree:
    meta: dict
    start_id: str
    nodes: dict[str, dict]
    verdict_phrases: dict

    @classmethod
    def load(cls, path: Path) -> "Tree":
        with path.open("r", encoding="utf-8") as f:
            raw = json.load(f)

        nodes = {n["id"]: n for n in raw["nodes"]}

        # Basic structural validation (guardrail against hand-edit mistakes).
        for node_id, node in nodes.items():
            if node["type"] not in REQUIRED_NODE_TYPES:
                raise ValueError(f"{node_id}: unknown type '{node['type']}'")
            if node["type"] == "question":
                if not node.get("options"):
                    raise ValueError(f"{node_id}: question has no options")
                for opt in node["options"]:
                    if opt["target"] not in nodes:
                        raise ValueError(f"{node_id}: option target '{opt['target']}' missing")
            elif node["type"] == "decision":
                for route in node["routes"]:
                    if route["target"] not in nodes:
                        raise ValueError(f"{node_id}: decision target '{route['target']}' missing")
            elif node["type"] in {"start", "reflection", "bridge", "summary"}:
                if node.get("target") and node["target"] not in nodes:
                    raise ValueError(f"{node_id}: target '{node['target']}' missing")

        return cls(
            meta=raw["meta"],
            start_id=raw["start"],
            nodes=nodes,
            verdict_phrases=raw["verdict_phrases"],
        )


# --- Session state ----------------------------------------------------------

@dataclass
class Session:
    answers: dict[str, str] = field(default_factory=dict)       # store_as -> value
    answer_labels: dict[str, str] = field(default_factory=dict) # store_as -> human label
    signals: dict[str, int] = field(default_factory=dict)       # "axis1:internal" -> count
    path: list[str] = field(default_factory=list)               # node ids visited

    def tally(self, tokens: list[str]) -> None:
        for tok in tokens:
            self.signals[tok] = self.signals.get(tok, 0) + 1

    def axis_net(self, axis: str, pole_a: str, pole_b: str) -> int:
        return self.signals.get(f"{axis}:{pole_b}", 0) - self.signals.get(f"{axis}:{pole_a}", 0)


# --- Interpolation ----------------------------------------------------------

def render_text(template: str, session: Session, tree: Tree) -> str:
    """Safe-format a node's text using stored answers and axis verdicts."""
    context: dict[str, str] = {}
    context.update(session.answers)
    for store_as, label in session.answer_labels.items():
        context.setdefault(store_as, label)

    poles = tree.meta["scoring"]["poles_by_axis"]
    for axis in ("axis1", "axis2", "axis3"):
        net = session.axis_net(axis, poles[axis]["A"], poles[axis]["B"])
        if net >= 2:
            pole = poles[axis]["B"]
        elif net <= -2:
            pole = poles[axis]["A"]
        else:
            pole = "mixed"
        context[f"{axis}_verdict"] = tree.verdict_phrases[axis][pole]["verdict"]
        context[f"{axis}_phrase"] = tree.verdict_phrases[axis][pole]["phrase"]
        context[f"{axis}_net"] = str(net)

    try:
        return template.format(**context)
    except KeyError as missing:
        # Non-fatal: leave placeholder untouched rather than crashing mid-session.
        return template.replace("{" + missing.args[0] + "}", "(—)")


# --- Decision evaluation ----------------------------------------------------

def evaluate_decision(node: dict, session: Session, tree: Tree) -> str:
    poles = tree.meta["scoring"]["poles_by_axis"]
    net = {
        "axis1_net": session.axis_net("axis1", poles["axis1"]["A"], poles["axis1"]["B"]),
        "axis2_net": session.axis_net("axis2", poles["axis2"]["A"], poles["axis2"]["B"]),
        "axis3_net": session.axis_net("axis3", poles["axis3"]["A"], poles["axis3"]["B"]),
    }
    profile_parts = []
    for axis in ("axis1", "axis2", "axis3"):
        n = net[f"{axis}_net"]
        if n >= 2:
            profile_parts.append(poles[axis]["B"])
        elif n <= -2:
            profile_parts.append(poles[axis]["A"])
        else:
            profile_parts.append("mixed")
    profile = "_".join(profile_parts)

    env = {**net, "profile": profile}

    for route in node["routes"]:
        cond = route["when"]
        if cond == "default":
            return route["target"]
        if _safe_eval(cond, env):
            return route["target"]
    raise RuntimeError(f"decision {node['id']} matched no route")


def _safe_eval(expression: str, env: dict[str, Any]) -> bool:
    """Tiny whitelisted evaluator for simple comparisons like 'axis1_net >= 2'."""
    allowed = {"__builtins__": {}}
    allowed.update(env)
    try:
        return bool(eval(expression, allowed, {}))  # noqa: S307 — whitelisted env
    except Exception:
        return False


# --- Walk -------------------------------------------------------------------

@dataclass
class IOController:
    """Abstracts input/output so the walker can run interactively OR scripted."""
    scripted_answers: list[int] | None = None
    transcript: list[str] = field(default_factory=list)
    answer_cursor: int = 0

    def say(self, text: str) -> None:
        self.transcript.append(text)
        print(text)
        print()

    def ask(self, prompt: str, options: list[dict]) -> int:
        """Return 0-indexed option choice."""
        self.transcript.append(prompt)
        print(prompt)
        for i, opt in enumerate(options, start=1):
            line = f"  {i}. {opt['label']}"
            self.transcript.append(line)
            print(line)

        if self.scripted_answers is not None:
            if self.answer_cursor >= len(self.scripted_answers):
                raise RuntimeError("scripted answers exhausted before tree ended")
            choice = self.scripted_answers[self.answer_cursor]
            self.answer_cursor += 1
            self.transcript.append(f"> {choice}")
            print(f"> {choice}  (scripted)")
            print()
            return choice - 1

        while True:
            raw = input("> ").strip()
            if not raw.isdigit():
                print(f"Enter a number 1-{len(options)}.")
                continue
            choice = int(raw)
            if 1 <= choice <= len(options):
                self.transcript.append(f"> {choice}")
                print()
                return choice - 1
            print(f"Enter a number 1-{len(options)}.")


def walk(tree: Tree, io: IOController) -> Session:
    session = Session()
    node_id = tree.start_id

    while True:
        node = tree.nodes[node_id]
        session.path.append(node_id)

        if node["type"] == "start":
            io.say(render_text(node["text"], session, tree))
            node_id = node["target"]

        elif node["type"] == "bridge":
            io.say(render_text(node["text"], session, tree))
            node_id = node["target"]

        elif node["type"] == "reflection":
            io.say(render_text(node["text"], session, tree))
            node_id = node["target"]

        elif node["type"] == "question":
            prompt = render_text(node["text"], session, tree)
            idx = io.ask(prompt, node["options"])
            chosen = node["options"][idx]
            store_key = chosen.get("store_as")
            if store_key:
                session.answers[store_key] = chosen.get("value", "")
                session.answer_labels[store_key] = chosen["label"]
            session.tally(chosen.get("signals", []))
            node_id = chosen["target"]

        elif node["type"] == "decision":
            node_id = evaluate_decision(node, session, tree)

        elif node["type"] == "summary":
            io.say(render_text(node["text"], session, tree))
            node_id = node["target"]

        elif node["type"] == "end":
            io.say(render_text(node["text"], session, tree))
            return session

        else:
            raise RuntimeError(f"unknown node type {node['type']}")


# --- CLI --------------------------------------------------------------------

def main() -> int:
    parser = argparse.ArgumentParser(description="Walk the Daily Reflection Tree.")
    default_tree = Path(__file__).resolve().parent.parent / "tree" / "reflection-tree.json"
    parser.add_argument("--tree", type=Path, default=default_tree)
    parser.add_argument(
        "--answers",
        type=str,
        default=None,
        help="Comma-separated 1-indexed option numbers for scripted playback.",
    )
    parser.add_argument(
        "--transcript",
        type=Path,
        default=None,
        help="Write the transcript to this path (Markdown).",
    )
    args = parser.parse_args()

    tree = Tree.load(args.tree)

    scripted = None
    if args.answers:
        scripted = [int(x) for x in args.answers.split(",") if x.strip()]

    io = IOController(scripted_answers=scripted)
    session = walk(tree, io)

    if args.transcript:
        header = [
            "# Transcript",
            "",
            f"Path: {' -> '.join(session.path)}",
            "",
            f"Final signals: {session.signals}",
            "",
            "---",
            "",
        ]
        args.transcript.write_text("\n".join(header + io.transcript), encoding="utf-8")
        print(f"[transcript written to {args.transcript}]")

    return 0


if __name__ == "__main__":
    sys.exit(main())
