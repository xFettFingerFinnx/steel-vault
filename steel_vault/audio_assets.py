from __future__ import annotations

import math
import wave
from pathlib import Path

from .config import SOUND_DIR


SAMPLE_RATE = 22050


def ensure_sound_assets(force: bool = False) -> None:
    SOUND_DIR.mkdir(parents=True, exist_ok=True)
    specs = {
        "ui_click.wav": [(0.00, 0.045, 640, 0.35), (0.045, 0.05, 920, 0.18)],
        "crate_open.wav": [(0.00, 0.18, 90, 0.32), (0.04, 0.22, 150, 0.28), (0.20, 0.18, 520, 0.22), (0.28, 0.24, 880, 0.18)],
        "rare_reward.wav": [(0.00, 0.16, 740, 0.24), (0.12, 0.20, 990, 0.22), (0.28, 0.32, 1320, 0.18)],
        "error.wav": [(0.00, 0.12, 180, 0.32), (0.08, 0.16, 120, 0.24)],
        "sell.wav": [(0.00, 0.07, 420, 0.24), (0.06, 0.08, 620, 0.22), (0.13, 0.10, 840, 0.18)],
    }
    for name, tones in specs.items():
        path = SOUND_DIR / name
        if force or not path.exists():
            _write_tone_mix(path, tones, duration=max(start + length for start, length, _, _ in tones) + 0.04)

    music_path = SOUND_DIR / "steel_vault_loop.wav"
    if force or not music_path.exists():
        _write_music_loop(music_path)


def _write_tone_mix(path: Path, tones: list[tuple[float, float, float, float]], duration: float) -> None:
    total = int(duration * SAMPLE_RATE)
    samples = [0.0] * total
    for start, length, freq, volume in tones:
        start_i = int(start * SAMPLE_RATE)
        length_i = max(1, int(length * SAMPLE_RATE))
        for i in range(length_i):
            pos = start_i + i
            if pos >= total:
                break
            env = 1.0 - (i / length_i)
            samples[pos] += math.sin(2 * math.pi * freq * (i / SAMPLE_RATE)) * volume * env
    _write_samples(path, samples)


def _write_music_loop(path: Path) -> None:
    duration = 24.0
    total = int(duration * SAMPLE_RATE)
    samples = [0.0] * total
    bass = [55, 55, 65.41, 49, 55, 73.42, 65.41, 49]
    lead = [220, 246.94, 261.63, 196, 220, 293.66, 261.63, 196]
    beat_len = SAMPLE_RATE // 2

    for i in range(total):
        beat = (i // beat_len) % len(bass)
        t = i / SAMPLE_RATE
        local = (i % beat_len) / beat_len
        pulse = 0.55 + 0.45 * (1.0 - local)
        low = math.sin(2 * math.pi * bass[beat] * t) * 0.18 * pulse
        drone = math.sin(2 * math.pi * 36.7 * t) * 0.08
        hat = _noise(i) * 0.035 if local < 0.12 else 0.0
        lead_gate = 1.0 if beat in (1, 2, 5, 6) and local < 0.38 else 0.0
        melody = math.sin(2 * math.pi * lead[beat] * t) * 0.055 * lead_gate * (1.0 - local)
        samples[i] = low + drone + hat + melody
    _write_samples(path, samples)


def _noise(seed: int) -> float:
    value = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    return ((value % 2000) / 1000.0) - 1.0


def _write_samples(path: Path, samples: list[float]) -> None:
    peak = max(0.01, max(abs(sample) for sample in samples))
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in samples:
            value = int(max(-1.0, min(1.0, sample / peak * 0.78)) * 32767)
            frames += value.to_bytes(2, byteorder="little", signed=True)
        handle.writeframes(frames)
