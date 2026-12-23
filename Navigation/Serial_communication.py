
import serial
import time


class ROOTSerial:

    def __init__(self, port, baud_rate=9600):

        self.connection = serial.Serial(
            port=port,
            baudrate=baud_rate,
            timeout=2
        )

        # Arduino Uno resets when serial opens.
        time.sleep(2)

    def send_command(self, command):

        self.connection.write(
            (command + "\n").encode("utf-8")
        )

    def receive_response(self):

        response = self.connection.readline()

        return response.decode(
            "utf-8",
            errors="replace"
        ).strip()

    def close(self):

        if self.connection.is_open:
            self.connection.close()
