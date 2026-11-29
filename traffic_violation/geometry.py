"""Small, dependency-free geometry helpers for normalized camera coordinates."""

from __future__ import annotations

import math
from collections.abc import Sequence

Point = tuple[float, float]
EPSILON = 1e-9


def point(value: Sequence[float], label: str = "point", normalized: bool = True) -> Point:
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError(f"{label} must contain two numbers")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in value):
        raise ValueError(f"{label} must contain finite numbers")
    result = float(value[0]), float(value[1])
    if not all(math.isfinite(v) for v in result):
        raise ValueError(f"{label} must contain finite numbers")
    if normalized and not all(0 <= v <= 1 for v in result):
        raise ValueError(f"{label} coordinates must be in [0, 1]")
    return result


def subtract(a: Point, b: Point) -> Point:
    return a[0] - b[0], a[1] - b[1]


def dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1]


def cross(a: Point, b: Point) -> float:
    return a[0] * b[1] - a[1] * b[0]


def length(a: Point) -> float:
    return math.hypot(*a)


def signed_side(p: Point, line: tuple[Point, Point]) -> float:
    return cross(subtract(line[1], line[0]), subtract(p, line[0]))


def point_on_segment(p: Point, a: Point, b: Point) -> bool:
    return (
        abs(cross(subtract(b, a), subtract(p, a))) <= EPSILON
        and min(a[0], b[0]) - EPSILON <= p[0] <= max(a[0], b[0]) + EPSILON
        and min(a[1], b[1]) - EPSILON <= p[1] <= max(a[1], b[1]) + EPSILON
    )


def segment_intersection(a: Point, b: Point, c: Point, d: Point) -> Point | None:
    """Return a finite-segment intersection; parallel/collinear paths return None."""
    ab, cd = subtract(b, a), subtract(d, c)
    denominator = cross(ab, cd)
    if abs(denominator) <= EPSILON:
        return None
    ca = subtract(c, a)
    t, u = cross(ca, cd) / denominator, cross(ca, ab) / denominator
    if -EPSILON <= t <= 1 + EPSILON and -EPSILON <= u <= 1 + EPSILON:
        return a[0] + t * ab[0], a[1] + t * ab[1]
    return None


def point_in_polygon(p: Point, polygon: Sequence[Point]) -> bool:
    """Ray casting with boundary points considered inside the monitoring zone."""
    inside = False
    previous = polygon[-1]
    for current in polygon:
        if point_on_segment(p, previous, current):
            return True
        if (current[1] > p[1]) != (previous[1] > p[1]):
            intersection_x = (
                (previous[0] - current[0]) * (p[1] - current[1])
                / (previous[1] - current[1]) + current[0]
            )
            if p[0] < intersection_x:
                inside = not inside
        previous = current
    return inside


def validate_polygon(value: Sequence[Sequence[float]], label: str) -> tuple[Point, ...]:
    if not isinstance(value, (list, tuple)) or len(value) < 3:
        raise ValueError(f"{label} must have at least three vertices")
    polygon = tuple(point(p, label) for p in value)
    if len(set(polygon)) != len(polygon):
        raise ValueError(f"{label} contains duplicate vertices; do not repeat the closing vertex")
    area_twice = sum(cross(a, b) for a, b in zip(polygon, polygon[1:] + polygon[:1]))
    if abs(area_twice) <= EPSILON:
        raise ValueError(f"{label} must have nonzero area")
    edges = list(zip(polygon, polygon[1:] + polygon[:1]))
    for i, (a, b) in enumerate(edges):
        for j, (c, d) in enumerate(edges):
            if j <= i or j == i + 1 or (i == 0 and j == len(edges) - 1):
                continue
            if segment_intersection(a, b, c, d) is not None or any(
                (point_on_segment(a, c, d), point_on_segment(b, c, d),
                 point_on_segment(c, a, b), point_on_segment(d, a, b))
            ):
                raise ValueError(f"{label} must not self-intersect")
    return polygon
