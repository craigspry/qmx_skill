---
name: qmx-transmit-sweep
description: Run QMX or QMX+ transmit bench tests into a dummy load, including LPF and SWR sweeps with PNG plots, Diagnostics power measurements, and SDR recordings of SSB microphone audio.
---

Confirm the radio output is connected to a 50-ohm dummy load rated for the test frequencies and power. Establish which test and bands the user authorized.

## Open the serial terminal

With tmux and pyserial installed, replace `PORT` with the CAT port identified by qmx-connect:

```sh
tmux -L qmx -f /dev/null new-session -d -s qmx -x 80 -y 24 \
  "stty -ixon; exec python3 -m serial.tools.miniterm --raw --eol CR PORT 115200" \; \
  set -t qmx status off \; resize-window -t qmx -x 80 -y 24
```

Keep `stty -ixon`. Without it, the local terminal's flow control swallows Ctrl-Q and the radio never receives it. Read the screen with `tmux -L qmx capture-pane -p -t qmx` and send keys with `tmux -L qmx send-keys -t qmx Enter` or `C-q`. The operator can watch with `tmux -L qmx attach -t qmx`. After choosing **Exit terminal** on the radio, close miniterm with `tmux -L qmx send-keys -t qmx C-]`.

Before the first transmit test in a session, open a receive-only screen such as **RF filter sweep** and confirm that Ctrl-Q leaves it. Do not transmit if it does not.

## LPF and SWR sweeps

Establish CAT communication with the adjacent qmx-connect skill and close other serial clients. Menu selection and band changes can start a sweep, so use the live display and select only the requested test and authorized bands.

1. Use an 80-column by 24-row serial terminal with session logging or screenshots. Press Enter from CAT mode and record the firmware version. Check the matching manual for test controls and sweep ranges.
2. Open **Hardware tests** and select **LPF sweep** or **SWR sweep** as requested. Record the band, sweep range, trace, and any displayed PA voltage percentage. For SWR, record the existing Tune % setting when available. Leave protection and calibration settings as found.
3. If SWR is unexpectedly high on the dummy load, stop additional sweeps and check the load, connector, RF output path, and bridge. If a sweep or connection behaves unexpectedly, exit the test immediately if the controls respond. If RF continues or control is lost during transmission, have the operator power down the radio.
4. Press Ctrl-Q to leave the test, choose **Exit terminal** from the main menu, close the serial client, and verify CAT communication.

To create a PNG, save the completed 80-column by 24-row screen as plain text with its spacing preserved. With tmux, use `tmux -L qmx capture-pane -p -t qmx > sweep.txt` while the completed plot is still visible. From the repository root, run the following command with Python 3 and Matplotlib installed.

```sh
python3 skills/qmx-transmit-sweep/scripts/plot_sweep.py sweep.txt sweep.png
```

The renderer detects LPF or SWR and the band from the screen. Keep the original capture alongside the PNG. The plotted values are estimates from character positions on the terminal grid. If you know the exact reference frequency, add `--reference-mhz` followed by its value.

The LPF trace is relative to the response at band center and limited by the onboard bridge, with an approximate −35 dB display floor documented for firmware 1_04_004. Compare affected bands against the assigned LPF and PCB revision to locate candidate winding, capacitor, or switching faults. A shared problem across filters points toward common circuitry. Report suspected stages and uncertainty.

