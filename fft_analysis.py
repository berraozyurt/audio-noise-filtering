import numpy as np
import scipy.io.wavfile as wav
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_ORIGINAL = BASE_DIR / "data" / "original"
DATA_NOISY = BASE_DIR / "data" / "noisy"

def analyze_pair(filename):
    try:
        rate, original = wav.read(DATA_ORIGINAL / filename)
        _, noisy = wav.read(DATA_NOISY / filename)

        if original.ndim > 1:
            original = original[:, 0]
        if noisy.ndim > 1:
            noisy = noisy[:, 0]

        time = np.arange(len(original)) / rate
        freqs = np.fft.rfftfreq(len(original), d=1 / rate)
        fft_original = np.abs(np.fft.rfft(original))
        fft_noisy = np.abs(np.fft.rfft(noisy))

        return {
            "rate": rate,
            "time": time,
            "freqs": freqs,
            "original": original,
            "noisy": noisy,
            "fft_original": fft_original,
            "fft_noisy": fft_noisy
        }
    except Exception as e:
        print(f"analyze_pair() hata: {e}")
        return None

if __name__ == "__main__":
    print("Bu dosya tek başına çalıştırılmaz. GUI içinden analyze_pair(filename) çağırın.")
