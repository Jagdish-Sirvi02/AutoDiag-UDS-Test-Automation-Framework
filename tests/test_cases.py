TEST_CASES = [
    {
        "name": "Extended Diagnostic Session",
        "action": "send_session_request",
        "kwargs": {"session_type": 0x03},
        "expect": {"kind": "positive", "sid": 0x10},
    },
    {
        "name": "Security Access (Seed/Key)",
        "action": "request_security_access",
        "kwargs": {},
        "expect": {"kind": "positive", "sid": 0x27},
    },
    {
        "name": "Request Download",
        "action": "send_programming_request",
        "kwargs": {},
        "expect": {"kind": "positive", "sid": 0x34},
    },
    {
        "name": "Transfer Data + Transfer Exit (Positive)",
        "action": "transfer_data_block",
        "kwargs": {"block_number": 1, "data_bytes": [0xAA, 0xBB, 0xCC, 0xDD, 0xEE, 0xFF]},
        "expect": {"kind": "positive", "sid": 0x36},
    },
    {
        "name": "Transfer Exit – After Data (Positive)",
        "action": "transfer_exit",
        "kwargs": {},
        "expect": {"kind": "positive", "sid": 0x37},
    },
    {
        "name": "Transfer Exit – No Active Programming (Negative)",
        "action": "transfer_exit",
        "kwargs": {},
        "expect": {"kind": "nrc", "sid": 0x37, "nrc": 0x22},
    },
]