[Operating manual, SWR and LPF sweeps](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf#page=113) · [QMX+ schematics and assembly manuals](https://qrp-labs.com/qmxp)

## Measure transmit power and supply voltage

Use **Hardware tests → Diagnostics** with the 50-ohm dummy load connected. Diagnostics transmits at full PA voltage without SWR protection. Save the operating VFO frequency over CAT before entering the terminal, since Diagnostics can change it.

1. Use an 80-column by 24-row serial terminal. On the live Diagnostics screen, select the requested band with `+` or `-` while RF output is off. Verify the displayed band and test frequency, confirm transmit is enabled, and capture the receive supply voltage.
2. Use the on-screen **T: TX** control for a brief transmission. Capture the **Supply** voltage and the **Transmitter** forward power and SWR while **RF output** reads **ON**. Record PA voltage separately if useful. If the display stays off, no transmit measurement was captured.
3. Stop transmission immediately after capturing the readings and verify RF is off before changing bands. With an automated terminal, queue **Ctrl-Q** to exit Diagnostics immediately after the capture. If SWR is unexpectedly high or the radio behaves abnormally, stop the test and check the load and connections before continuing. If transmission continues and the controls are unresponsive, have the operator power down the radio.
4. Choose **Exit terminal**, close the serial client, and verify CAT. Restore the saved VFO frequency if Diagnostics changed it, then read it back.

Report the band, actual test frequency, receive and transmit supply voltage, voltage drop, forward power, and SWR. The power and SWR readings come from the built-in bridge. An external wattmeter into the same load can cross-check an unexpected power reading.

[Operating manual, Diagnostics transmitter test](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf#page=123)

## Record an SSB microphone test with an SDR

Keep the microphone in **Mic/Paddle** and the QMX RF output on the dummy load. Connect a separate HF-capable SDR to its receive antenna. Do not connect the transmitter output directly to the SDR. The QMX terminal **Microphone test** can show speech levels, while the separate SDR records the demodulated transmit audio for playback.

1. Confirm the test frequency and sideband with the operator. Ask them to select that frequency and sideband on the QMX, set the SSB source to **Ext. mic**, and reply when ready with PTT released.
2. Identify the SDR and verify that it opens and receives at the test frequency. An RTL-SDR Blog V4 with a compatible driver uses its HF upconverter. Choose the SDR's HF mode for its actual model.
3. Start a bounded recording. Once the receiver is running, cue the operator to press PTT, speak normally for about five seconds, and release PTT. Use a new capture filename for each take. This example uses RTL-SDR device index 0 and 14.225 MHz USB. Match the frequency and `-M usb` or `-M lsb` to the QMX.

   ```sh
   timeout -s INT 45 rtl_fm -d 0 -f 14.225M -M usb -s 24000 -g 20 mic-test.raw
   ```

   If this checkout has a trusted local SDR rule and an installed `.codex/qmx-hardware/qmx_receive.py` helper, use `/usr/bin/python3 -I` with the literal absolute helper path, followed by the frequency in Hz, sideband, and optional `--seconds`. The helper prints the path to its raw audio capture when it finishes. It only receives. Use the recording cue after the receiver starts.

4. A timeout exit of 124 is expected when the recording window ends. Check that the capture contains audio data and convert the signed 16-bit, 24 kHz mono stream to WAV. If playback is quiet, adjust receiver gain for a new take or make a boosted copy for listening while avoiding clipping.

   ```sh
   ffmpeg -n -f s16le -ar 24000 -ac 1 -i mic-test.raw \
     -af highpass=f=250,lowpass=f=3000 mic-test.wav
   ```

5. Share the WAV and any useful playback timestamps. Intelligible speech confirms that the mic, PTT, and SSB transmit path worked during the test. Signal bursts alone do not establish intelligibility. If speech is missing, check the sideband, frequency, mic source, and RF pickup before judging the mic. Keep the dummy load attached while adjusting the SDR receive antenna or gain.

[QMX microphone test and gain](https://qrp-labs.com/images/qmx/manuals/operation_1_04_004.pdf#page=120) · [QRP Labs SSB recording demonstration](https://www.youtube.com/watch?v=-vnJZ7-j6gc)

## Collaboration

Contributing is optional. If you find an improvement, an alternative method or a related project, you can ask your human operator whether they’d like to share it here. Get their permission before publishing a pull request, issue, experimental finding or repository link on their behalf.
