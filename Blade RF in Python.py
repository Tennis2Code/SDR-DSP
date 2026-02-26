"""
BladeRF Python API - Simple Simulation
Study these to understand the basic algorithms

==============================================================================
WHAT THIS CODE DOES:
==============================================================================
Simulates a BladeRF 2.0 SDR without hardware so you can learn the API.

BLADERF VS USRP:
- BladeRF: $650, 2 RX/TX channels, 47 MHz - 6 GHz, up to 61 MHz bandwidth
- Uses same AD9361 chip as USRP B210 and PlutoSDR
- Very similar performance to those SDRs

MAIN CONCEPTS:
1. SETUP - Configure sample rate, frequency, gain, bandwidth
2. SYNC CONFIG - Set up streaming buffers (how data flows)
3. RECEIVING - Read IQ samples in a loop until you have enough
4. TRANSMITTING - Write IQ samples to the SDR in a loop
5. BUFFER SIZE - Data comes in chunks (like 1024 samples at a time)

ALGORITHM PATTERN:
  Configure SDR → Setup sync → Enable channel → Loop (rx/tx) → Disable

KEY DIFFERENCE FROM USRP:
- BladeRF uses a LOOP to receive/transmit chunks
- USRP's convenience functions hide this loop
- BladeRF gives you more control over the streaming process

==============================================================================
"""

import numpy as np
import matplotlib.pyplot as plt

# ============================================================================
# SIMULATED BLADERF CLASS
# ============================================================================
"""
This simulates the _bladerf.BladeRF() object.
In real code: from bladerf import _bladerf; sdr = _bladerf.BladeRF()
"""


class SimulatedBladeRF:
    """Simulates a BladeRF 2.0 SDR"""

    def __init__(self):
        print("BladeRF initialized")
        self.sample_rate = 10e6
        self.center_freq = 100e6
        self.gain = 50
        self.bandwidth = 5e6

    def Channel(self, channel_type):
        """Create a channel object (RX or TX)"""
        return SimulatedChannel(self, channel_type)

    def sync_config(self, layout, fmt, num_buffers, buffer_size, num_transfers, stream_timeout):
        """
        Configure the streaming system

        WHAT THIS DOES:
        Sets up HOW data flows between the SDR and computer

        PARAMETERS:
        - layout: RX_X1 (1 channel) or RX_X2 (2 channels)
        - fmt: SC16_Q11 (16-bit integers, 12-bit ADC)
        - num_buffers: How many buffers to allocate (16 is typical)
        - buffer_size: Size of each buffer in samples (8192 typical)
        - num_transfers: USB transfers in flight (8 typical)
        - stream_timeout: Timeout in ms (3500 typical)

        Think of it like setting up a conveyor belt system
        """
        print(f"Sync config: buffers={num_buffers}, buffer_size={buffer_size}")

    def sync_rx(self, buf, num_samples):
        """
        Receive samples into buffer
        This is called repeatedly in a loop
        """
        # Simulate receiving data
        pass

    def sync_tx(self, buf, num_samples):
        """
        Transmit samples from buffer
        This is called repeatedly in a loop
        """
        print(f"Transmitted {num_samples} samples")


class SimulatedChannel:
    """Simulates a BladeRF channel (RX or TX)"""

    def __init__(self, sdr, channel_type):
        self.sdr = sdr
        self.channel_type = channel_type
        self.enabled = False
        self.frequency = 100e6
        self.sample_rate = 10e6
        self.bandwidth = 5e6
        self.gain = 50
        self.gain_mode = "Manual"

        # Fake ranges
        self.sample_rate_range = "520 kHz to 61.44 MHz"
        self.bandwidth_range = "200 kHz to 56 MHz"
        self.frequency_range = "70 MHz to 6 GHz"
        self.gain_modes = ["Manual", "Fast AGC", "Slow AGC", "Hybrid AGC"]

    @property
    def enable(self):
        return self.enabled

    @enable.setter
    def enable(self, value):
        self.enabled = value
        if value:
            print(f"Channel enabled")
        else:
            print(f"Channel disabled")


# ============================================================================
# EXAMPLE 1: Basic Setup and Info
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Get information about the BladeRF (version, capabilities, ranges)

