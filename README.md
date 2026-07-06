# 🛡️ SOC-in-a-Notebook

> **A pocket-sized AI security analyst — run Cisco's Foundation-Sec-8B on a free Colab T4, zero infrastructure required.**

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mimi-030/soc-in-a-notebook/blob/main/notebooks/foundation_sec_8b_poc.ipynb)
[![Model](https://img.shields.io/badge/🤗%20Model-Foundation--Sec--8B-yellow)](https://huggingface.co/fdtn-ai/Foundation-Sec-8B)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/)

Paste a suspicious log, a CVE ID, a shady PowerShell one-liner, or a firewall rule — get back a structured security analysis report: **Root Cause → Impact → Mitigation → Actionable Next Steps**. All from an 8B security-specialized LLM, quantized to 4-bit so it fits on a free-tier GPU.

![Demo Screenshot](assets/demo_screenshot.png)

*Above: the model correctly identifies an SSH brute-force attack that ended in a **successful** root login — a high-severity incident.*

*Since the demo subject is Taiwanese, the output has been set to Traditional Chinese; the system prompt can be modified if English output is desired.*

---

## ✨ Why This Exists

Security teams drown in alerts, and general-purpose chatbots can't be trusted with incident data. [Foundation-Sec-8B](https://huggingface.co/fdtn-ai/Foundation-Sec-8B) — an open-weights model from Cisco Foundation AI trained on security-domain data — changes the math:

| | General-purpose API | **Foundation-Sec-8B (this POC)** |
|---|---|---|
| Speaks IOC / TTPs / ATT&CK natively | ⚠️ Partially | ✅ Trained on security data |
| Hardware to run | Cloud only | ✅ One T4 / RTX 3090 / even a laptop (GGUF) |
| Data leaves your network | ❌ Yes | ✅ **Fully on-premise / offline** |
| Cost to try | API fees | ✅ **$0 — free Colab tier** |

## 🚀 Quickstart (60 Seconds)

1. Click the **Open in Colab** badge above
2. Switch runtime to **T4 GPU** (Runtime → Change runtime type)
3. Run all cells — paste your [Hugging Face token](https://huggingface.co/settings/tokens) when prompted
4. Click the Gradio link and start analyzing

First model download takes ~3–5 minutes; every generation after that is interactive.

### Run Locally Instead

```bash
git clone https://github.com/mimi-030/soc-in-a-notebook.git
cd soc-in-a-notebook
pip install -r requirements.txt
export HF_TOKEN=hf_xxx
python app.py
```

Requires a CUDA GPU with ~6 GB+ free VRAM (4-bit NF4 quantization).

### No GPU At All? (Laptop Path)

Cisco publishes official **GGUF** quantized builds (~5–6 GB RAM):
1. Install [LM Studio](https://lmstudio.ai/)
2. Search `Foundation-Sec-8B` GGUF
3. Load and chat — fully offline

## 🎯 Six Demo Scenarios (Copy-Paste Ready)

All prompts are included in the notebook. Highlights:

1. **CVE Deep Dive** — "Analyze CVE-2023-4863 (libwebp): root cause, scope, patching plan"
2. **Threat Intel** — decode a malicious PowerShell downloader and map it to MITRE ATT&CK
3. **Firewall Rule Review** — spot the risk in `iptables -A INPUT -p tcp --dport 22 -j ACCEPT`
4. **Log Triage** — detect an SSH brute-force that ended in a successful root login
5. **YARA Rule Generation** — produce a detection rule from a mutex + C2 domain
6. **Executive Briefing** — explain PrintNightmare to a boss, then give hardening steps to the engineer

## ⚙️ Parameter Guide

| Parameter | Default | Tip |
|---|---|---|
| Max Tokens | 512 | 1024–2048 for full reports; increase if output gets cut off |
| Temperature | 0.4 | Keep low (0.1–0.4) — security analysis needs facts, not creativity |
| Top-p | 0.9 | Leave as-is |

## 🏭 From POC to Production

This repo is a demo. To actually deploy in a SOC:

1. **Serve as an API** — wrap the model with [vLLM](https://github.com/vllm-project/vllm) or TGI for high-concurrency REST access
2. **SIEM-assisted triage** — pipe Splunk/Elastic alerts through the model to auto-draft case summaries and threat scores for L1 analysts
3. **SOAR enrichment** — add a Python node in XSOAR / Splunk SOAR playbooks that calls the API to enrich incidents
4. **Fine-tune** — adapt the model to your internal log formats via the [official cookbook](https://github.com/cisco-foundation-ai/cookbook)

## 📁 Repo Structure

```
soc-in-a-notebook/
├── notebooks/
│   └── foundation_sec_8b_poc.ipynb   # ⭐ Start here — one-click Colab demo
├── app.py                            # Standalone Gradio app for local GPUs
├── assets/
│   └── demo_screenshot.png
├── requirements.txt
└── LICENSE
```

## ⚠️ Disclaimer

This is an independent proof-of-concept and is **not an official Cisco product**. Model weights and license terms belong to their respective owners — see the [Foundation-Sec-8B model card](https://huggingface.co/fdtn-ai/Foundation-Sec-8B). LLM output can be wrong; always verify analyses before acting on them in a production incident.

## 📄 License

Code in this repository is released under the [MIT License](LICENSE).
