from pathlib import Path
import numpy as np
import pygame


class Alarm:
    """Plays voice warning audio from voices_dir with a tone fallback."""

    SUPPORTED_EXTENSIONS = (".mp3", ".wav", ".ogg")

    def __init__(self, voices_dir=None):
        if pygame.mixer.get_init():
            pygame.mixer.quit()

        pygame.mixer.init(
            frequency=44100,
            size=-16,
            channels=2,
            buffer=512,
        )

        self.voices_dir = Path(voices_dir) if voices_dir is not None else None
        self.voice_files = self._load_voice_files()
        self.fallback_sound = self._create_fallback_tone()
        self.sounds = self._build_warning_map()

        self.channel = None
        self.current_type = None

    def _create_fallback_tone(self):
        sample_rate = 44100
        duration = 0.35
        frequency = 1000

        t = np.linspace(
            0,
            duration,
            int(sample_rate * duration),
            endpoint=False,
        )
        waveform = 0.5 * np.sin(2 * np.pi * frequency * t)
        mono_audio = (waveform * 32767).astype(np.int16)
        stereo_audio = np.column_stack((mono_audio, mono_audio))

        return pygame.sndarray.make_sound(stereo_audio)

    def _load_voice_files(self):
        loaded = {}
        if self.voices_dir is None or not self.voices_dir.is_dir():
            return loaded

        for path in sorted(self.voices_dir.iterdir()):
            if not path.is_file():
                continue
            if path.suffix.lower() not in self.SUPPORTED_EXTENSIONS:
                continue

            try:
                loaded[path.stem.lower()] = pygame.mixer.Sound(str(path))
            except pygame.error:
                continue

        return loaded

    def _find_voice(self, exact_name, keywords, fallback_index):
        if not self.voice_files:
            return self.fallback_sound

        if exact_name in self.voice_files:
            return self.voice_files[exact_name]

        for stem, sound in self.voice_files.items():
            if any(keyword in stem for keyword in keywords):
                return sound

        sounds = list(self.voice_files.values())
        return sounds[fallback_index % len(sounds)]

    def _build_warning_map(self):
        return {
            "drowsiness": self._find_voice(
                "drowsiness_warning",
                ("drows", "yawn", "ngap"),
                0,
            ),
            "sleeping": self._find_voice(
                "sleeping_warning",
                ("sleep", "ngu"),
                -1,
            ),
            "default": (
                next(iter(self.voice_files.values()))
                if self.voice_files
                else self.fallback_sound
            ),
        }

    def play(self, warning_type="default", loop=True):
        """Play the warning sound for the given warning type."""
        sound = self.sounds.get(warning_type, self.sounds["default"])

        if self.channel is not None and self.channel.get_busy():
            if self.current_type == warning_type:
                return
            self.channel.stop()

        loops = -1 if loop else 0
        self.channel = sound.play(loops=loops)
        self.current_type = warning_type

    def stop(self, warning_type=None):
        """Stop playback, optionally only if warning_type is currently playing."""
        if self.channel is None:
            return

        if warning_type is not None and self.current_type != warning_type:
            return

        self.channel.stop()
        self.channel = None
        self.current_type = None

    def close(self):
        self.stop()
        pygame.mixer.quit()
