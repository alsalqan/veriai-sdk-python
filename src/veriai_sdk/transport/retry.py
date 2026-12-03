"""Bounded deterministic retry decisions."""

from veriai_sdk.config.models import RetryPolicy


def backoff_seconds(policy: RetryPolicy, attempt: int) -> float:
    value = policy.initial_backoff_seconds * (2 ** max(0, attempt - 1))
    return float(min(value, policy.maximum_backoff_seconds))
