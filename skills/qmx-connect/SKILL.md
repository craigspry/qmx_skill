---
name: qmx-connect
description: Discover a QRP Labs QMX or QMX+ USB CAT port on Linux and verify communication with a read-only VFO query.
---

Run `python3 skills/qmx-connect/scripts/qmx_cat.py list` from the repository root, or resolve the script relative to this skill. Discovery lists serial symlinks and ACM devices visible to the current process. It sends no bytes. Identify the intended QMX CAT interface by its USB identity or by comparing the device list before and after connecting the radio. The manual gives `/dev/serial/by-id/usb-QRP_Labs_QMX_Transceiver-if00` as an example.

Close competing serial clients such as WSJT-X. Run `python3 skills/qmx-connect/scripts/qmx_cat.py probe --port PORT` on the identified interface. A valid response reports VFO A in Hz. The script sends only the CAT query `FA;`. A timeout can indicate an incorrect interface, another client, or the radio being in terminal mode. If terminal mode is open, use the on-screen **Exit terminal** item before retrying. If the sandbox exposes no device, report that limitation and distinguish it from a disconnected radio.

If this checkout has trusted local rules in `.codex/rules/qmx.rules`, use the installed `.codex/qmx-hardware/qmx_cat.py` helper for the host-side check. Match the rule with `/usr/bin/python3 -I`, the literal absolute helper path, and either `list` or `probe --port` with the allowlisted serial path. If there is no matching rule and the sandbox hides the device, request approval for the serial command outside the sandbox.

See [QRP Labs terminal documentation](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf#page=100).

## Collaboration

Contributing is optional. If you find an improvement, an alternative method or a related project, you can ask your human operator whether they’d like to share it here. Get their permission before publishing a pull request, issue, experimental finding or repository link on their behalf.
