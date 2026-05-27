# Audio Noise Filtering with FFT and FIR Filter

This project is a Python-based desktop application for analyzing and filtering noisy audio signals. The application compares original, noisy, and filtered audio signals in both time and frequency domains.

## Features

- Loads paired original and noisy `.wav` audio files
- Performs frequency-domain analysis using Fast Fourier Transform (FFT)
- Applies an FIR band-stop filter to reduce unwanted frequency components
- Displays original, noisy, and filtered signals graphically
- Allows users to listen to each audio version
- Provides comparison plots between selected signals and the filtered result

## Filter Information

The application uses an FIR band-stop filter to suppress frequency components between 500 Hz and 1500 Hz.

## Technologies Used

- Python
- NumPy
- SciPy
- Matplotlib
- Tkinter
- Pygame

## Project Structure

```text
audio-noise-filtering/
├── data/
│   ├── original/       # Original audio samples
│   └── noisy/          # Noisy audio samples
├── output/
│   └── filtered/       # Generated filtered audio files
├── fft_analysis.py     # FFT analysis of original and noisy audio
├── filter_apply.py     # FIR filtering and output generation
├── ui_app.py           # Desktop user interface
├── requirements.txt
└── README.md
```

## Installation

Install the required Python libraries:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the application with:

```bash
python ui_app.py
```

After launching the application:

1. Select an audio file from the menu.
2. Click Filtrele ve Göster to apply the filter and display the results.
3. Listen to the original, noisy, and filtered versions.
4. Use the comparison button to examine the signals together.

## Output

Filtered audio files are automatically generated in:

```text
output/filtered/
```