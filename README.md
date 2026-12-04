# AutoDiag – UDS Test Automation Framework
## Project Introduction

The project implements automated validation of diagnostic and programming workflows over CAN, including positive and negative test cases with PASS/FAIL reporting. Designed to mimic OEM‑style ECU testing tools (e.g., CANoe / ECU‑TEST), demonstrating strong skills in automotive diagnostics, test automation, protocol validation, and system‑level thinking.

This project focuses on **testing and validating that ECU behavior**, exactly as done by automotive OEMs and Tier‑1 suppliers.

The framework simulates a **Tester ↔ ECU interaction over CAN**, executes structured test cases sequentially, validates responses, and reports PASS / FAIL results.

This project represents the **role of an Automotive Test Automation / ECU Tools Engineer**.

---

## Project Purpose

The goal of this project is to:

* Validate UDS diagnostic and programming services
* Automate ECU test execution using Python
* Verify correct ECU behavior using **expected responses and NRCs**
* Demonstrate OEM‑style testing logic without physical hardware

---

## Technology Stack

* **Language:** Python
* **Automotive Protocols:** CAN, UDS (ISO 14229)
* **Libraries:**

  * python‑can (virtual CAN bus)
  * threading, logging, time
* **Environment:** Software‑only (no hardware required)

---

## Project Architecture

Tester (Python Test Framework)
→ Virtual CAN Bus (python‑can)
→ Virtual ECU (UDS + Programming Logic)
→ Response Validation (PASS / FAIL)

The ECU state persists across test cases, just like a real ECU session.

---

## Folder Structure

### Core ECU & Support Layer

* `ecu_diag_simulator.py`
  Virtual ECU implementation containing UDS diagnostics and programming state machine logic.

* `diag_tester.py`
  Tester-side API used to send UDS requests over CAN and receive ECU responses. All high-level UDS actions return responses to support automation.

* `uds_services.py`
  Central definition of UDS service IDs, response codes, and protocol-related constants. Acts as a single source of truth for UDS services used by ECU and tester.

* `utils.py`
  Shared utility functions such as checksum calculation, byte/hex helpers, logging helpers, and small reusable support logic.

* `main.py`
  Legacy manual execution script from the original AutoDiag project. Demonstrates a full diagnostic and programming flow without the automated test framework. Kept for reference and manual experimentation.

### Test Automation Layer (this project)

* `tests/`

  * `test_cases.py`
    Structured, data-driven definitions of ECU test cases with expected outcomes.

  * `test_runner.py`
    Central test execution engine that runs all test cases sequentially, validates ECU responses, and reports PASS / FAIL results.

### Runtime Artifacts (not committed to Git)

* `logs/`
  Generated CAN / UDS logs for debugging and traceability during test execution.

---

## How to Run the Project

1. Install dependencies:

```bash
pip install python-can
```

2. Run the test framework from project root:

```bash
python tests/test_runner.py
```

3. Observe terminal output:

* Individual test PASS / FAIL
* Final test summary

---

## UDS Services Used (Hex Codes Explained)

### Diagnostic Session Control (0x10)

* Request: `10 03` → Extended Diagnostic Session
* Positive Response: `50 03`

### Security Access (0x27)

* Seed Request: `27 01`
* Seed Response: `67 01 <seed>`
* Key Send: `27 02 <key>`
* Key Accepted: `67 02`

### Request Download (0x34)

* Request: `34`
* Positive Response: `74`

### Transfer Data (0x36)

* Request: `36 <block_number> <data>`
* Positive Response: `76 <block_number>`

### Transfer Exit (0x37)

* Request: `37`
* Positive Response: `77 <checksum>`

---

## Negative Response Codes (NRCs Used)

* `7F` → Negative Response Identifier
* `22` → Conditions Not Correct
* `72` → General Programming Failure

These NRCs are **intentionally tested and validated**.

---

## Implemented Test Scenarios

### 1. Extended Diagnostic Session

* Enters extended diagnostic mode
* Validates positive response

### 2. Security Access (Seed / Key)

* Requests seed
* Calculates key
* Unlocks ECU programming access

### 3. Request Download

* Switches ECU into programming mode

### 4. Transfer Data (Positive)

* Sends valid data block
* ECU accepts and stores data

### 5. Transfer Exit (Positive)

* Finalizes programming
* ECU validates size & checksum

### 6. Transfer Exit (Negative – No Active Programming)

* Sends Transfer Exit outside programming session
* ECU correctly responds with NRC `0x22`

---

## Test Execution Model

* Tests run **sequentially** in defined order
* ECU state is preserved across tests
* Each test has:

  * Action
  * Input parameters
  * Expected response (positive or NRC)

PASS means **expected behavior occurred**, even for negative responses.

---

## Key Engineering Concepts Demonstrated

* Automotive diagnostics (UDS)
* ECU programming workflow
* Test automation architecture
* Positive & negative testing
* State‑based validation
* CAN communication
* OEM‑style validation logic

---

## Final Note

This project is intentionally software‑only and hardware‑independent. The same framework can later be connected to real ECUs or CAN hardware without architectural changes.
