from __future__ import annotations

import ctypes
import itertools
import sys

from .audio_assets import ensure_sound_assets
from .config import ASSET_DIR, SOUND_DIR


AUDIO_DIR = ASSET_DIR / "audio"


class SoundBoard:
    """Windows WAV audio for UI effects and a looping background track."""

    def __init__(self, enabled: bool = True, music_enabled: bool = True, music_volume: int = 70):
        ensure_sound_assets()
        self.enabled = enabled
        self.music_enabled = music_enabled
        self.music_volume = max(0, min(100, music_volume))
        self.music_alias = "steel_vault_music"
        self.sfx_alias = "steel_vault_sfx"
        self.music_open = False
        self.music_paused = False
        self._pygame = None
        self._battle_music_active = False
        self._alias_counter = itertools.count(1)
        self._mci = ctypes.windll.winmm.mciSendStringW if sys.platform.startswith("win") else None
        if self.music_enabled:
            self.start_music()

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        if not self.enabled and self._mci is not None:
            self._mci(f"close {self.sfx_alias}", None, 0, None)
        return self.enabled

    def toggle_music(self) -> bool:
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            self.resume_music()
        else:
            self.pause_music()
        return self.music_enabled

    def start_music(self) -> None:
        if not self.music_enabled or self._mci is None:
            return
        path = SOUND_DIR / "background_music.wav"
        if not path.exists():
            path = SOUND_DIR / "steel_vault_loop.wav"
        self._mci(f"close {self.music_alias}", None, 0, None)
        self._mci(f'open "{path}" type waveaudio alias {self.music_alias}', None, 0, None)
        self.music_open = True
        self.music_paused = False
        self._apply_music_volume()
        self._mci(f"play {self.music_alias}", None, 0, None)

    def pause_music(self) -> None:
        if self._mci is None or not self.music_open:
            return
        self._mci(f"pause {self.music_alias}", None, 0, None)
        self.music_paused = True

    def resume_music(self) -> None:
        if self._mci is None:
            return
        if not self.music_open:
            self.start_music()
            return
        self._apply_music_volume()
        code = self._mci(f"resume {self.music_alias}", None, 0, None)
        if code != 0:
            self._mci(f"play {self.music_alias}", None, 0, None)
        self.music_paused = False

    def set_music_volume(self, volume: int) -> int:
        self.music_volume = max(0, min(100, volume))
        self._apply_music_volume()
        return self.music_volume

    def _apply_music_volume(self) -> None:
        if self._mci is None or not self.music_open:
            return
        value = self.music_volume * 10
        self._mci(f"setaudio {self.music_alias} volume to {value}", None, 0, None)
        self._mci(f"setaudio {self.music_alias} left volume to {value}", None, 0, None)
        self._mci(f"setaudio {self.music_alias} right volume to {value}", None, 0, None)

    def music_status(self) -> str:
        if self._mci is None:
            return ""
        buffer = ctypes.create_unicode_buffer(255)
        code = self._mci(f"status {self.music_alias} mode", buffer, 255, None)
        return buffer.value if code == 0 else ""

    def stop_music(self) -> None:
        self.stop_battle_music()
        if self._mci is None:
            return
        self._mci(f"stop {self.music_alias}", None, 0, None)
        self._mci(f"close {self.music_alias}", None, 0, None)
        self.music_open = False
        self.music_paused = False

    def shutdown(self) -> None:
        self.stop_music()
        if self._mci is not None:
            self._mci(f"close {self.sfx_alias}", None, 0, None)

    def play_pull(self) -> None:
        self._play("ui_click.wav")

    def play_crate(self) -> None:
        self._play("crate_open.wav")

    def play_rare(self) -> None:
        self._play("rare_reward.wav")

    def play_error(self) -> None:
        self._play("error.wav")

    def play_sell(self) -> None:
        self._play("sell.wav")

    def start_battle_music(self, boss: bool = False) -> None:
        if not self.music_enabled:
            return
        pygame = self._pygame_mixer()
        if pygame is None:
            return
        path = AUDIO_DIR / ("boss_theme.ogg" if boss else "battle_theme.ogg")
        if not path.exists():
            return
        try:
            self.pause_music()
            pygame.music.load(str(path))
            pygame.music.set_volume(max(0.0, min(1.0, self.music_volume / 100)))
            pygame.music.play(-1)
            self._battle_music_active = True
        except Exception:
            self._battle_music_active = False

    def stop_battle_music(self) -> None:
        if self._pygame is None or not self._battle_music_active:
            return
        try:
            self._pygame.music.stop()
        except Exception:
            pass
        self._battle_music_active = False
        if self.music_enabled:
            self.resume_music()

    def play_battle_sfx(self, name: str) -> None:
        if not self.enabled:
            return
        files = {
            "hit": "hit.wav",
            "crit": "crit.wav",
            "reward": "reward_tick.wav",
            "victory": "victory.ogg",
            "defeat": "defeat.ogg",
        }
        filename = files.get(name)
        if not filename:
            return
        path = AUDIO_DIR / filename
        if not path.exists():
            return
        pygame = self._pygame_mixer()
        if pygame is None:
            return
        try:
            pygame.Sound(str(path)).play()
        except Exception:
            pass

    def _pygame_mixer(self):
        if self._pygame is not None:
            return self._pygame
        try:
            import pygame

            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self._pygame = pygame.mixer
        except Exception:
            self._pygame = None
        return self._pygame

    def _play(self, filename: str) -> None:
        if not self.enabled or self._mci is None:
            return
        path = SOUND_DIR / filename
        if not path.exists():
            return
        self._mci(f"close {self.sfx_alias}", None, 0, None)
        self._mci(f'open "{path}" type waveaudio alias {self.sfx_alias}', None, 0, None)
        self._mci(f"setaudio {self.sfx_alias} volume to 800", None, 0, None)
        self._mci(f"play {self.sfx_alias}", None, 0, None)
