"""HSV signal estimation from manually configured ROI, not a trained model."""
from collections import Counter, deque
import cv2
import numpy as np


def signal_states(frame, signals):
    states = {}
    height, width = frame.shape[:2]
    for signal in signals:
        # Config objects and raw dictionaries are both supported.
        item = signal if isinstance(signal, dict) else vars(signal)
        x1, y1, x2, y2 = item['roi']
        crop = frame[int(y1 * height):max(int(y1 * height) + 1, int(y2 * height)),
                     int(x1 * width):max(int(x1 * width) + 1, int(x2 * width))]
        if crop.size == 0:
            states[item['id']] = 'unknown'
            continue
        hsv = cv2.cvtColor(crop, cv2.COLOR_BGR2HSV)
        h, s, v = cv2.split(hsv)
        valid = (s >= 90) & (v >= 100)
        ratios = {'red': float(np.mean(valid & ((h <= 10) | (h >= 170)))),
                  'yellow': float(np.mean(valid & (h >= 18) & (h <= 35))),
                  'green': float(np.mean(valid & (h >= 40) & (h <= 90)))}
        ranked = sorted(ratios, key=ratios.get, reverse=True)
        first, second = ranked[:2]
        states[item['id']] = first if ratios[first] >= 0.025 and ratios[first] > ratios[second] * 1.5 else 'unknown'
    return states


class SignalSmoother:
    """Fail-closed asymmetric smoother: suppresses isolated red spikes without carrying red over green/yellow/unknown."""

    def __init__(self, window: int = 1):
        if isinstance(window, bool) or not isinstance(window, int) or window < 1:
            raise ValueError('signal_smoothing_window must be a positive integer')
        self.window = window
        self._history: dict[str, deque[str]] = {}

    def update_detailed(self, frame, signals) -> tuple[dict[str, str], dict[str, str]]:
        raw = signal_states(frame, signals)
        if self.window == 1:
            return raw, dict(raw)
        smoothed = {}
        threshold = self.window // 2 + 1
        for signal_id, color in raw.items():
            history = self._history.setdefault(signal_id, deque(maxlen=self.window))
            if color in ('green', 'yellow'):
                # Confirmed non-red phase immediately clears prior red memory.
                history.clear()
                history.append(color)
                smoothed[signal_id] = color
                continue
            history.append(color)
            if color == 'unknown':
                # Never synthesize red on an unknown frame (fail-closed at crossing).
                smoothed[signal_id] = 'unknown'
                continue
            red_count = sum(1 for state in history if state == 'red')
            smoothed[signal_id] = 'red' if red_count >= threshold else 'unknown'
        return raw, smoothed

    def update(self, frame, signals) -> dict[str, str]:
        return self.update_detailed(frame, signals)[1]
