import digitalio
from keypad import Event
from kmk.scanners import Scanner


class CharlieplexScanner(Scanner):
    def __init__(self, pins, max_events=64):
        super().__init__()
        self.pins = pins
        self.num_pins = len(pins)
        # N pins support N * (N - 1) switches
        self.len = self.num_pins * (self.num_pins - 1)

        self.ios = []
        for p in pins:
            io = digitalio.DigitalInOut(p)
            io.direction = digitalio.Direction.INPUT
            io.pull = digitalio.Pull.UP
            self.ios.append(io)

        self.state = [False] * self.len
        self.events = []

    @property
    def key_count(self):
        return self.len

    def scan_for_changes(self):
        if self.events:
            return self.events.pop(0)

        idx = 0
        for out_idx, out_io in enumerate(self.ios):
            # Drive one pin LOW
            out_io.direction = digitalio.Direction.OUTPUT
            out_io.value = False

            # Read all other pins
            for in_idx, in_io in enumerate(self.ios):
                if out_idx == in_idx:
                    continue

                pressed = not in_io.value
                if pressed != self.state[idx]:
                    self.state[idx] = pressed
                    self.events.append(Event(idx, pressed))
                idx += 1

            # Return pin to high-impedance INPUT with pull-up
            out_io.direction = digitalio.Direction.INPUT
            out_io.pull = digitalio.Pull.UP

        if self.events:
            return self.events.pop(0)
        return None