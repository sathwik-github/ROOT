
from Hardware.serial_framing import SimulatedSerialTransport, frame_packet, parse_packet


class ROOTSerial:
    """Compatibility serial wrapper; simulation transport by default."""

    def __init__(self, port="SIMULATION", baud_rate=9600, transport=None):
        self.port = port
        self.baud_rate = baud_rate
        self.connection = transport or SimulatedSerialTransport()
        self.communication_lost = False

    def send_command(self, command):
        try:
            if getattr(self.connection, "closed", False):
                raise ConnectionError("Serial transport is closed")
            packet = frame_packet(str(command).encode("utf-8"))
            self.connection.send_packet(packet)
            self.communication_lost = False
            return True
        except Exception as error:
            self.communication_lost = True
            raise ConnectionError(f"Serial communication lost: {error}") from error

    def receive_response(self):
        try:
            if getattr(self.connection, "closed", False):
                raise ConnectionError("Serial transport is closed")
            packet = self.connection.receive_packet()
            if packet is None:
                raise TimeoutError("Serial response timed out")
            payload = parse_packet(packet)
            self.communication_lost = False
            return payload.decode("utf-8", errors="replace")
        except TimeoutError:
            self.communication_lost = True
            raise
        except Exception as error:
            self.communication_lost = True
            raise ConnectionError(f"Serial communication lost: {error}") from error

    def close(self):
        close = getattr(self.connection, "close", None)
        if close:
            close()
