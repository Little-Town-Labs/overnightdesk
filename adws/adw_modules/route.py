"""Route decision from the `delivery-classify` block in `delivery.md` (R9).

Contract, shared with the `delivery-classify` skill (T5): one `## Classification` section with
`Classification`, `Route`, `Selected task IDs` and `Graph evidence summary` bullets. Anything
missing, ambiguous, invalid or inconsistent fails closed to `readonly-delegation`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum

CONTEXTS = ("greenfield", "brownfield")
SCALES = ("micro", "feature", "system")
RISKS = ("routine", "sensitive", "production")
_TASK_ID = re.compile(r"^T\d+$")
_LABELS = ("Classification", "Route", "Selected task IDs", "Graph evidence summary")


class Route(str, Enum):
    LIGHTWEIGHT = "lightweight"
    MUTABLE = "mutable-delegation"
    READONLY = "readonly-delegation"


@dataclass(frozen=True)
class RouteDecision:
    route: Route
    classification: tuple[str, str, str] | None
    task_ids: tuple[str, ...]
    reason: str
    graph_summary: str = ""


def _closed(reason: str) -> RouteDecision:
    return RouteDecision(Route.READONLY, None, (), reason)


def _section_body(text: str, heading: str) -> list[str] | str:
    """Lines of the single `heading` section, or an error string."""
    lines = text.splitlines()
    starts = [i for i, line in enumerate(lines) if line.strip() == heading]
    if not starts:
        return f"no `{heading}` section"
    if len(starts) > 1:
        return f"more than one `{heading}` section"
    body = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("#"):
            break
        body.append(line)
    return body


def _expected_route(scale: str, risk: str) -> Route:
    if risk != "routine":
        return Route.READONLY
    return Route.LIGHTWEIGHT if scale == "micro" else Route.MUTABLE


def parse_delivery_route(text: str) -> RouteDecision:
    if not text or not text.strip():
        return _closed("delivery.md is empty")
    body = _section_body(text, "## Classification")
    if isinstance(body, str):
        return _closed(body)

    values: dict[str, str] = {}
    for line in body:
        match = re.match(r"^- ([A-Za-z ]+):\s*(.*)$", line.strip())
        if not match or match.group(1) not in _LABELS:
            continue
        label, value = match.group(1), match.group(2).strip().strip("`").strip()
        if label in values:
            return _closed(f"duplicate `{label}` bullet")
        values[label] = value

    for label in ("Classification", "Route"):
        if not values.get(label):
            return _closed(f"missing `{label}` bullet")

    parts = tuple(p.strip() for p in values["Classification"].split("/"))
    if len(parts) != 3 or parts[0] not in CONTEXTS or parts[1] not in SCALES or parts[2] not in RISKS:
        return _closed(f"invalid classification `{values['Classification']}`")
    try:
        route = Route(values["Route"])
    except ValueError:
        return _closed(f"unknown route `{values['Route']}`")

    expected = _expected_route(parts[1], parts[2])
    if route is not expected:
        return _closed(f"route `{route.value}` is inconsistent with classification "
                       f"`{values['Classification']}` (expected `{expected.value}`)")

    task_ids: tuple[str, ...] = ()
    raw_ids = values.get("Selected task IDs", "")
    if raw_ids:
        ids = tuple(p.strip() for p in raw_ids.split(","))
        if not all(_TASK_ID.match(i) for i in ids):
            return _closed(f"invalid selected task IDs `{raw_ids}`")
        task_ids = ids
    return RouteDecision(route, parts, task_ids, "ok", values.get("Graph evidence summary", ""))


def starts_factory(route: Route) -> bool:
    return route is not Route.LIGHTWEIGHT


def builder_allowed(route: Route) -> bool:
    return route is Route.MUTABLE
