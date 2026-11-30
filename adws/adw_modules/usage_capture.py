"""Usage and model facts for one Pi call, read from its JSON stream (R14). Stdlib only.

A field the stream does not provide is None with a reason, never zero. Sums are all or nothing: if any
assistant message lacks a field, that field's sum is unknown rather than partial.
`total_tokens` is Pi's own per-message `totalTokens` summed, which counts cached prompt on every turn; it is not
billed input plus output.
"""

from __future__ import annotations

TOKEN_FIELDS = (("input_tokens", "input"), ("output_tokens", "output"), ("cache_read_tokens", "cacheRead"),
                ("cache_write_tokens", "cacheWrite"), ("reasoning_tokens", "reasoning"), ("total_tokens", "totalTokens"))
COST_FIELDS = (("input_cost", "input"), ("output_cost", "output"), ("cache_read_cost", "cacheRead"),
               ("cache_write_cost", "cacheWrite"), ("total_cost", "total"))


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class StreamUsage:
    def __init__(self) -> None:
        self.messages: list[dict] = []

    def observe(self, event: dict) -> None:
        message = event.get("message") if event.get("type") == "message_end" else None
        if isinstance(message, dict) and message.get("role") == "assistant":
            self.messages.append(message)

    def finish(self, requested_model: str, requested_thinking: str) -> dict:
        n = len(self.messages)
        row: dict = {"requested_model": requested_model, "requested_thinking": requested_thinking,
                     "assistant_messages": n, "reported_provider": None, "reported_model": None,
                     "reported_thinking": None, "model_matches": None, "duration_ms": None, "stop_reason": None,
                     "tokens_missing": 0}
        row.update({name: None for name, _ in TOKEN_FIELDS + COST_FIELDS})
        reasons: list[str] = []
        if n == 0:
            row["tokens_missing"] = 1
            row["missing_reason"] = "no assistant message_end events in the Pi stream"
            return row

        usages = [m["usage"] if isinstance(m.get("usage"), dict) else None for m in self.messages]
        absent = sum(1 for u in usages if u is None)
        if absent:
            row["tokens_missing"] = 1
            reasons.append(f"usage absent on {absent} of {n} assistant messages")
        else:
            gone = []
            for name, key in TOKEN_FIELDS:
                values = [u.get(key) for u in usages]
                if all(_number(v) for v in values):
                    row[name] = int(sum(values))
                else:
                    gone.append(name)
            if gone:
                row["tokens_missing"] = 1
                reasons.append(f"{', '.join(gone)} absent from the stream")
            costs = [u.get("cost") if isinstance(u.get("cost"), dict) else {} for u in usages]
            lost = []
            for name, key in COST_FIELDS:
                values = [c.get(key) for c in costs]
                if all(_number(v) for v in values):
                    row[name] = float(sum(values))
                else:
                    lost.append(name)
            if lost:
                reasons.append(f"{', '.join(lost)} absent from the stream (cost)")

        models = sorted({m["model"] for m in self.messages if m.get("model")})
        providers = sorted({m["provider"] for m in self.messages if m.get("provider")})
        thinking = sorted({m["thinkingLevel"] for m in self.messages if m.get("thinkingLevel")})
        if models:
            row["reported_model"] = ",".join(models)
            row["reported_provider"] = ",".join(providers) or None
            wanted_provider, _, wanted_model = requested_model.rpartition("/")
            ok = models == [wanted_model] and (not wanted_provider or providers == [wanted_provider])
            row["model_matches"] = 1 if ok else 0
        else:
            reasons.append("reported_model absent from the stream")
        if thinking:
            row["reported_thinking"] = ",".join(thinking)
        else:
            reasons.append("reported_thinking absent from the stream")
        durations = [m.get("durationMs") for m in self.messages]
        if all(_number(d) for d in durations):
            row["duration_ms"] = int(sum(durations))
        else:
            reasons.append(f"duration_ms absent on {sum(1 for d in durations if not _number(d))} of {n} assistant messages")
        stop = self.messages[-1].get("stopReason")
        if stop:
            row["stop_reason"] = stop
        else:
            reasons.append("stop_reason absent from the stream")
        row["missing_reason"] = "; ".join(reasons)
        return row
