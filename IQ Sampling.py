# Import NumPy for numerical operations
import numpy as np

# Import Matplotlib for plotting
import matplotlib.pyplot as plt

# Set the sample rate to 300 samples per second
Fs = 300

# Calculate the sample period (time between samples) = 1/300 seconds
Ts = 1/Fs

# Set the number of samples to generate
N = 2048

# Create a time vector: [0, Ts, 2*Ts, 3*Ts, ..., (N-1)*Ts]
t = Ts*np.arange(N)

# Generate a complex sinusoid at 50 Hz (this is our signal)
# exp(j*2*pi*f*t) creates a rotating phasor
x = np.exp(1j*2*np.pi*50*t)

# Generate complex white noise with unity power (power = 1)
# Real part: random Gaussian noise
# Imaginary part: random Gaussian noise
# Divide by sqrt(2) to normalize power to 1
n = (np.random.randn(N) + 1j*np.random.randn(N))/np.sqrt(2)

# Set the desired noise power level to 2
noise_power = 2

# Create received signal: signal + scaled noise
# Multiply noise by sqrt(noise_power) to set its power to 2
r = x + n * np.sqrt(noise_power)

# Compute Power Spectral Density (PSD)
# Step 1: Take FFT of received signal
# Step 2: Calculate magnitude squared (power)
# Step 3: Normalize by N*Fs to get proper units (power per Hz)
PSD = np.abs(np.fft.fft(r))**2 / (N*Fs)

# Convert PSD to decibels (dB) for easier visualization
# 10*log10 converts power ratio to dB
PSD_log = 10.0*np.log10(PSD)

# Shift zero frequency to center (move DC from edges to middle)
# This puts negative frequencies on left, positive on right
PSD_shifted = np.fft.fftshift(PSD_log)

# Create frequency axis from -Fs/2 to +Fs/2 (from -150 Hz to +150 Hz)
# start = -150, stop = +150, step = Fs/N
f = np.arange(Fs/-2.0, Fs/2.0, Fs/N)

# Plot the Power Spectral Density vs Frequency
plt.plot(f, PSD_shifted)

# Label the x-axis
plt.xlabel("Frequency [Hz]")

# Label the y-axis
plt.ylabel("Magnitude [dB]")

# Add a grid for easier reading
plt.grid(True)

# Display the plot
plt.show()