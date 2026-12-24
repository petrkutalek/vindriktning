import struct

# BTHome v2 (https://bthome.io/format/), unencrypted, legacy advertisement.
# LE General Discoverable, BR/EDR not supported
FLAGS = b"\x02\x01\x06"
# 0xFCD2, little-endian
UUID = b"\xd2\xfc"
# version 2, no encryption, not trigger based
DEVICE_INFO = 0x40

ID_PACKET = 0x00
# sint16, 0.01 degC
ID_TEMPERATURE = 0x02
# uint24, 0.01 hPa
ID_PRESSURE = 0x04
# uint16, ug/m3
ID_PM25 = 0x0D
# uint8, 1 %
ID_HUMIDITY = 0x2E
# uint8, no unit (light level)
ID_LIGHT_LEVEL = 0x64


def encode(packet_id, temperature=None, humidity=None, pressure=None, pm25=None, light=None):
    """Return the advertising payload for the given measurements.

    temperature in degC, humidity in % (whole percent), pressure in hPa, pm25 in ug/m3 (int),
    light as a level 0..255 (int).
    A value of None is left out. Objects are written in ascending object ID
    order, as the BTHome format requires. The payload is at most 24 bytes,
    well under the 31 byte legacy advertising limit.
    """
    data = bytearray((ID_PACKET, packet_id & 0xFF))
    if temperature is not None:
        data += struct.pack("<Bh", ID_TEMPERATURE, round(temperature * 100))
    if pressure is not None:
        # uint24
        data += struct.pack("<BI", ID_PRESSURE, round(pressure * 100))[:4]
    if pm25 is not None:
        data += struct.pack("<BH", ID_PM25, pm25)
    if humidity is not None:
        data += struct.pack("<BB", ID_HUMIDITY, round(humidity))
    if light is not None:
        data += struct.pack("<BB", ID_LIGHT_LEVEL, light)
    service = UUID + bytes((DEVICE_INFO,)) + data
    # AD type 0x16: Service Data, 16-bit UUID.
    return FLAGS + bytes((len(service) + 1, 0x16)) + service
