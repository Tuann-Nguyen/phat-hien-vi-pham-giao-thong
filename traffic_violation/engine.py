"""Configurable violation rules independent of the object detector and video reader.

All geometry is normalized to [0, 1]. The anchor is the bottom-center of the
detected bounding box: a reproducible image-plane proxy, not a measured wheel
contact point. Timestamps always refer to the SOURCE video, never wall time.
Event confidence is the detector's confidence and is not a probability of guilt.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field
from typing import Any

from .geometry import (
    EPSILON, Point, cross, dot, length, point, point_in_polygon,
    segment_intersection, signed_side, subtract, validate_polygon,
)


def _number(value: Any, label: str, minimum: float = 0, strict: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite number")
    result = float(value)
    if not math.isfinite(result) or (result <= minimum if strict else result < minimum):
        comparator = ">" if strict else ">="
        raise ValueError(f"{label} must be finite and {comparator} {minimum}")
    return result


def _identifier(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return value.strip()


def _vector(value: Any, label: str) -> Point:
    result = point(value, label, normalized=False)
    magnitude = length(result)
    if not math.isfinite(magnitude) or magnitude <= EPSILON:
        raise ValueError(f"{label} must not be a zero vector")
    return result[0] / magnitude, result[1] / magnitude


def _rectangle(value: Any, label: str) -> tuple[float, float, float, float]:
    if not isinstance(value, (list, tuple)) or len(value) != 4:
        raise ValueError(f"{label} must be [x1, y1, x2, y2]")
    a, b = point(value[:2], label), point(value[2:], label)
    if a[0] >= b[0] or a[1] >= b[1]:
        raise ValueError(f"{label} must have positive width and height")
    return a[0], a[1], b[0], b[1]


@dataclass(frozen=True)
class SignalConfig:
    id: str
    roi: tuple[float, float, float, float]


@dataclass(frozen=True)
class ZoneConfig:
    id: str
    polygon: tuple[Point, ...]
    allowed_direction: Point
    signal_id: str | None = None
    stop_line: tuple[Point, Point] | None = None
    crossing_direction: Point | None = None


@dataclass(frozen=True)
class WrongWayConfig:
    min_duration: float = 0.6
    min_displacement: float = 0.03
    cosine_threshold: float = -0.5


@dataclass(frozen=True)
class RedLightConfig:
    min_red_duration: float = 0.2
    max_unknown_gap: float = 0.0
    line_margin: float = 0.0


SUPPORTED_TRACKERS = ("bytetrack", "ocsort")
_GAP_EPSILON = 1e-9


@dataclass(frozen=True)
class CameraConfig:
    name: str
    vehicle_classes: tuple[str, ...]
    signals: tuple[SignalConfig, ...]
    zones: tuple[ZoneConfig, ...]
    wrong_way: WrongWayConfig = field(default_factory=WrongWayConfig)
    red_light: RedLightConfig = field(default_factory=RedLightConfig)
    max_track_gap: float = 1.0
    detection_only: bool = False
    confidence_threshold: float | None = None
    signal_smoothing_window: int = 1
    tracker_type: str = "bytetrack"

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> CameraConfig:
        if not isinstance(data, Mapping):
            raise ValueError("camera configuration must be an object")
        name = _identifier(data.get("name", "Camera"), "name")
        classes = data.get("vehicle_classes", ["car", "motorcycle"])
        if not isinstance(classes, (list, tuple)) or not classes:
            raise ValueError("vehicle_classes must be a nonempty list")
        classes = tuple(_identifier(c, "vehicle class") for c in classes)
        if len(set(classes)) != len(classes):
            raise ValueError("vehicle_classes contains duplicates")
        raw_signals, raw_zones = data.get("signals", []), data.get("zones", [])
        if not isinstance(raw_signals, (list, tuple)):
            raise ValueError("signals must be a list")
        detection_only = data.get('detection_only', False)
        if not isinstance(detection_only, bool):
            raise ValueError('detection_only must be boolean')
        if detection_only and (raw_zones or raw_signals):
            raise ValueError('detection_only requires empty zones and signals')
        if not isinstance(raw_zones, (list, tuple)) or (not raw_zones and not detection_only):
            raise ValueError("zones must be a nonempty list")
        signals: list[SignalConfig] = []
        for item in raw_signals:
            if not isinstance(item, Mapping):
                raise ValueError("each signal must be an object")
            signals.append(SignalConfig(_identifier(item.get("id"), "signal id"),
                                        _rectangle(item.get("roi"), "signal roi")))
        signal_ids = {s.id for s in signals}
        if len(signal_ids) != len(signals):
            raise ValueError("signal IDs must be unique")
        zones: list[ZoneConfig] = []
        for item in raw_zones:
            if not isinstance(item, Mapping):
                raise ValueError("each zone must be an object")
            zone_id = _identifier(item.get("id"), "zone id")
            polygon = validate_polygon(item.get("polygon"), f"zone {zone_id} polygon")
            allowed = _vector(item.get("allowed_direction"), f"zone {zone_id} allowed_direction")
            signal_id, stop_line = item.get("signal_id"), item.get("stop_line")
            crossing_direction = item.get("crossing_direction")
            if signal_id is not None:
                signal_id = _identifier(signal_id, f"zone {zone_id} signal_id")
                if signal_id not in signal_ids:
                    raise ValueError(f"zone {zone_id} references an unknown signal")
            if stop_line is not None:
                if not isinstance(stop_line, (list, tuple)) or len(stop_line) != 2:
                    raise ValueError(f"zone {zone_id} stop_line requires two endpoints")
                stop_line = tuple(point(p, f"zone {zone_id} stop_line") for p in stop_line)
                if length(subtract(stop_line[1], stop_line[0])) <= EPSILON:
                    raise ValueError(f"zone {zone_id} stop_line endpoints must differ")
                if signal_id is None:
                    raise ValueError(f"zone {zone_id} stop_line requires signal_id")
                crossing_direction = _vector(
                    allowed if crossing_direction is None else crossing_direction,
                    f"zone {zone_id} crossing_direction",
                )
                if abs(cross(subtract(stop_line[1], stop_line[0]), crossing_direction)) <= EPSILON:
                    raise ValueError(f"zone {zone_id} crossing_direction cannot be parallel to stop_line")
            elif crossing_direction is not None:
                crossing_direction = _vector(crossing_direction, f"zone {zone_id} crossing_direction")
            zones.append(ZoneConfig(zone_id, polygon, allowed, signal_id, stop_line, crossing_direction))
        if len({z.id for z in zones}) != len(zones):
            raise ValueError("zone IDs must be unique")
        wrong = data.get("wrong_way", {})
        red = data.get("red_light", {})
        if not isinstance(wrong, Mapping) or not isinstance(red, Mapping):
            raise ValueError("wrong_way and red_light must be objects")
        cosine = _number(wrong.get("cosine_threshold", -0.5), "cosine_threshold", minimum=-1)
        if cosine >= 0:
            raise ValueError("cosine_threshold must be in [-1, 0)")
        wrong_config = WrongWayConfig(
            _number(wrong.get("min_duration", 0.6), "min_duration"),
            _number(wrong.get("min_displacement", 0.03), "min_displacement", strict=True),
            cosine,
        )
        raw_conf = data.get("confidence_threshold")
        conf: float | None = None
        if raw_conf is not None:
            conf = _number(raw_conf, "confidence_threshold", strict=True)
            if conf > 1:
                raise ValueError("confidence_threshold must be in (0, 1]")
        smooth = data.get("signal_smoothing_window", 1)
        if isinstance(smooth, bool) or not isinstance(smooth, int) or smooth < 1:
            raise ValueError("signal_smoothing_window must be a positive integer")
        raw_tracker = data.get("tracker_type", "bytetrack")
        if not isinstance(raw_tracker, str) or raw_tracker.strip().lower() not in SUPPORTED_TRACKERS:
            raise ValueError(f"tracker_type must be one of {SUPPORTED_TRACKERS}")
        tracker_type = raw_tracker.strip().lower()
        line_margin = _number(red.get("line_margin", 0.0), "line_margin")
        return cls(name, classes, tuple(signals), tuple(zones), wrong_config,
                   RedLightConfig(_number(red.get("min_red_duration", 0.2), "min_red_duration"),
                                  _number(red.get("max_unknown_gap", 0.0), "max_unknown_gap"),
                                  line_margin),
                   _number(data.get("max_track_gap", 1.0), "max_track_gap", strict=True),
                   detection_only, conf, smooth, tracker_type)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TrackObservation:
    track_id: int
    bbox: tuple[float, float, float, float]
    class_name: str
    confidence: float = 1.0

    def __post_init__(self) -> None:
        if isinstance(self.track_id, bool) or not isinstance(self.track_id, int) or self.track_id < 0:
            raise ValueError("track_id must be a nonnegative integer")
        object.__setattr__(self, "bbox", _rectangle(self.bbox, "bbox"))
        object.__setattr__(self, "class_name", _identifier(self.class_name, "class_name"))
        confidence = _number(self.confidence, "confidence")
        if confidence > 1:
            raise ValueError("confidence must be in [0, 1]")
        object.__setattr__(self, "confidence", confidence)

    @property
    def position(self) -> Point:
        x1, _, x2, y2 = self.bbox
        return (x1 + x2) / 2, y2


@dataclass(frozen=True)
class ViolationEvent:
    id: str
    track_id: int
    kind: str
    timestamp: float
    class_name: str
    confidence: float
    position: Point
    zone_id: str
    details: dict[str, Any] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class _ZoneState:
    previous_side: float | None = None
    last_before_position: Point | None = None
    wrong_start_time: float | None = None
    wrong_start_position: Point | None = None

    def reset_wrong(self) -> None:
        self.wrong_start_time = None
        self.wrong_start_position = None


@dataclass
class _TrackState:
    position: Point
    timestamp: float
    zones: dict[str, _ZoneState] = field(default_factory=dict)
    emitted: set[tuple[str, str]] = field(default_factory=set)
    observed_in_previous_update: bool = True


class ViolationEngine:
    """A fresh engine instance represents one source-video processing run.

    Per-track state and de-duplication are evicted after max_track_gap seconds.
    A recycled ID after that gap is a new session; video-wide re-identification
    across long occlusions is intentionally not claimed.
    Any update without an eligible observation breaks wrong-way continuity;
    the next observation is only a new motion baseline, even within that gap.
    """

    def __init__(self, config: CameraConfig):
        if not isinstance(config, CameraConfig):
            raise ValueError("config must be CameraConfig.from_dict(...) result")
        self.config = config
        self._tracks: dict[int, _TrackState] = {}
        self._red_since: dict[str, float | None] = {s.id: None for s in config.signals}
        self._last_red_time: dict[str, float | None] = {s.id: None for s in config.signals}
        self._last_unknown_time: dict[str, float | None] = {s.id: None for s in config.signals}
        self._current_colors: dict[str, str] = {s.id: "unknown" for s in config.signals}
        self._current_raw_colors: dict[str, str] = {s.id: "unknown" for s in config.signals}
        self._last_timestamp: float | None = None
        self._event_counter = 0

    def update(self, observations: list[TrackObservation], timestamp: float,
               signal_states: dict[str, str],
               raw_signal_states: Mapping[str, str] | None = None) -> list[ViolationEvent]:
        timestamp = _number(timestamp, "timestamp")
        if self._last_timestamp is not None and timestamp < self._last_timestamp:
            raise ValueError("source video timestamps must not move backwards")
        if not isinstance(signal_states, Mapping):
            raise ValueError("signal_states must be an object")
        if raw_signal_states is not None and not isinstance(raw_signal_states, Mapping):
            raise ValueError("raw_signal_states must be an object")
        if not isinstance(observations, (list, tuple)):
            raise ValueError("observations must be a list of TrackObservation instances")
        colors = {}
        raw_colors = {}
        for signal in self.config.signals:
            value = signal_states.get(signal.id, "unknown")
            if not isinstance(value, str) or value.lower() not in {"red", "yellow", "green", "unknown"}:
                raise ValueError(f"invalid state for signal {signal.id}")
            colors[signal.id] = value.lower()
            if raw_signal_states is not None:
                raw_val = raw_signal_states.get(signal.id, "unknown")
                if not isinstance(raw_val, str) or raw_val.lower() not in {"red", "yellow", "green", "unknown"}:
                    raise ValueError(f"invalid raw state for signal {signal.id}")
                raw_colors[signal.id] = raw_val.lower()
            else:
                raw_colors[signal.id] = colors[signal.id]
        seen = set()
        for observation in observations:
            if not isinstance(observation, TrackObservation):
                raise ValueError("observations must contain TrackObservation instances")
            if observation.track_id in seen:
                raise ValueError("a track ID may appear only once in each update")
            seen.add(observation.track_id)
        # Lost frames invalidate assumptions about an uninterrupted red interval.
        if self._last_timestamp is not None and timestamp - self._last_timestamp > self.config.max_track_gap + _GAP_EPSILON:
            self._red_since = {s.id: None for s in self.config.signals}
            self._last_red_time = {s.id: None for s in self.config.signals}
            self._last_unknown_time = {s.id: None for s in self.config.signals}
        self._last_timestamp = timestamp
        for signal_id, color in colors.items():
            self._current_colors[signal_id] = color
            self._current_raw_colors[signal_id] = raw_colors[signal_id]
            if color == "red":
                self._last_red_time[signal_id] = timestamp
                if self._red_since[signal_id] is None:
                    self._red_since[signal_id] = timestamp
            elif color == "unknown":
                self._last_unknown_time[signal_id] = timestamp
                last_red = self._last_red_time[signal_id]
                if (self.config.red_light.max_unknown_gap <= 0
                        or last_red is None
                        or (timestamp - last_red) > self.config.red_light.max_unknown_gap + EPSILON):
                    self._red_since[signal_id] = None
                    self._last_red_time[signal_id] = None
            else:
                self._red_since[signal_id] = None
                self._last_red_time[signal_id] = None
        self._tracks = {tid: state for tid, state in self._tracks.items()
                        if timestamp - state.timestamp <= self.config.max_track_gap + _GAP_EPSILON}
        observed_ids = {obs.track_id for obs in observations
                        if obs.class_name in self.config.vehicle_classes}
        for track_id, track in self._tracks.items():
            if track_id not in observed_ids:
                track.observed_in_previous_update = False
                for state in track.zones.values():
                    state.reset_wrong()
        events: list[ViolationEvent] = []
        for observation in observations:
            if observation.class_name not in self.config.vehicle_classes:
                continue
            previous = self._tracks.get(observation.track_id)
            position = observation.position
            if previous is None:
                previous = _TrackState(position, timestamp)
                self._tracks[observation.track_id] = previous
            for zone in self.config.zones:
                state = previous.zones.setdefault(zone.id, _ZoneState())
                self._check_red(zone, state, previous, observation, timestamp, events)
                self._check_wrong(zone, state, previous, observation, timestamp, events)
            previous.position, previous.timestamp = position, timestamp
            previous.observed_in_previous_update = True
        return events

    def _emit(self, zone: ZoneConfig, previous: _TrackState, obs: TrackObservation,
              timestamp: float, kind: str, details: dict[str, Any], events: list[ViolationEvent]) -> None:
        key = zone.id, kind
        if key in previous.emitted:
            return
        previous.emitted.add(key)
        self._event_counter += 1
        events.append(ViolationEvent(
            f"event-{self._event_counter:06d}", obs.track_id, kind, timestamp,
            obs.class_name, obs.confidence, obs.position, zone.id,
            {"anchor": "bbox_bottom_center", "confidence_type": "detector_score", **details},
        ))

    def _check_red(self, zone: ZoneConfig, state: _ZoneState, previous: _TrackState,
                   obs: TrackObservation, timestamp: float, events: list[ViolationEvent]) -> None:
        if zone.stop_line is None:
            return
        direction = zone.crossing_direction or zone.allowed_direction
        orientation = cross(subtract(zone.stop_line[1], zone.stop_line[0]), direction)
        line_len = length(subtract(zone.stop_line[1], zone.stop_line[0]))
        side = (signed_side(obs.position, zone.stop_line) / line_len) * (1 if orientation > 0 else -1)
        margin = self.config.red_light.line_margin
        threshold = max(EPSILON, margin)
        old_side = state.previous_side
        before_pos = state.last_before_position or previous.position
        red_since = self._red_since.get(zone.signal_id)
        current_color = self._current_colors.get(zone.signal_id, "unknown")
        current_raw_color = self._current_raw_colors.get(zone.signal_id, current_color)
        effective_red = current_color == "red" and current_raw_color == "red"
        last_unknown = self._last_unknown_time.get(zone.signal_id)
        if abs(side) > threshold or (not effective_red and side >= -EPSILON):
            state.previous_side = side
            if side < -threshold:
                state.last_before_position = obs.position
            elif not effective_red and side >= -EPSILON:
                state.last_before_position = None
        # A crossing hidden by a track gap or unknown signal could predate the current red phase.
        if (old_side is None or old_side >= -threshold or side <= threshold
                or not effective_red
                or red_since is None
                or (not previous.observed_in_previous_update and (
                    red_since > previous.timestamp
                    or (last_unknown is not None and last_unknown > previous.timestamp)))
                or timestamp - red_since + EPSILON < self.config.red_light.min_red_duration
                or dot(subtract(obs.position, before_pos), direction) <= EPSILON):
            return
        intersection = segment_intersection(before_pos, obs.position, *zone.stop_line)
        if intersection is not None and point_in_polygon(intersection, zone.polygon):
            self._emit(zone, previous, obs, timestamp, "red_light",
                       {"signal_id": zone.signal_id, "signal_state": "red",
                        "red_duration": timestamp - red_since}, events)

    def _check_wrong(self, zone: ZoneConfig, state: _ZoneState, previous: _TrackState,
                     obs: TrackObservation, timestamp: float, events: list[ViolationEvent]) -> None:
        if (not previous.observed_in_previous_update
                or not point_in_polygon(obs.position, zone.polygon)
                or not point_in_polygon(previous.position, zone.polygon)
                or timestamp <= previous.timestamp):
            state.reset_wrong()
            return
        step = subtract(obs.position, previous.position)
        distance = length(step)
        if distance <= EPSILON:
            state.reset_wrong()
            return
        cosine = dot(step, zone.allowed_direction) / (distance * length(zone.allowed_direction))
        if cosine > self.config.wrong_way.cosine_threshold:
            state.reset_wrong()
            return
        if state.wrong_start_time is None:
            state.wrong_start_time = previous.timestamp
            state.wrong_start_position = previous.position
        duration = timestamp - state.wrong_start_time
        displacement = length(subtract(obs.position, state.wrong_start_position))
        if (duration + EPSILON >= self.config.wrong_way.min_duration
                and displacement + EPSILON >= self.config.wrong_way.min_displacement):
            self._emit(zone, previous, obs, timestamp, "wrong_way",
                       {"duration": duration, "displacement": displacement,
                        "allowed_direction": list(zone.allowed_direction)}, events)
