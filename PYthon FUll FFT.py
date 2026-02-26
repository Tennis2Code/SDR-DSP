import numpy as np
import matplotlib.pyplot as plt

# result shows: Frequency spectrum  at 200kHz ( +0.2 MHz) red X shows strongest frequency
# bumpy noisy floor everywhere sle/flat
# FFT successfully detected 200kHz signal buried in noise
# ===== PART 1: Implement FFT Algorithm From Scratch =====

def fft(x):
    # Get the length of the input signal
    N = len(x)

    # Base case: if only 1 sample, return it (recursion stops here)
    if N == 1:
        return x

    # Calculate "twiddle factors" - complex exponentials used in FFT math
    # These are the rotation factors that combine results from even/odd samples
    twiddle_factors = np.exp(-2j * np.pi * np.arange(N // 2) / N)

    # Recursively compute FFT of even-indexed samples (0, 2, 4, 6, ...)
    x_even = fft(x[::2])

    # Recursively compute FFT of odd-indexed samples (1, 3, 5, 7, ...)
    x_odd = fft(x[1::2])

    # Combine the results using the Cooley-Tukey FFT algorithm
    # First half: add the twiddle-rotated odd part to even part
    # Second half: subtract the twiddle-rotated odd part from even part
    return np.concatenate([x_even + twiddle_factors * x_odd,
                           x_even - twiddle_factors * x_odd])


# ===== PART 2: Create a Test Signal (Complex Tone + Noise) =====

# Set sampling rate to 1 MHz (1 million samples per second)
sample_rate = 1e6

# Set the frequency offset to 200 kHz (signal will be at this frequency)
f_offset = 0.2e6

# Use 1024 samples for this test
N = 1024

# Create time vector from 0 to N-1, then convert to seconds
t = np.arange(N) / sample_rate

# Generate a complex exponential signal (like a carrier wave in radio)
# exp(j*2*pi*f*t) creates a rotating phasor at frequency f
s = np.exp(2j * np.pi * f_offset * t)

# Create complex white noise with unity power
# Real noise + imaginary noise, normalized by sqrt(2) for unity power
n = (np.random.randn(N) + 1j * np.random.randn(N)) / np.sqrt(2)

# Add signal and noise together (0 dB SNR means equal power)
r = s + n

# ===== PART 3: Perform FFT and Process Results =====

# Apply our custom FFT function to the received signal
X = fft(r)

# Shift zero frequency to center (move negative frequencies to left side)
# np.roll shifts the array; N//2 moves DC from position 0 to center
X_shifted = np.roll(X, N // 2)

# Calculate magnitude in decibels (dB)
# Step 1: Get magnitude with np.abs()
# Step 2: Square it to get power
# Step 3: Convert to dB using 10*log10
X_mag = 10 * np.log10(np.abs(X_shifted) ** 2)

# ===== PART 4: Plot the Frequency Spectrum =====

# Create frequency axis from -500 kHz to +500 kHz, display in MHz
f = np.linspace(sample_rate / -2, sample_rate / 2, N) / 1e6

# Plot the magnitude spectrum
plt.plot(f, X_mag)

# Mark the peak with a red X (this should be at 0.2 MHz = 200 kHz)
plt.plot(f[np.argmax(X_mag)], np.max(X_mag), 'rx')

# Add grid for easier reading
plt.grid()

# Label the x-axis
plt.xlabel('Frequency [MHz]')

# Label the y-axis
plt.ylabel('Magnitude [dB]')

# Display the plot
plt.show()