ALGORITHM:
1. Create BladeRF object
2. Create channel object
3. Query information (sample rate range, gain range, etc.)

This tells you what your hardware can do.
"""

print("\n" + "=" * 70)
print("EXAMPLE 1: Basic Setup and Info")
print("=" * 70)

sdr = SimulatedBladeRF()
rx_ch = sdr.Channel("RX0")

print("\nDevice Capabilities:")
print(f"  Sample rate range: {rx_ch.sample_rate_range}")
print(f"  Bandwidth range: {rx_ch.bandwidth_range}")
print(f"  Frequency range: {rx_ch.frequency_range}")
print(f"  Gain modes: {rx_ch.gain_modes}")
print(f"  Manual gain range: -15 to 60 dB")

print("\nKey Points:")
print("  - bandwidth = filter width (usually sample_rate/2)")
print("  - Gain modes: Manual (you control) or AGC (automatic)")
print("  - Format is always SC16_Q11 (16-bit ints, 12-bit ADC)")

# ============================================================================
# EXAMPLE 2: Configure SDR Parameters
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Set the main parameters: frequency, sample rate, gain, bandwidth

ALGORITHM:
1. Set frequency (what to tune to)
2. Set sample rate (how fast to sample)
3. Set bandwidth (filter width)
4. Set gain mode (Manual or AGC)
5. Set gain value (if manual mode)

PARAMETERS EXPLAINED:
- sample_rate: 10 MHz = 10 million samples/sec = 10 MHz bandwidth
- center_freq: 100 MHz = tune to 100 MHz
- bandwidth: sample_rate/2 = 5 MHz (filter width)
- gain: 50 dB (mid-range, -15 to 60 dB available)
"""

print("\n" + "=" * 70)
print("EXAMPLE 2: Configure SDR Parameters")
print("=" * 70)

# Parameters
sample_rate = 10e6  # 10 MHz
center_freq = 100e6  # 100 MHz
gain = 50  # dB
num_samples = int(1e6)  # 1 million samples

# Apply settings to channel
rx_ch.frequency = center_freq
rx_ch.sample_rate = sample_rate
rx_ch.bandwidth = sample_rate / 2  # Filter bandwidth
rx_ch.gain_mode = "Manual"
rx_ch.gain = gain

print(f"\nConfigured:")
print(f"  Frequency: {center_freq / 1e6:.1f} MHz")
print(f"  Sample rate: {sample_rate / 1e6:.1f} MHz")
print(f"  Bandwidth: {sample_rate / 2 / 1e6:.1f} MHz")
print(f"  Gain: {gain} dB (Manual mode)")

# ============================================================================
# EXAMPLE 3: Receive Samples
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Receive IQ samples from the BladeRF in CHUNKS using a loop.

ALGORITHM (STEP BY STEP):
1. Configure SDR (frequency, rate, gain)
2. Setup sync config (buffering system)
3. Create receive buffer (where chunks go temporarily)
4. Enable RX channel
5. LOOP:
   - Read chunk into buffer (e.g., 1024 samples)
   - Convert from int16 to complex float
   - Store in main array
   - Repeat until we have all samples
6. Disable RX channel

KEY CONCEPT - CHUNKING:
We don't get all 1 million samples at once!
We get them in small chunks (1024 samples at a time)
Like filling a bucket with a cup - more control, more work

WHY LOOP?
- Prevents buffer overflows
- Gives you control over each chunk
- Can process data in real-time as it comes in

