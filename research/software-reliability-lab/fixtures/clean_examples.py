"""Negative controls expected not to trigger the prototype rules."""


def collect(items=None):
    if items is None:
        items = []
    return items


def parse_number(value):
    try:
        return int(value)
    except ValueError:
        return None


def safe_default(*, enabled=False, retries=3):
    return enabled, retries
