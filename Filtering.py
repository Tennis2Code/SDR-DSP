"""
FIR FILTER BASICS
=================

Key Concepts:
1. Design filter using firwin() or firwin2()
   - Specify: number of taps, cutoff frequency, filter type

2. Apply filter using convolution
   - Use fftconvolve() for best performance

3. View results in frequency domain
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import firwin, firwin2, fftconvolve

# === BASIC SETTINGS ===
sample_rate = 1e6  # 1 MHz
N = 10000  # number of samples
num_taps = 101  # filter length (use odd number)

# === CREATE TEST SIGNAL (white noise) ===
x = np.random.randn(N) + 1j * np.random.randn(N)

# === METHOD 1: SIMPLE BANDPASS FILTER ===
# Bandpass from 100 kHz to 200 kHz
h1 = firwin(num_taps, [100e3, 200e3], pass_zero=False, fs=sample_rate)

# Apply filter
x_filtered1 = fftconvolve(x, h1, 'same')

# === METHOD 2: CUSTOM FREQUENCY RESPONSE ===
# Lowpass up to 100 kHz, bandpass 200-300 kHz at half gain
freqs = [0, 100e3, 110e3, 190e3, 200e3, 300e3, 310e3, 500e3]
gains = [1, 1, 0, 0, 0.5, 0.5, 0, 0]
h2 = firwin2(num_taps, freqs, gains, fs=sample_rate)

# Apply filter
x_filtered2 = fftconvolve(x, h2, 'same')

# === VIEW RESULTS ===
# Calculate power spectral density
PSD_input = 10 * np.log10(np.fft.fftshift(np.abs(np.fft.fft(x)) ** 2) / len(x))
PSD_output1 = 10 * np.log10(np.fft.fftshift(np.abs(np.fft.fft(x_filtered1)) ** 2) / len(x_filtered1))
PSD_output2 = 10 * np.log10(np.fft.fftshift(np.abs(np.fft.fft(x_filtered2)) ** 2) / len(x_filtered2))

# Frequency axis
f = np.linspace(-sample_rate / 2 / 1e6, sample_rate / 2 / 1e6, len(PSD_input))

# Plot results
plt.figure(figsize=(12, 8))

# Plot 1: Simple bandpass
plt.subplot(2, 1, 1)
plt.plot(f, PSD_input, alpha=0.5, label='Input')
plt.plot(f, PSD_output1, alpha=0.8, label='Bandpass 100-200 kHz')
plt.xlabel('Frequency [MHz]')
plt.ylabel('PSD [dB]')
plt.legend()
plt.grid()
plt.title('Simple Bandpass Filter')

# Plot 2: Custom response
plt.subplot(2, 1, 2)
plt.plot(f, PSD_input, alpha=0.5, label='Input')
plt.plot(f, PSD_output2, alpha=0.8, label='Custom Filter')
plt.xlabel('Frequency [MHz]')
plt.ylabel('PSD [dB]')
plt.legend()
plt.grid()
plt.title('Custom Frequency Response Filter')

plt.tight_layout()
plt.savefig('filter_results.png', dpi=150, bbox_inches='tight')
plt.show()

print("Done! Check filter_results.png")