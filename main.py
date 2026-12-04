# main.py
from ecu_diag_simulator import VirtualECU
from diag_tester import DiagnosticTester
import threading
import time

ecu = VirtualECU()
tester = DiagnosticTester()

ecu_thread = threading.Thread(target=ecu.start, daemon=True)
ecu_thread.start()

time.sleep(1)  # Give ECU time to start

tester_thread = threading.Thread(target=lambda: (
    tester.send_session_request(),
    tester.request_security_access(),
    tester.send_programming_request(),
    tester.transfer_data_block(1),
    tester.transfer_data_block(2),
    tester.transfer_exit()
))
tester_thread.start()

tester_thread.join()
