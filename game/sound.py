import pygame

try:
    import numpy as np
    _HAS_NUMPY = True
except ImportError:
    _HAS_NUMPY = False


class SoundManager:
    SR = 44100

    def __init__(self):
        self._sounds = {}
        self._enabled = False
        if not _HAS_NUMPY:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(self.SR, -16, 2, 512)
            info = pygame.mixer.get_init()
            self._ch = info[2] if info else 2
            self._build()
            self._enabled = True
        except Exception:
            pass

    def _make(self, freq, dur, vol=0.3, shape='sine', decay=True):
        n = int(self.SR * dur)
        t = np.linspace(0, dur, n, endpoint=False)
        if shape == 'sine':
            w = np.sin(2 * np.pi * freq * t)
        elif shape == 'square':
            w = np.sign(np.sin(2 * np.pi * freq * t)) * 0.8
        else:
            w = np.random.uniform(-1, 1, n)
        env = np.ones(n)
        if decay:
            env *= np.linspace(1, 0, n) ** 0.4
        atk = min(int(self.SR * 0.004), n)
        env[:atk] *= np.linspace(0, 1, atk)
        mono = (w * env * vol * 32767).clip(-32767, 32767).astype(np.int16)
        data = np.column_stack([mono, mono]) if self._ch == 2 else mono
        return pygame.sndarray.make_sound(data)

    def _build(self):
        self._sounds = {
            'shoot':   self._make(650,  0.07, 0.13, 'square'),
            'explode': self._make(80,   0.22, 0.42, 'noise'),
            'pickup':  self._make(1050, 0.18, 0.28, 'sine'),
            'levelup': self._make(550,  0.50, 0.30, 'sine'),
            'hurt':    self._make(50,   0.28, 0.55, 'noise'),
        }

    def play(self, name: str):
        if self._enabled:
            s = self._sounds.get(name)
            if s:
                s.play()
