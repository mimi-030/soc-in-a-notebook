"""SOC-in-a-Notebook — standalone Gradio app.

Runs Foundation-Sec-8B (4-bit NF4 quantized) as an interactive security analyst.
Requires a CUDA GPU with ~6 GB+ free VRAM.

Usage:
    export HF_TOKEN=hf_xxx   # or you will be prompted
    python app.py
"""

import os
from datetime import datetime
from getpass import getpass

import torch
import gradio as gr
from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline, BitsAndBytesConfig
from huggingface_hub import login

MODEL_ID = "fdtn-ai/Foundation-Sec-8B"

LANGUAGE_DIRECTIVES = {
    "English": "Write the report in clear, professional ENGLISH.",
    "Traditional Chinese (繁體中文)": "Write the report in TRADITIONAL CHINESE (繁體中文).",
}


def load_pipeline():
    hf_token = os.environ.get("HF_TOKEN") or getpass("Enter your Hugging Face token: ")
    login(token=hf_token)

    print(f"Loading model: {MODEL_ID} (first download may take a while)...")
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
    )

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
        low_cpu_mem_usage=True,
    )

    pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, return_full_text=False)
    print("🎉 Model loaded successfully!")
    return pipe, tokenizer


pipe, tokenizer = load_pipeline()


def generate_security_analysis(prompt, language, max_tokens, temperature, top_p):
    try:
        system_instruction = (
            "You are a Senior Cybersecurity Analyst. "
            "Provide a professional security analysis report. "
            f"{LANGUAGE_DIRECTIVES[language]} "
            "The report must include:\n"
            "1. Root Cause Analysis\n"
            "2. Impact Assessment\n"
            "3. Mitigation Strategies\n"
            "4. Recommended Next Steps (must be actionable)\n"
            "Maintain a professional, objective tone. Do not repeat the prompt."
        )

        full_prompt = (
            f"### Instruction:\n{system_instruction}\n\n"
            f"### Input:\n"
            f"Topic: {prompt}\n"
            f"Date: {datetime.now().strftime('%Y-%m-%d')}\n\n"
            f"### Response:\n"
            f"Analysis Details:\n"
        )

        output = pipe(
            full_prompt,
            max_new_tokens=max_tokens,
            do_sample=True,
            temperature=temperature,
            top_p=top_p,
            pad_token_id=tokenizer.eos_token_id,
            repetition_penalty=1.2,
        )

        raw_response = output[0]["generated_text"]
        response = (
            raw_response[len(full_prompt):].strip()
            if raw_response.startswith(full_prompt)
            else raw_response.strip()
        )

        # Stop the model from rambling into a new fake prompt header
        for marker in ("### Instruction", "Topic:", "[Security Analysis Report]"):
            if marker in response:
                response = response.split(marker)[0].strip()

        return response or "(No content generated — try increasing Max Tokens.)"

    except Exception as e:
        return f"Error: {e}"


with gr.Blocks(title="SOC-in-a-Notebook", theme=gr.themes.Soft()) as demo:
    gr.Markdown("# 🛡️ SOC-in-a-Notebook — Foundation-Sec-8B")

    with gr.Row():
        with gr.Column(scale=1):
            input_box = gr.Textbox(
                label="Input",
                placeholder="Paste a log snippet, CVE ID, script, or firewall rule...",
                lines=8,
            )
            language = gr.Dropdown(
                choices=list(LANGUAGE_DIRECTIVES),
                value="English",
                label="Report Language",
            )
            with gr.Accordion("Parameters", open=False):
                max_tokens = gr.Slider(64, 2048, 512, step=64, label="Max Tokens")
                temp = gr.Slider(0.1, 1.0, 0.4, step=0.1, label="Temperature")
                top_p = gr.Slider(0.1, 1.0, 0.9, step=0.05, label="Top-p")
            submit = gr.Button("Generate", variant="primary")

        with gr.Column(scale=1):
            output = gr.Textbox(label="Output", lines=20, interactive=False, show_copy_button=True)

    submit.click(generate_security_analysis, [input_box, language, max_tokens, temp, top_p], output)


if __name__ == "__main__":
    demo.launch()
