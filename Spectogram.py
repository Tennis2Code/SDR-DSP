import numpy as np
import matplotlib.pyplot as plt

# SPectrogram should show how the frequencies change over time
# stronger, brighter the signal the more dB
#For the entire 1 second recording, there's a constant 50 kHz tone with some background noise.
# Set the sampling rate to 1 MHz (1 million samples per second)
sample_rate = 1e6

# Create a time vector with 1,024,000 points, spanning about 1.024 seconds
t = np.arange(1024 * 1000) / sample_rate

# Set the frequency of the tone to 50 kHz (50,000 Hz)
f = 50e3

# Generate a 50 kHz sine wave and add random noise (0.2 = 20% noise level)
x = np.sin(2 * np.pi * f * t) + 0.2 * np.random.randn(len(t))

# Set how many samples to use for each FFT calculation
fft_size = 1024

# Calculate how many complete chunks of 1024 samples fit in our signal
num_rows = len(x) // fft_size

# Create an empty 2D array to store the spectrogram (rows = time, columns = frequency)
spectrogram = np.zeros((num_rows, fft_size))

# Loop through each time chunk
for i in range(num_rows):
    # Extract one chunk of 1024 samples starting at position i*1024
    chunk = x[i * fft_size:(i + 1) * fft_size]

    # Compute the FFT of this chunk
    fft_result = np.fft.fft(chunk)

    # Shift zero frequency to the center (so negative frequencies are on left)
    fft_shifted = np.fft.fftshift(fft_result)

    # Calculate the magnitude (absolute value)
    magnitude = np.abs(fft_shifted)

    # Square it to get power
    power = magnitude ** 2

    # Convert to decibels (dB) for better visualization
    power_db = 10 * np.log10(power)

    # Store this row in the spectrogram
    spectrogram[i, :] = power_db

# Display the spectrogram as a 2D image (color represents power in dB)
plt.imshow(spectrogram, aspect='auto', extent=[sample_rate / -2 / 1e6, sample_rate / 2 / 1e6, len(x) / sample_rate, 0])

# Label the x-axis as frequency in MHz
plt.xlabel("Frequency [MHz]")

# Label the y-axis as time in seconds
plt.ylabel("Time [s]")

# Display the plot
plt.show()