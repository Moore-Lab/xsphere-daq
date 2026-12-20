"""Read a P&ID netlist: the flow-suite ``.psch`` text format, or its JSON export.

A ``.psch`` file has sections:

    [components]   TAG  type  key=value ...        label="Xe supply 2", sim.volume=1.5
    [pipes]        TAG.port -> TAG.port  key=value  fluid connections (the arrow is NOT a direction)
    [signals]      TAG.port -> TAG.port             instrument leads
    [thermal]      TAG.port -> TAG.port             heat only, no fluid
    [placement], [routes]                           drawing only: ignored here

Any entry may carry dotted keys such as ``sim.volume=1.50``; the simulator reads the ``sim.*``
ones (see docs/gasnet.md for the list). Values that parse as numbers become floats.
"""

from __future__ import annotations

import json
import os
import shlex
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

PortRef = Tuple[str, str]


@dataclass
class Component:
    ref: str
    type: str
    props: Dict[str, object] = field(default_factory=dict)

    @property
    def label(self) -> str:
        return str(self.props.get("label", ""))


@dataclass
class Link:
    a: PortRef
    b: PortRef
    kind: str                       # "pipe", "signal" or "thermal"
    props: Dict[str, object] = field(default_factory=dict)

    @property
    def name(self) -> str:
        return f"{self.a[0]}.{self.a[1]}->{self.b[0]}.{self.b[1]}"

    def other(self, ref: str) -> PortRef:
        return self.b if self.a[0] == ref else self.a


@dataclass
class Netlist:
    components: Dict[str, Component] = field(default_factory=dict)
    pipes: List[Link] = field(default_factory=list)
    signals: List[Link] = field(default_factory=list)
    thermal: List[Link] = field(default_factory=list)
    title: str = ""
    source: str = ""

    @classmethod
    def load(cls, path: str) -> "Netlist":
        if path.lower().endswith(".json"):
            with open(path, encoding="utf-8") as f:
                net = cls.from_json(json.load(f))
        else:
            with open(path, encoding="utf-8") as f:
                net = cls.from_psch(f.read())
        net.source = os.path.abspath(path)
        return net

    # ------------------------------------------------------------------ .psch
    @classmethod
    def from_psch(cls, text: str) -> "Netlist":
        net = cls()
        section = None
        for lineno, raw in enumerate(text.splitlines(), 1):
            line = raw.strip()
            if not line:
                continue
            if line.startswith("#"):
                if not net.title and net.components == {} and "--" in line:
                    net.title = line.lstrip("# ").strip()
                continue
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip().lower()
                continue
            if section is None:
                continue                      # "Version 1" and anything before the first section
            try:
                tokens = shlex.split(line, comments=True, posix=True)
            except ValueError as e:
                raise ValueError(f"line {lineno}: {e}: {raw!r}") from None
            if not tokens:
                continue
            if section == "components":
                if len(tokens) < 2:
                    raise ValueError(f"line {lineno}: a component needs a tag and a type: {raw!r}")
                ref, ctype = tokens[0], tokens[1]
                net.components[ref] = Component(ref, ctype, _props(tokens[2:]))
            elif section in ("pipes", "signals", "thermal"):
                if len(tokens) < 3 or tokens[1] != "->":
                    raise ValueError(f"line {lineno}: expected 'TAG.port -> TAG.port': {raw!r}")
                link = Link(_port(tokens[0], lineno), _port(tokens[2], lineno),
                            section.rstrip("s") if section != "thermal" else "thermal",
                            _props(tokens[3:]))
                getattr(net, section).append(link)
            # placement, routes and anything unknown: drawing-only, ignored
        net._check()
        return net

    # ------------------------------------------------------------------ JSON
    @classmethod
    def from_json(cls, d: dict) -> "Netlist":
        net = cls()
        for c in d.get("components", []):
            props = dict(c.get("props", {}))
            props = {k: _num(v) for k, v in props.items()}
            net.components[c["ref"]] = Component(c["ref"], c["type"], props)
        for section, kind in (("pipes", "pipe"), ("signals", "signal"), ("thermal", "thermal")):
            for L in d.get(section, []):
                props = {k: _num(v) for k, v in dict(L.get("props", {})).items()}
                getattr(net, section).append(Link((L["a"]["ref"], L["a"]["port"]),
                                                  (L["b"]["ref"], L["b"]["port"]), kind, props))
        net._check()
        return net

    def _check(self) -> None:
        for L in self.pipes + self.signals + self.thermal:
            for ref, _ in (L.a, L.b):
                if ref not in self.components:
                    raise ValueError(f"{L.kind} {L.name} names {ref!r}, which is not a component")

    def ports_of(self, ref: str, kinds=("pipe",)) -> List[str]:
        out = []
        for L in self.links(kinds):
            for r, p in (L.a, L.b):
                if r == ref and p not in out:
                    out.append(p)
        return out

    def links(self, kinds=("pipe", "signal", "thermal")) -> List[Link]:
        out: List[Link] = []
        if "pipe" in kinds:
            out += self.pipes
        if "signal" in kinds:
            out += self.signals
        if "thermal" in kinds:
            out += self.thermal
        return out


def _port(token: str, lineno: int) -> PortRef:
    if "." not in token:
        raise ValueError(f"line {lineno}: {token!r} is not TAG.port")
    ref, port = token.rsplit(".", 1)
    return ref, port


def _num(v):
    if isinstance(v, str):
        try:
            return float(v)
        except ValueError:
            return v
    return v


def _props(tokens: List[str]) -> Dict[str, object]:
    out: Dict[str, object] = {}
    for tok in tokens:
        if "=" not in tok:
            out[tok] = True
            continue
        k, v = tok.split("=", 1)
        out[k] = _num(v)
    return out
