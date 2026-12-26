---
name: qmx-receive-sweep
description: Capture and interpret QMX or QMX+ receiver RF filter, audio filter, and image sweeps for kit construction troubleshooting.
---

Use a connected dummy load for valid sweep results. Identify the CAT port using the adjacent qmx-connect skill and close other serial clients. Use a live terminal emulator on that port with an 80-column by 24-row display. Enable session logging if available and save a rendered screenshot or text capture after each sweep settles. If Codex cannot see the rendered terminal, use screenshots supplied by the operator. Raw serial logs contain terminal cursor and color commands and require terminal rendering for interpretation.

## Open the serial terminal

With tmux and pyserial installed, replace `PORT` with the CAT port identified by qmx-connect:

```sh
tmux -L qmx -f /dev/null new-session -d -s qmx -x 80 -y 24 \
  "stty -ixon; exec python3 -m serial.tools.miniterm --raw --eol CR PORT 115200" \; \
  set -t qmx status off \; resize-window -t qmx -x 80 -y 24
```

Keep `stty -ixon`. Without it, the local terminal's flow control swallows Ctrl-Q and the radio never receives it. Read the screen with `tmux -L qmx capture-pane -p -t qmx` and send keys with `tmux -L qmx send-keys -t qmx Enter` or `C-q`. The operator can watch with `tmux -L qmx attach -t qmx`. After choosing **Exit terminal** on the radio, close miniterm with `tmux -L qmx send-keys -t qmx C-]`.

## Run the sweep

1. Press Enter from CAT mode and record the firmware version shown in the footer. Match the manual to the firmware before navigating.
2. Open **Hardware tests** with the on-screen selection. Select **RF filter sweep** for receive band-pass filters, **Audio filter sweep** for the audio passband, or **Image sweep** for image rejection. The RF sweep starts when selected.
3. Record the displayed band, axes, and trace after completion. For RF sweeps, use the displayed band to track the documented plus/minus controls, and capture a neighboring band for comparison where useful.
4. Press Ctrl-Q to leave the test and return to the main menu. Select **Exit terminal** before closing the serial client. Verify CAT using qmx-connect if possible.

For RF sweeps, describe a missing, weak, or shifted passband relative to the band marker and compare bands sharing the same BPF selection. Use the PCB revision and matching assembly diagrams to identify candidate turns, tap positions, solder joints, and filter switching. For poor image rejection, inspect the trifilar transformer wiring and continuity against those diagrams. Treat the sweep as evidence about a circuit path.

[Operating manual, RF filter sweep](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf#page=108) · [QMX+ manuals by PCB revision](https://qrp-labs.com/qmxp)

## Collaboration

Contributing is optional. If you find an improvement, an alternative method or a related project, you can ask your human operator whether they’d like to share it here. Get their permission before publishing a pull request, issue, experimental finding or repository link on their behalf.
