#!/usr/bin/env python3
"""Does a film flash? The limits of WCAG 2.2, 2.3.1: at most three flashes in any second in a quarter of any ten degree field.

    from check_flash import Watch;  watch = Watch(30);  watch.see(frame) for each frame;  watch.faults

A flash is a pair of opposing changes. For light: of a tenth of full relative luminance or more, where the darker side is
under .8. For red: a change of more than 20 in (R - G - B) * 320 where one side is saturated red (R / (R + G + B) >= .8).
The field is 341 x 256 of 1024 x 768, a third of the picture each way, so a quarter of it is a thirty-sixth of the picture.
"""
import numpy as np

COLUMNS, ROWS = 48, 27          # small fields; a field of ten degrees is 16 x 9 of them
WIDE, HIGH = COLUMNS // 3, ROWS // 3
MOST = 3


def small(frame):
    """The mean linear colour of each small field of an 8 bit RGB picture."""
    h, w = frame.shape[0] // ROWS, frame.shape[1] // COLUMNS
    if not h or not w:
        raise ValueError(f"a picture of at least {COLUMNS} x {ROWS} is needed")
    v = frame[: h * ROWS, : w * COLUMNS, :3].astype(np.float32) / 255
    v = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    return v.reshape(ROWS, h, COLUMNS, w, 3).mean(axis=(1, 3))


class Turns:
    """Counts, for each small field, the changes that go against the one before them."""

    def __init__(self, step, counts):
        self.step, self.counts = step, counts

    def see(self, value, saturated):
        if not hasattr(self, "low"):
            self.low = self.high = value.copy()
            self.red_low = self.red_high = saturated.copy()
            self.way = np.zeros(value.shape, np.int8)
        lower, higher = value < self.low, value > self.high
        self.low, self.high = np.minimum(self.low, value), np.maximum(self.high, value)
        self.red_low, self.red_high = np.where(lower, saturated, self.red_low), np.where(higher, saturated, self.red_high)
        up = (self.way <= 0) & (value - self.low >= self.step) & self.counts(self.low, self.red_low | saturated)
        down = (self.way >= 0) & (self.high - value >= self.step) & self.counts(value, self.red_high | saturated) & ~up
        turned = (up & (self.way < 0)) | (down & (self.way > 0)) | ((up | down) & (self.way == 0))
        self.way = np.where(up, 1, np.where(down, -1, self.way)).astype(np.int8)
        for turn in (up, down):      # the next change is measured from here
            self.low, self.high = np.where(turn, value, self.low), np.where(turn, value, self.high)
            self.red_low, self.red_high = np.where(turn, saturated, self.red_low), np.where(turn, saturated, self.red_high)
        return turned


class Watch:
    def __init__(self, rate):
        self.rate, self.number, self.faults, self.worst = rate, 0, [], {"light": 0, "red": 0}
        self.kinds = {"light": Turns(.1, lambda dark, red: dark < .8), "red": Turns(20 / 320, lambda dark, red: red)}
        self.recent = {kind: [] for kind in self.kinds}

    def see(self, frame):
        v = small(np.asarray(frame))
        whole = v.sum(axis=2)
        saturated = (whole > 0) & (v[..., 0] >= .8 * whole)
        values = {"light": v @ np.array([.2126, .7152, .0722], np.float32), "red": np.maximum(v[..., 0] - v[..., 1] - v[..., 2], 0)}
        for kind, turns in self.kinds.items():
            last = self.recent[kind]
            last.append(turns.see(values[kind], saturated))
            del last[: -self.rate]
            flashes = np.sum(last, axis=0) // 2
            for count in range(MOST + 1, 0, -1):
                field = np.pad(flashes >= count, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
                inside = field[HIGH:, WIDE:] - field[:-HIGH, WIDE:] - field[HIGH:, :-WIDE] + field[:-HIGH, :-WIDE]
                if inside.max() * 4 >= WIDE * HIGH:
                    self.worst[kind] = max(self.worst[kind], count)
                    if count > MOST:
                        self.faults.append(f"{kind}: more than {MOST} flashes in the second to {self.number / self.rate:.2f} s")
                    break
        self.number += 1
