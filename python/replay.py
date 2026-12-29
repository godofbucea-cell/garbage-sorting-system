"""Offline only. No device imports, no I/O to actuators."""
from dataclasses import dataclass

# Route IDs are the original ASCII protocol, not training class indices.
ROUTES = {'youhai': ('有害垃圾',1), 'khs': ('可回收物',2),
          'qita': ('其他垃圾',3), 'chuyu': ('厨余垃圾',4)}

@dataclass
class Replay:
    previous: int = 0
    count: int = 0

    def observe(self, name):
        # Preserve the original behavior on empty frames.
        if name is None:
            return None
        route = ROUTES[name][1]
        self.count = self.count + 1 if route == self.previous else 0
        self.previous = route
        if self.count == 5:
            self.count = 0
            return str(route).encode('ascii')
        return None
