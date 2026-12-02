"""Native natural-language direction for the local Qwen3 VoiceDesign checkpoint."""
import os

MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign"


def load_model():
    import torch
    from qwen_tts import Qwen3TTSModel

    return Qwen3TTSModel.from_pretrained(
        os.environ.get("IVNM_QWEN_MODEL", MODEL),
        device_map="cpu",
        dtype=torch.float32,
        attn_implementation="eager",
    )


def generate(model, line, voice, text):
    instruction = " ".join(filter(None, (voice["description"], line["direction"])))
    audio, sample_rate = model.generate_voice_design(
        text=text, language="English", instruct=instruction,
    )
    return audio[0], sample_rate
