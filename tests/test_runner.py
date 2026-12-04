import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import threading
import time

from ecu_diag_simulator import VirtualECU
from diag_tester import DiagnosticTester
from test_cases import TEST_CASES


def is_positive_response(response, sid):
    """Generic UDS positive response check: 0x40 + SID."""
    if response is None:
        return False
    data = response.data
    if len(data) == 0:
        return False
    return data[0] == (0x40 + sid)

def is_expected_nrc(response, sid, nrc):
    if response is None:
        return False
    data = response.data
    return len(data) == 3 and data[0] == 0x7F and data[1] == sid and data[2] == nrc

def run_tests():
    tester = DiagnosticTester()
    results = []

    for tc in TEST_CASES:
        action_name = tc["action"]
        action = getattr(tester, action_name)
        resp = action(**tc["kwargs"])

        ok = False
        if tc["expect"]["kind"] == "positive":
            ok = is_positive_response(resp, tc["expect"]["sid"])
        elif tc["expect"]["kind"] == "nrc":
            ok = is_expected_nrc(resp, tc["expect"]["sid"], tc["expect"]["nrc"])

        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {tc['name']}")
        results.append((tc["name"], status))

    print("\n=== TEST SUMMARY ===")
    for name, status in results:
        print(f"{status}: {name}")


if __name__ == "__main__":
    ecu = VirtualECU()
    ecu_thread = threading.Thread(target=ecu.start, daemon=True)
    ecu_thread.start()

    time.sleep(1)  # give ECU time to start

    run_tests()
