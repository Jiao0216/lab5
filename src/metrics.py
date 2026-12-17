"""Small in-process operational metrics."""

_request_count = 0
_total_latency = 0.0


def record_request():
    """Record one completed or attempted request."""
    global _request_count

    _request_count += 1
    return _request_count


def record_latency(seconds: float):
    """Record request latency in seconds."""
    global _total_latency

    if not isinstance(seconds, (int, float)) or isinstance(seconds, bool):
        raise TypeError("latency must be a number")
    if seconds < 0:
        raise ValueError("latency must not be negative")

    _total_latency += float(seconds)
    return _total_latency


def get_metrics():
    """Return request count and average latency."""
    average_latency = _total_latency / _request_count if _request_count else 0.0
    return {
        "request_count": _request_count,
        # Reported to microsecond precision, which also keeps float noise out.
        "average_latency": round(average_latency, 6),
    }