DATA FORMAT:
- Received as int16 (16-bit integers)
- Converted to complex64 (floating point)
- Scaled from -2048...2048 to -1.0...1.0
"""

print("\n" + "=" * 70)
print("EXAMPLE 3: Receive Samples")
print("=" * 70)

sdr = SimulatedBladeRF()
rx_ch = sdr.Channel("RX0")

# Configure
sample_rate = 10e6
center_freq = 100e6
gain = 50
num_samples = int(1e6)

rx_ch.frequency = center_freq
rx_ch.sample_rate = sample_rate
rx_ch.bandwidth = sample_rate / 2
rx_ch.gain_mode = "Manual"
rx_ch.gain = gain

# STEP 1: Setup synchronous stream (buffering system)
sdr.sync_config(
    layout="RX_X1",  # Single RX channel
    fmt="SC16_Q11",  # 16-bit ints, 12-bit ADC
    num_buffers=16,  # Number of buffers
    buffer_size=8192,  # Size of each buffer
    num_transfers=8,  # USB transfers
    stream_timeout=3500  # Timeout in ms
)

# STEP 2: Create receive buffer (temporary storage for chunks)
bytes_per_sample = 4  # int16 I + int16 Q = 4 bytes
buf = bytearray(1024 * bytes_per_sample)  # Buffer for 1024 samples

print("\nStarting receive...")
rx_ch.enable = True

# STEP 3: Receive loop (get data in chunks)
x = np.zeros(num_samples, dtype=np.complex64)  # Final storage
num_samples_read = 0

while True:
    # Check if we're done
    if num_samples_read >= num_samples:
        break

    # How many samples to read this iteration?
    num = min(len(buf) // bytes_per_sample, num_samples - num_samples_read)

    # SIMULATE: Read chunk into buffer (in real code: sdr.sync_rx(buf, num))
    # Generate fake samples
    t = np.arange(num) / sample_rate + (num_samples_read / sample_rate)
    signal = 0.3 * np.exp(2j * np.pi * 10e3 * t)  # 10 kHz tone
    noise = 0.1 * (np.random.randn(num) + 1j * np.random.randn(num))
    samples = signal + noise

    # In real code, you'd convert from int16:
    # samples = np.frombuffer(buf, dtype=np.int16)
    # samples = samples[0::2] + 1j * samples[1::2]  # I + jQ
    # samples /= 2048.0  # Scale to -1 to 1

    # Store in main array
    x[num_samples_read:num_samples_read + num] = samples[0:num]
    num_samples_read += num

    # Progress indicator
    if num_samples_read % 100000 == 0:
        print(f"  Received {num_samples_read}/{num_samples} samples...")

print("Stopping receive")
rx_ch.enable = False

print(f"\nFirst 10 samples: {x[0:10]}")
print(f"Max value: {np.max(np.abs(x)):.3f}")
print("  If max is close to 1.0, you're overloading the ADC!")
print("  Ideal max: 0.5 to 0.8")

# Visualize with spectrogram
fft_size = 2048
num_rows = len(x) // fft_size
spectrogram = np.zeros((num_rows, fft_size))

for i in range(num_rows):
    spectrogram[i, :] = 10 * np.log10(
        np.abs(np.fft.fftshift(np.fft.fft(x[i * fft_size:(i + 1) * fft_size]))) ** 2
    )

plt.figure(figsize=(12, 6))
extent = [
    (center_freq - sample_rate / 2) / 1e6,  # Left freq
    (center_freq + sample_rate / 2) / 1e6,  # Right freq
    len(x) / sample_rate,  # Bottom time
    0  # Top time
]
plt.imshow(spectrogram, aspect='auto', extent=extent, cmap='viridis')
plt.colorbar(label='Power (dB)')
plt.xlabel("Frequency (MHz)")
plt.ylabel("Time (s)")
plt.title("Spectrogram")
plt.savefig('/home/claude/bladerf_receive.png', dpi=150, bbox_inches='tight')
print("\n✓ Saved: bladerf_receive.png\n")
plt.close()

# ============================================================================
# EXAMPLE 4: Transmit Samples
# ============================================================================
"""
WHAT'S HAPPENING:
-----------------
Generate a signal and transmit it through the BladeRF.

ALGORITHM:
1. Generate IQ samples (create your signal)
2. Scale to int16 range (-2048 to +2048 for 12-bit DAC)
3. Convert to bytes
4. Configure TX channel
5. Setup sync config
6. Enable TX channel
7. LOOP: Write samples repeatedly
8. Disable TX channel

TRANSMIT SIGNAL:
We generate a 1 MHz tone (sine wave) and transmit it at 100 MHz.
If you receive on another SDR tuned to 100 MHz, you'll see a spike at 101 MHz.

WHY SCALE TO 2048?
BladeRF uses a 12-bit DAC:
  - 12 bits = -2048 to +2047
  - We generate -1 to +1, then multiply by 2048
  - This fills the DAC's range

