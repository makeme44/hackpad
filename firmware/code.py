import os
import time
import rtc
import board
import busio
import displayio
from i2cdisplaybus import I2CDisplayBus
import terminalio
from adafruit_display_text import label
import adafruit_displayio_ssd1306
import microcontroller


from kmk.keys import KC
from kmk.modules.encoder import EncoderHandler
from kmk.modules.macros import Macros
from kmk.extensions import Extension
from kmk.extensions.media_keys import MediaKeys
from kmk.extensions.rgb import RGB
from kmk.kmk_keyboard import KMKKeyboard
from charlieplex import CharlieplexScanner



keyboard = KMKKeyboard()
keyboard.extensions.append(MediaKeys())
encoder_handler = EncoderHandler()
keyboard.modules.append(encoder_handler)
displayio.release_displays()

rtc.RTC().datetime = time.struct_time((2026, 12, 8, 22, 48, 0, 0, 342, -1))


class ClockDisplay(Extension):
    def __init__(self, display, font, scale=2):
        super().__init__()
        self.display = display
        self.group = displayio.Group()
        self.time_label = label.Label(
            font,
            text="00:00",
            color=0xFFFFFF,
            scale=scale,
            x=32,
            y=16,
        )
        self.group.append(self.time_label)
        self.display.root_group = self.group
        self._last_minute = -1

    def _update_clock(self):
        now = time.localtime()
        if now.tm_min != self._last_minute:
            self._last_minute = now.tm_min
            self.time_label.text = f"{now.tm_hour:02d}:{now.tm_min:02d}"

    def on_runtime_enable(self, sandbox):
        self._update_clock()

    def during_bootup(self, sandbox):
        self._update_clock()

    def before_matrix_scan(self, sandbox):
        self._update_clock()

    def after_matrix_scan(self, sandbox):
        pass

    def before_hid_send(self, sandbox):
        pass

    def after_hid_send(self, sandbox):
        pass

    def on_runtime_disable(self, sandbox):
        pass
i2c = busio.I2C(board.SCL, board.SDA)
display_bus = I2CDisplayBus(i2c, device_address=0x3C)
display = adafruit_displayio_ssd1306.SSD1306(display_bus, width=128, height=32)
display.rotation=180
clock_display = ClockDisplay(display, terminalio.FONT, scale=2)
keyboard.extensions.append(clock_display)

encoder_handler.pins = ((board.D7, board.D8, None),
                        (board.D9, board.D10, None))

encoder_handler.map = [((KC.VOLD, KC.VOLU),
                        (KC.LCTL(KC.PMNS), KC.LCTL(KC.PPLS)),)]
charlie_pins = [
    board.D0,
    board.D1,
    board.D2,
    board.D3,
    board.D6,
]

keyboard.matrix = CharlieplexScanner(charlie_pins)

# Keymap for 20 keys
keyboard.keymap = [
    [
        KC.N4, KC.N1, KC.COMMA, KC.N4,
        KC.N7, KC.N2, KC.N0, KC.N8,
        KC.N8, KC.N5, KC.ENT,  KC.ESC,
        KC.N9,  KC.N6,  KC.N3,  KC.LCTL(KC.S),
        KC.PSLS, KC.PAST, KC.PMNS, KC.PPLS,
    ]
]

if __name__ == '__main__':
    keyboard.go()