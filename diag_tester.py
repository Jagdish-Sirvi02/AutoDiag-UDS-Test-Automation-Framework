# diagnostic_tester.py
import can
from utils import setup_logger
import time

logger = setup_logger()


class DiagnosticTester:
    def __init__(self, channel="vcan0"):
        self.bus = can.interface.Bus(channel=channel, interface="virtual")

    def send_session_request(self, session_type=0x03):
        """Start extended diagnostic session."""
        msg = can.Message(
            arbitration_id=0x7DF,
            data=[0x10, session_type],
            is_extended_id=False,
        )
        return self._send_and_receive(msg, "Session Request")

    def request_security_access(self):
        """Request security access using proper seed/key logic."""
        # 1) Request Seed
        seed_request = can.Message(
            arbitration_id=0x7DF,
            data=[0x27, 0x01],
            is_extended_id=False
        )
        response = self._send_and_receive(seed_request, "Seed Request")

        if response is None or len(response.data) < 3 or response.data[0] != 0x67 or response.data[1] != 0x01:
            print("Seed request failed, cannot continue security access.")
            return response

        seed = response.data[2]
        expected_key = (seed + 1) & 0xFF

        # 2) Send Key
        key_msg = can.Message(
            arbitration_id=0x7DF,
            data=[0x27, 0x02, expected_key],
            is_extended_id=False
        )
        return self._send_and_receive(key_msg, "Key Response")

    def send_programming_request(self):
        """Send Request Download to ECU for flash/programming."""
        request_download = can.Message(
            arbitration_id=0x7DF,
            data=[0x34, 0x00, 0x00],
            is_extended_id=False,
        )
        return self._send_and_receive(request_download, "Request Download")

    def transfer_data_block(self, block_number=1, data_bytes=None):
        """Send Transfer Data block to ECU."""
        if data_bytes is None:
            data_bytes = [0x01, 0x02, 0x03]
        transfer = can.Message(
            arbitration_id=0x7DF,
            data=[0x36, block_number] + data_bytes,
            is_extended_id=False,
        )
        return self._send_and_receive(transfer, f"Transfer Data Block {block_number}")

    def transfer_exit(self):
        """Send Transfer Exit to end programming session."""
        exit_msg = can.Message(arbitration_id=0x7DF, data=[0x37], is_extended_id=False)
        return self._send_and_receive(exit_msg, "Transfer Exit")

    def _send_and_receive(self, msg, description=""):
        print(f"Tester TX ({description}):", msg)
        logger.info(f"Tester TX ({description}): {msg}")
        self.bus.send(msg)

        response = self.bus.recv(timeout=2)
        print(f"Tester RX ({description}):", response)
        logger.info(f"Tester RX ({description}): {response}")

        if response and response.data[0] == 0x7F:
            print(f"❌ Negative Response: service=0x{response.data[1]:02X}, NRC=0x{response.data[2]:02X}")

        time.sleep(0.5)
        return response

    # new method for opening firmware.bin
    def program_firmware_from_file(
        self, filepath="programming_blocks/firmware.bin", block_size=4
    ):
        """Read firmware from file and send it in multiple Transfer Data blocks."""
        try:
            with open(filepath, "rb") as f:
                block_number = 1
                while True:
                    chunk = f.read(block_size)
                    if not chunk:
                        break
                    data_bytes = list(chunk)
                    self.transfer_data_block(
                        block_number=block_number, data_bytes=data_bytes
                    )
                    block_number += 1
        except FileNotFoundError:
            print(f"Firmware file not found: {filepath}")
            return


# if __name__ == "__main__":
#     tester = DiagnosticTester()
#     tester.send_session_request()
#     tester.request_security_access()
#     tester.send_programming_request()
#     tester.transfer_data_block(block_number=1)
#     tester.transfer_data_block(block_number=2)
#     tester.transfer_exit()

if __name__ == "__main__":
    tester = DiagnosticTester()
    tester.send_session_request()  # 0x10 03
    tester.request_security_access()  # 0x27 (seed/key)
    tester.send_programming_request()  # 0x34
    tester.program_firmware_from_file()  # multiple 0x36 blocks
    tester.transfer_exit()  # 0x37
