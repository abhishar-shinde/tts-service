import torch
import soundfile as sf
import os
import uuid
from qwen_tts import Qwen3TTSModel


class QwenTTSWrapper:
    def __init__(self):
        print("Loading Qwen3-TTS 1.7B CustomVoice into memory...")

        # 1. THE STRICT GPU CHECK
        # If this fails, it means your PyTorch is the CPU-only version.
        if not torch.cuda.is_available():
            raise RuntimeError(
                "🚨 PyTorch cannot see your GPU! "
                "You must install the CUDA version of PyTorch. Run this in your terminal:\n"
                "pip uninstall torch torchvision torchaudio -y\n"
                "pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121"
            )

        self.device = "cuda:0"
        self.dtype = torch.bfloat16

        print(f"GPU detected! Forcing model onto {self.device}...")

        # 2. HARDCODE SDPA
        # SDPA is built natively into PyTorch 2.0+ and is nearly as fast as Flash Attention
        # without the installation headaches.
        # self.model = Qwen3TTSModel.from_pretrained(
        #     "Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice",
        #     device_map=self.device,
        #     dtype=self.dtype,
        #     attn_implementation="sdpa",
        # )

        self.model = Qwen3TTSModel.from_pretrained(
            "Qwen/Qwen3-TTS-12Hz-1.7B-Base",
            device_map=self.device,
            dtype=self.dtype,
            attn_implementation="sdpa",
        )

        print("Model loaded successfully on GPU using SDPA!")

        os.makedirs("outputs", exist_ok=True)

    # 4. MEMORY PROTECTION
    # This decorator tells PyTorch not to calculate gradients, saving massive amounts of VRAM.
    @torch.inference_mode()
    def generate_audio(
        self,
        text: str,
        speaker: str = "Ryan",
        instruct: str = "Speak naturally and clearly.",
    ) -> str:

        print(f"Generating audio for speaker: {speaker}...")

        # Run text through the model
        # wavs, sample_rate = self.model.generate_custom_voice(
        #     text=text,
        #     language="English",
        #     speaker=speaker,
        #     instruct=instruct,
        # )

        wavs, sample_rate = self.model.generate_voice_clone(
            text=text,
            language="English",
            ref_audio="hindi-gamer.wav",
            # This tells Qwen to extract the voice without requiring you
            # to type out an exact transcript of the Hindi audio file!
            x_vector_only_mode=True,
        )

        filename = f"outputs/{uuid.uuid4().hex}.wav"
        sf.write(filename, wavs[0], sample_rate)

        print(f"Audio saved to {filename}")
        return filename
