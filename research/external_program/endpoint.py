from math import exp, log, sqrt


def estimate(row):
    a, n = row["active_events"], row["active_n"]
    b, m = row["placebo_events"], row["placebo_n"]
    if not (0 < a < n and 0 < b < m):
        raise ValueError("Expected estimable event counts")
    return -log((a / n) / (b / m)), sqrt(1 / a - 1 / n + 1 / b - 1 / m)


def clinical_scale(effect, row):
    return exp(-effect)
