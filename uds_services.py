# uds_services.py

import random

class UDSServiceHandler:
    def __init__(self):
        self.session = 0x01
        self.security_unlocked = False
        self.seed = None
        self.vin = "AUTODIAG123456789"
        self.dtcs = ["P0100", "P0200"]

    def handle_request(self, data):
        service_id = data[0]

        # -------------------------------
        # 0x10 Diagnostic Session Control
        # -------------------------------
        if service_id == 0x10:
            sub_function = data[1]
            self.session = sub_function
            return [0x50, sub_function]

        # -------------------------------
        # 0x11 ECU Reset
        # -------------------------------
        if service_id == 0x11:
            reset_type = data[1]
            return [0x51, reset_type]

        # -------------------------------
        # 0x22 Read Data By Identifier (VIN)
        # -------------------------------
        if service_id == 0x22:
            did_high = data[1]
            did_low = data[2]

            if did_high == 0xF1 and did_low == 0x90:
                vin_bytes = [ord(c) for c in self.vin]
                return [0x62, 0xF1, 0x90] + vin_bytes

        # -------------------------------
        # 0x19 Read DTC Information
        # -------------------------------
        if service_id == 0x19:
            sub_function = data[1]
            if sub_function == 0x02:
                dtc_bytes = []
                for dtc in self.dtcs:
                    dtc_bytes += [ord(c) for c in dtc]
                return [0x59, sub_function] + dtc_bytes

        # -------------------------------
        # 0x27 Security Access
        # -------------------------------
        if service_id == 0x27:
            sub_function = data[1]

            # Request Seed
            if sub_function == 0x01:
                self.seed = random.randint(1, 255)
                return [0x67, 0x01, self.seed]

            # Send Key
            if sub_function == 0x02:
                if len(data) < 3:
                    return [0x7F, 0x27, 0x13]  # incorrect message length

                key = data[2]
                expected_key = (self.seed + 1) & 0xFF  # demo algo: seed + 1

                if key == expected_key:
                    self.security_unlocked = True
                    return [0x67, 0x02]  # positive response
                else:
                    return [0x7F, 0x27, 0x35]  # Invalid key

        # -------------------------------
        # Let ECU handle programming services
        # (0x34 RequestDownload, 0x36 TransferData, 0x37 TransferExit)
        # -------------------------------
        if service_id in (0x34, 0x36, 0x37):
            return None

        # -------------------------------
        # Unsupported Service
        # -------------------------------
        return [0x7F, service_id, 0x11]
