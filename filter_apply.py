import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as signal
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_ORIGINAL = BASE_DIR / "data" / "original"
DATA_NOISY = BASE_DIR / "data" / "noisy"
OUTPUT_FILTERED = BASE_DIR / "output" / "filtered"
OUTPUT_FILTERED.mkdir(parents=True, exist_ok=True)

def design_fir_bandstop_filter(lowcut, highcut, fs, numtaps=301):
    nyq = 0.5 * fs
    taps = signal.firwin(numtaps=numtaps, cutoff=[lowcut / nyq, highcut / nyq], pass_zero=True)
    return taps

def apply_filter_fir(data, taps):
    return signal.lfilter(taps, 1.0, data)

def normalize_to_int16(signal_data):
    return np.int16(signal_data / np.max(np.abs(signal_data)) * 32767)

def process_file(filename):
    try:
        rate, noisy = wav.read(DATA_NOISY / filename)
        _, original = wav.read(DATA_ORIGINAL / filename)

        if noisy.ndim > 1:
            noisy = noisy[:, 0]
        if original.ndim > 1:
            original = original[:, 0]

        taps = design_fir_bandstop_filter(500, 1500, rate)
        filtered = apply_filter_fir(noisy, taps)
        filtered_int16 = normalize_to_int16(filtered)

        out_path = OUTPUT_FILTERED / f"{filename.replace('.wav', '')}_filtered.wav"
        wav.write(out_path, rate, filtered_int16)

        time = np.arange(len(filtered)) / rate
        freqs = np.fft.rfftfreq(len(filtered), d=1 / rate)
        fft_filtered = np.abs(np.fft.rfft(filtered))

        return {
            "rate": rate,
            "time": time,
            "freqs": freqs,
            "filtered": filtered,
            "fft_filtered": fft_filtered,
            "path": out_path
        }
    except Exception as e:
        print(f"process_file() hata: {e}")
        return None

if __name__ == "__main__":
    print("Bu dosya tek başına çalıştırılmaz. GUI içinden process_file(filename) çağırın.")
