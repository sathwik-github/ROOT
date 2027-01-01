import struct
import time
import math


START_MARKER = b"\xAA\x55"


def crc16_ccitt(data):
    crc = 0xFFFF
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def frame_packet(payload):
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    if len(payload) > 255:
        raise ValueError("payload exceeds serial framing limit")
    body = bytes((len(payload),)) + payload
    checksum = crc16_ccitt(body)
    return START_MARKER + body + struct.pack(">H", checksum)


def parse_packet(packet):
    if not isinstance(packet, (bytes, bytearray)):
        raise TypeError("packet must be bytes")
    packet = bytes(packet)
    if len(packet) < 5 or packet[:2] != START_MARKER:
        raise ValueError("invalid serial start marker")
    length = packet[2]
    expected_length = 3 + length + 2
    if len(packet) != expected_length:
        raise ValueError("invalid serial packet length")
    body = packet[2:3 + length]
    payload = packet[3:3 + length]
    received_crc = struct.unpack(">H", packet[3 + length:expected_length])[0]
    if crc16_ccitt(body) != received_crc:
        raise ValueError("serial checksum mismatch")
    return payload


class SimulatedSerialTransport:
    """Bounded in-memory transport with explicit simulation status."""

    def __init__(self, timeout_seconds=1.0):
        if isinstance(timeout_seconds, bool) or not isinstance(timeout_seconds, (int, float)):
            raise ValueError("timeout_seconds must be numeric")
        if not math.isfinite(float(timeout_seconds)) or timeout_seconds < 0:
            raise ValueError("timeout_seconds must be non-negative and finite")
        self.timeout_seconds = timeout_seconds
        self.sent = []
        self.responses = []
        self.connected = True
        self.closed = False

    def send_packet(self, packet):
        if self.closed:
            raise ConnectionError("simulated serial transport is closed")
        self.sent.append(packet)

    def receive_packet(self):
        if self.closed:
            raise ConnectionError("simulated serial transport is closed")
        if not self.responses:
            time.sleep(min(0.001, self.timeout_seconds))
            return None
        return self.responses.pop(0)

    def close(self):
        self.closed = True