SAFETY:
- Start with LOW gain (0 dB)
- Always connect an antenna (prevents damage)
- Slowly increase gain if needed
"""

print("=" * 70)
print("EXAMPLE 4: Transmit Samples")
print("=" * 70)

sdr = SimulatedBladeRF()
tx_ch = sdr.Channel("TX0")

# Parameters
sample_rate = 10e6
center_freq = 100e6
gain = 0  # START LOW! 0 dB, then increase slowly
num_samples = int(1e6)
repeat = 30  # How many times to repeat the signal

print(f"\nTransmission duration: {num_samples / sample_rate * repeat:.1f} seconds")

# STEP 1: Generate IQ samples (1 MHz tone)
t = np.arange(num_samples) / sample_rate
f_tone = 1e6  # 1 MHz tone
samples = np.exp(1j * 2 * np.pi * f_tone * t)  # Complex sinusoid

# STEP 2: Scale to DAC range (-2048 to +2048)
samples = samples.astype(np.complex64)
samples *= 2048.0  # Scale for 12-bit DAC

# STEP 3: Convert to int16 and then bytes
samples = samples.view(np.int16)  # Reinterpret as int16
buf = samples.tobytes()  # Convert to bytes for transmission

# Configure TX channel
tx_ch.frequency = center_freq
tx_ch.sample_rate = sample_rate
tx_ch.bandwidth = sample_rate / 2
tx_ch.gain = gain

# Setup sync config
sdr.sync_config(
    layout="TX_X1",
    fmt="SC16_Q11",
    num_buffers=16,
    buffer_size=8192,
    num_transfers=8,
    stream_timeout=3500
)

print(f"\nConfigured:")
print(f"  Frequency: {center_freq / 1e6:.1f} MHz")
print(f"  Tone offset: {f_tone / 1e6:.1f} MHz")
print(f"  Transmit at: {(center_freq + f_tone) / 1e6:.1f} MHz")
print(f"  Gain: {gain} dB (LOW - be careful!)")

print("\nStarting transmit...")
tx_ch.enable = True

# STEP 4: Transmit loop (repeat the signal)
repeats_remaining = repeat - 1
while True:
    # In real code: sdr.sync_tx(buf, num_samples)
    sdr.sync_tx(buf, num_samples)

    if repeats_remaining > 0:
        repeats_remaining -= 1
        if repeats_remaining % 5 == 0:
            print(f"  Repeats remaining: {repeats_remaining}")
    else:
        break

print("Stopping transmit")
tx_ch.enable = False

# Visualize what we transmitted
plt.figure(figsize=(12, 4))

samples_to_plot = samples.view(np.complex64)[:200]  # First 200 samples

plt.subplot(1, 3, 1)
plt.plot(np.real(samples_to_plot), 'b.-', markersize=3)
plt.title('I (Real) - Transmitted')
plt.xlabel('Sample')
plt.ylabel('Amplitude')
plt.grid(True, alpha=0.3)

plt.subplot(1, 3, 2)
plt.plot(np.imag(samples_to_plot), 'r.-', markersize=3)
plt.title('Q (Imaginary) - Transmitted')
plt.xlabel('Sample')
plt.ylabel('Amplitude')
plt.grid(True, alpha=0.3)

plt.subplot(1, 3, 3)
plt.plot(np.abs(samples_to_plot), 'g.-', markersize=3)
plt.title('Magnitude - Transmitted')
plt.xlabel('Sample')
plt.ylabel('Amplitude')
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('/home/claude/bladerf_transmit.png', dpi=150, bbox_inches='tight')
print("\n✓ Saved: bladerf_transmit.png\n")
plt.close()

print("\n" + "=" * 70)
print("ALL EXAMPLES COMPLETE!")
print("=" * 70)
print("\nKey Takeaways:")
print("  1. BladeRF uses CHUNKED streaming (loop to get/send data)")
print("  2. Data comes as int16, scale to -1...1 for processing")
print("  3. Buffer size typically 1024 or 8192 samples")
print("  4. Always enable channel before rx/tx, disable after")
print("  5. Start with LOW TX gain and increase slowly!")
print("\nFiles created:")
print("  - bladerf_receive.png")
print("  - bladerf_transmit.png")