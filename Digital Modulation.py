# Import NumPy for numerical operations
import numpy as np

# Import Matplotlib for plotting
import matplotlib.pyplot as plt

# Set the number of symbols to generate
num_symbols = 1000

# Generate random integers 0, 1, 2, or 3 (representing 2 bits each)
# These will map to the 4 QPSK constellation points
x_int = np.random.randint(0, 4, num_symbols)

# Convert integers to degrees: 0→45°, 1→135°, 2→225°, 3→315°
# These are the 4 QPSK phase positions (equally spaced around the circle)
x_degrees = x_int*360/4.0 + 45

# Convert degrees to radians (np.sin and np.cos require radians)
x_radians = x_degrees*np.pi/180.0

# Generate complex QPSK symbols using Euler's formula: e^(jθ) = cos(θ) + j*sin(θ)
# This places symbols at 45°, 135°, 225°, and 315° on the unit circle
x_symbols = np.cos(x_radians) + 1j*np.sin(x_radians)

# Plot the real part (I) vs imaginary part (Q) - this is a constellation diagram
plt.plot(np.real(x_symbols), np.imag(x_symbols), '.')

# Add grid for easier viewing
plt.grid(True)

# Display the plot
plt.show()
# Generate complex Additive White Gaussian Noise (AWGN) with unity power
# Real part: Gaussian noise, Imaginary part: Gaussian noise
# Divide by sqrt(2) to make total power = 1
n = (np.random.randn(num_symbols) + 1j*np.random.randn(num_symbols))/np.sqrt(2)

# Set the noise power level (0.01 is relatively low noise)
noise_power = 0.01

# Create received signal: clean symbols + scaled noise
# Multiply noise by sqrt(noise_power) to set its power to 0.01
r = x_symbols + n * np.sqrt(noise_power)

# Plot the noisy received symbols (constellation diagram with noise)
# You'll see 4 "clouds" of points around the ideal QPSK positions
plt.plot(np.real(r), np.imag(r), '.')

# Add grid for easier viewing
plt.grid(True)

# Display the plot
plt.show()