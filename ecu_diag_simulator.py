# ecu_diagnostic_simulator.py
import can
from uds_services import UDSServiceHandler
from utils import setup_logger
import time

logger = setup_logger()


class VirtualECU:
    def __init__(self, channel="vcan0"):
        # CAN bus interface
        self.bus = can.interface.Bus(channel=channel, interface="virtual")
        # UDS service handler from Stage 3
        self.uds = UDSServiceHandler()
        # Programming session state
        self.programming_unlocked = False

        # new addded
        self.flash_buffer = bytearray()
        self.expected_min_size = 6  # for demo: expect 6 bytes total

    def start(self):
        print("Virtual Diagnostic ECU + Programming started...")
        logger.info("Virtual ECU started")

        for msg in self.bus:
            data = list(msg.data)
            logger.info(f"ECU RX: {msg}")
            print("ECU RX:", msg)

            # First, handle standard UDS requests (Session, Security, VIN, Faults)
            response = self.uds.handle_request(data)

            # Programming request handling
            # if response is None:
            #     # Check if it's a programming session request
            #     if data[0] == 0x34:  # 0x34 = Request Download (UDS service)
            #         if self.uds.session >= 0x03 and self.uds.security_unlocked:
            #             self.programming_unlocked = True
            #             response = [0x74] + data[1:]  # Positive response
            #         else:
            #             response = [0x7F, 0x34, 0x22]  # Security/access denied

            #     # Check if it is a Transfer Data request (programming block)
            #     elif data[0] == 0x36:  # 0x36 = Transfer Data
            #         if self.programming_unlocked:
            #             # Accept block and ACK
            #             response = [0x76] + data[1:]
            #         else:
            #             response = [0x7F, 0x36, 0x22]  # Not allowed

            #     # Request Transfer Exit
            #     elif data[0] == 0x37:  # 0x37 = Transfer Exit
            #         if self.programming_unlocked:
            #             response = [0x77]  # Positive confirmation
            #             self.programming_unlocked = False  # End programming
            #         else:
            #             response = [0x7F, 0x37, 0x22]

            # new added block
            if response is None:
                # 0x34 = Request Download
                if data[0] == 0x34:
                    if self.uds.session >= 0x03 and self.uds.security_unlocked:
                        self.programming_unlocked = True
                        self.flash_buffer = bytearray()
                        logger.info("Programming session started")
                        response = [0x74]  # Positive response
                    else:
                        response = [0x7F, 0x34, 0x22]  # Conditions not correct

                # 0x36 = Transfer Data (programming block)
                elif data[0] == 0x36:
                    if self.programming_unlocked:
                        block_number = data[1]
                        payload = data[2:]

                        self.flash_buffer.extend(payload)
                        logger.info(f"Block {block_number} accepted, +{len(payload)} bytes")
                        response = [0x76, block_number]

                        # ------ Temporarily Removed block starts --------
                        # # ---- FAILURE INJECTION EXAMPLE ----
                        # # If block_number == 2, simulate block failure
                        # if block_number == 2:
                        #     logger.info(
                        #         f"Block {block_number} rejected (simulated failure)"
                        #     )
                        #     response = [
                        #         0x7F,
                        #         0x36,
                        #         0x72,
                        #     ]  # 0x72 = General programming failure
                        # else:
                        #     # Normal behavior: accept block
                        #     self.flash_buffer.extend(payload)
                        #     logger.info(
                        #         f"Block {block_number} accepted, +{len(payload)} bytes"
                        #     )
                        #     response = [0x76, block_number]
                        # # ---- END FAILURE INJECTION ----
                        # ------ Temporarily Removed block emds ---------

                    else:
                        response = [0x7F, 0x36, 0x22]

                # 0x37 = Request Transfer Exit
                elif data[0] == 0x37:
                    if self.programming_unlocked:
                        total_size = len(self.flash_buffer)
                        checksum = sum(self.flash_buffer) & 0xFF

                        # ---- VALIDATION RULES ----
                        if total_size < self.expected_min_size:
                            logger.info(
                                f"Programming failed: size {total_size} < expected {self.expected_min_size}"
                            )
                            print(
                                f"Programming FAILED: size {total_size} < expected {self.expected_min_size}"
                            )
                            response = [
                                0x7F,
                                0x37,
                                0x72,
                            ]  # 0x72 = General programming failure
                        else:
                            logger.info(
                                f"Programming complete, checksum=0x{checksum:02X}, size={total_size} bytes"
                            )
                            print(
                                f"Programming complete, checksum=0x{checksum:02X}, size={total_size} bytes"
                            )
                            response = [0x77, checksum]  # Success + checksum
                        # ---- END VALIDATION ----

                        self.programming_unlocked = False
                        self.flash_buffer = bytearray()
                    else:
                        response = [0x7F, 0x37, 0x22]

            # Send response if available
            if response:
                tx_msg = can.Message(
                    arbitration_id=0x7E8, data=response, is_extended_id=False
                )
                self.bus.send(tx_msg)
                logger.info(f"ECU TX: {tx_msg}")
                print("ECU TX:", tx_msg)
