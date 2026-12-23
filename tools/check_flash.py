#!/usr/bin/env python3
"""Does a film flash? The limits of WCAG 2.2, 2.3.1: at most three flashes in any second in a quarter of any ten degree field.

    from check_flash import Watch;  watch = Watch(30);  watch.see(frame) for each frame;  watch.faults

A flash is a pair of opposing changes. For light: of a tenth of full relative luminance or more, where the darker side is
under .8. For red: a change of more than 20 in (R - G - B) * 320 where one side is saturated red (R / (R + G + B) >= .8).
The field is 341 x 256 of 1024 x 768, a third of the picture each way. Every pixel is followed by itself and the flashing
ones in a field are counted together, so stripes and dots that flash are not hidden by the dark between them.
"""
import numpy as np

MOST = 3
LINEAR = np.array([v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in np.arange(256) / 255], np.float32)


class Turns:
    """Counts, for each pixel, the changes that go against the one before them."""

    def __init__(self, step, counts):
        self.step, self.counts, self.way = step, counts, None

    def see(self, value, saturated):
        if self.way is None:
            self.low, self.high, self.way = value.copy(), value.copy(), np.zeros(value.shape, np.int8)
            self.red_low, self.red_high = saturated.copy(), saturated.copy()
        lower, higher = value < self.low, value > self.high
        self.low, self.high = np.minimum(self.low, value), np.maximum(self.high, value)
        self.red_low, self.red_high = np.where(lower, saturated, self.red_low), np.where(higher, saturated, self.red_high)
        up = (self.way <= 0) & (value - self.low >= self.step) & self.counts(self.low, self.red_low | saturated)
        down = (self.way >= 0) & (self.high - value >= self.step) & self.counts(value, self.red_high | saturated) & ~up
        turned = up | down
        self.way = np.where(up, 1, np.where(down, -1, self.way)).astype(np.int8)
        self.low, self.high = np.where(turned, value, self.low), np.where(turned, value, self.high)
        self.red_low, self.red_high = np.where(turned, saturated, self.red_low), np.where(turned, saturated, self.red_high)
        return turned


class Watch:
    def __init__(self, rate):
        self.rate, self.number, self.faults, self.worst = rate, 0, [], {"light": 0, "red": 0}
        self.kinds = {"light": Turns(.1, lambda dark, red: dark < .8), "red": Turns(20 / 320, lambda dark, red: red)}
        self.recent, self.turned = {kind: [] for kind in self.kinds}, {}

    def see(self, frame):
        r, g, b = (LINEAR[np.asarray(frame)[..., i]] for i in range(3))
        saturated = (r > 0) & (r >= .8 * (r + g + b))
        high, wide = (max(1, -(-size // 3)) for size in r.shape)
        for kind, value in (("light", .2126 * r + .7152 * g + .0722 * b), ("red", np.maximum(r - g - b, 0))):
            last = self.recent[kind]
            last.append(self.kinds[kind].see(value, saturated))
            self.turned[kind] = self.turned.get(kind, np.zeros(value.shape, np.int16)) + last[-1]
            if len(last) > self.rate:
                self.turned[kind] -= last.pop(0)
            for count in range(self.worst[kind] + 1 if self.worst[kind] <= MOST else MOST + 1, MOST + 2):
                flashing = self.turned[kind] >= 2 * count
                if flashing.sum() * 4 < high * wide:
                    break
                field = np.pad(flashing, ((1, 0), (1, 0))).cumsum(0, dtype=np.int32).cumsum(1, dtype=np.int32)
                if (field[high:, wide:] - field[:-high, wide:] - field[high:, :-wide] + field[:-high, :-wide]).max() * 4 < high * wide:
                    break
                self.worst[kind] = count
                if count > MOST:
                    self.faults.append(f"{kind}: more than {MOST} flashes in the second to {self.number / self.rate:.2f} s")
        self.number += 1
