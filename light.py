import asyncio

# About 100 ms in total, ten periods of the 100 Hz flicker of mains powered lamps.
SAMPLE_COUNT = 50
SAMPLE_GAP_MS = 2


class Light:
    """Phototransistor to GND with a pull-up resistor on an ADC pin: more light, lower voltage.

    measure() returns {"light": 0..100}, a relative level without a unit. 0 is at or above
    dark_mv, 100 at or below bright_mv, linear in between (linear in the collector current).
    """

    # The ADC returns a value even with a dead board, so this is no proof for the watchdog.
    supervised = False

    def __init__(self, adc, dark_mv, bright_mv):
        self._adc = adc
        self._dark_uv = dark_mv * 1_000
        self._bright_uv = bright_mv * 1_000

    async def measure(self):
        total = 0
        for _ in range(SAMPLE_COUNT):
            total += self._adc.read_uv()
            await asyncio.sleep_ms(SAMPLE_GAP_MS)
        span = self._dark_uv - self._bright_uv
        level = round(100 * (self._dark_uv - total // SAMPLE_COUNT) / span)
        return {"light": max(0, min(100, level))}
