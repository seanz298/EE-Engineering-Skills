# EE-Engineering-Skills

[中文说明](README.zh-CN.md) · [Licensing and attribution](NOTICE.md)

Four independent agent skills and five Python tools for electrical engineering. Start with a board, a timing budget or a capture. Each skill pairs a review procedure with references and a way to check a result. The skill instructions are primarily in Chinese. The tools use English arguments and JSON output.

| Skill | Try asking | Tool |
| --- | --- | --- |
| [PCB review](skills/pcb-design-review/SKILL.md) | Which trace needs a transmission-line model? | Delay, skew, reflections, ADC jitter and lane rates |
| [Firmware](skills/embedded-systems/SKILL.md) | Can a task miss its deadline at 33% CPU load? | Fixed-priority response-time analysis |
| [FPGA](skills/fpga-design/SKILL.md) | Did a valid byte change during backpressure? | Single-stream AXI trace checker |
| [Signal processing](skills/signal-processing/SKILL.md) | What is the RMS around a 1 kHz tone? | Calibrated real-signal FFT and PSD |

## Run a two-minute experiment

Use Python 3.10+ in a virtual environment at the repository root. Only spectrum analysis needs NumPy.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python examples/tone.py | python skills/signal-processing/scripts/spectrum.py - --fs 48000 --unit V --band 980 1020
```

Expect a 1.65 V mean, a 0.2 V peak at 1 kHz and about 0.1414 V RMS in the selected band. The samples are synthetic.

## Find a dropped handshake

```sh
python skills/fpga-design/scripts/axis_trace.py examples/stall.csv --width-bytes 2 --packet-bytes 4
```

This intentionally exits with code 1. The packet has four bytes, but the source changes the pending word from 0x3322 to 0x4422 at cycle 2. Replace 0x4422 with 0x3322 in a copy and rerun. See each script's --help for inputs and the associated SKILL.md for assumptions.

## Use with an agent

Copy any complete subdirectory of [skills](skills/) to your agent's supported skill location, retaining references and scripts. For an agent that reads local files, point it directly to a SKILL.md and ask it to run the check from that skill directory. Keep [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) with any redistributed copies. Host-specific discovery and execution vary.

## Contribute

Include a minimal reproducible case, units, expected output, applicable component or tool version and a source for new numerical limits. Use synthetic or openly licensed inputs. Run the test suite before submitting changes. Do not include private board files, keys or copyrighted course packs.

These checks support engineering review. Hardware operation, timing closure and compliance require independent verification. See [NOTICE.md](NOTICE.md) for the PCB documentation license and third-party attribution.
