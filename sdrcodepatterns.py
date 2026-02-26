"""
SDR Code Comparison - All 5 SDRs Side by Side
Detailed comments explain what each line does

==============================================================================
STUDY GUIDE:
==============================================================================
This file shows the EXACT code pattern for all 5 SDRs.
Read each section to understand the differences.

COMPLEXITY RANKING (Easiest → Hardest):
1. RTL-SDR     - One function call
2. PlutoSDR    - One function call (network-based)
3. HackRF      - Callback functions
4. BladeRF     - Manual chunked loop
5. USRP        - Full streaming API

THE BIG DIFFERENCE:
- Simple SDRs (RTL-SDR, PlutoSDR): API does the work, you process signal
- Complex SDRs (HackRF, BladeRF, USRP): You manage data flow, more control

==============================================================================
"""

# ============================================================================
# EXAMPLE 1: RTL-SDR (Simplest - $30)
# ============================================================================
"""
RTL-SDR PATTERN: ONE FUNCTION CALL

WHAT MAKES IT SIMPLE:
- Just call read_samples() and you're done
- No loops, no buffers to manage
- No callbacks, no streaming setup
- Perfect for beginners

USE CASE:
- Learning SDR basics
- FM radio, ADS-B, weather satellites
- Spectrum analysis

LIMITATIONS:
- Receive only (no transmit)
- 8-bit ADC (lower quality)
- Up to 2.4 MHz bandwidth
"""


def rtlsdr_example():
    """
    RTL-SDR: The Simplest Way to Get Samples
    """
    from rtlsdr import RtlSdr

    # STEP 1: Create RTL-SDR object
    # This initializes the dongle and prepares it for use
    sdr = RtlSdr()

    # STEP 2: Configure parameters
    # These are the 3 main settings you always need
    sdr.sample_rate = 2.4e6  # How fast to sample (2.4 MHz)
    sdr.center_freq = 100e6  # What frequency to tune to (100 MHz)
    sdr.gain = 49.6  # Amplification (0-50 dB typically)

    # STEP 3: ONE FUNCTION CALL - Get all your samples!
    # This is it - one line to receive 256,000 samples
    # No loops, no callbacks, no buffers to manage
    # Returns numpy array of complex samples (already scaled -1 to +1)
    samples = sdr.read_samples(256000)

    # STEP 4: Always close when done
    # Prevents RTL-SDR from glitching and needing unplug/replug
    sdr.close()

    print(f"RTL-SDR: Received {len(samples)} samples")
    return samples


# ============================================================================
# EXAMPLE 2: PlutoSDR (Simple - $200)
# ============================================================================
"""
PLUTOSDR PATTERN: ONE FUNCTION CALL (Network-based)

WHAT MAKES IT SIMPLE:
- Also just one function call: sdr.rx()
- Similar to RTL-SDR in simplicity
- BUT can also transmit!

KEY DIFFERENCE FROM RTL-SDR:
- Network connection (even over USB, it appears as IP device)
- Must use int() for all frequencies and rates
- Set buffer_size BEFORE calling rx()
- Can do full duplex (TX and RX at same time)

USE CASE:
- Learning TX and RX
- GNU Radio projects
- Education
- Portable communications

ADVANTAGES OVER RTL-SDR:
- Can transmit
- 12-bit ADC/DAC (better quality)
- Up to 20 MHz bandwidth (56 MHz hacked)
"""


def plutosdr_example():
    """
    PlutoSDR: Simple Like RTL-SDR But Can Transmit
    """
    import adi

    # STEP 1: Connect to PlutoSDR
    # Uses IP address even when connected via USB
    # Default is 192.168.2.1 for USB connection
    sdr = adi.Pluto("ip:192.168.2.1")

    # STEP 2: Configure parameters
    # IMPORTANT: Must use int() for sample_rate and frequencies!
    sdr.sample_rate = int(2.4e6)  # Sample rate (MUST be int!)
    sdr.rx_lo = int(100e6)  # RX frequency - "LO" = Local Oscillator (MUST be int!)
    sdr.rx_buffer_size = 256000  # How many samples rx() will return

    # STEP 3: Set gain mode and gain value
    # Can use 'manual', 'slow_attack', or 'fast_attack' AGC
    sdr.gain_control_mode_chan0 = 'manual'
    sdr.rx_hardwaregain_chan0 = 50  # -3 to 71 dB

    # STEP 4: ONE FUNCTION CALL - Get samples!
    # Returns rx_buffer_size samples as numpy array
    # Just like RTL-SDR, very simple!
    samples = sdr.rx()

    # STEP 5: Cleanup (optional but recommended)
    # Destroys the receive buffer
    sdr.tx_destroy_buffer()

    print(f"PlutoSDR: Received {len(samples)} samples")
    return samples


# ============================================================================
# EXAMPLE 3: HackRF One (Medium - $350)
# ============================================================================
"""
HACKRF PATTERN: CALLBACK FUNCTIONS

WHAT MAKES IT DIFFERENT:
- Uses CALLBACKS instead of direct function calls
- YOU provide a function, HackRF calls it with data
- Data comes in chunks asynchronously
- Good for real-time processing

THE CALLBACK PATTERN:
1. You define a function that processes data
2. You pass that function to start_rx()
3. HackRF calls your function repeatedly with chunks
4. Your function returns 0 to continue, non-zero to stop

WHY CALLBACKS?
- Real-time processing as data arrives
- Memory efficient (no huge buffer)
- Can react to signal conditions
- More control than "get all samples at once"

USE CASE:
- RF security/pentesting
- Spectrum scanning (widest range 1MHz-6GHz)
- Replay attacks
- Real-time signal processing

UNIQUE FEATURES:
- Widest frequency range (no gaps!)
- Half duplex (TX OR RX, not both)
- Two-stage gain (LNA + VGA)
- Open source hardware
"""


def hackrf_example():
    """
    HackRF: Callback Pattern - Data Comes TO You
    """
    import hackrf
    import numpy as np

    # Storage for samples (callback needs to access this)
    # In real code, you might process in callback instead of storing
    all_samples = []

    # STEP 1: Define callback function
    # This is the function HackRF will call with each data chunk
    def callback(hackrf_transfer):
        """
        Callback gets called repeatedly by HackRF

        Args:
            hackrf_transfer: Object with .buffer attribute containing samples

        Returns:
            0 = continue receiving
            non-zero = stop receiving
        """
        # Extract samples from buffer
        # Buffer is 8-bit interleaved I/Q bytes: I, Q, I, Q, I, Q...
        samples = np.frombuffer(hackrf_transfer.buffer, dtype=np.int8)

        # Convert from interleaved bytes to complex samples
        # Even indices (0, 2, 4...) = I (in-phase)
        # Odd indices (1, 3, 5...) = Q (quadrature)
        i_samples = samples[0::2]  # Every other starting at 0
        q_samples = samples[1::2]  # Every other starting at 1
        complex_samples = i_samples + 1j * q_samples

        # Normalize from 8-bit range (-128 to 127) to float (-1 to 1)
        complex_samples = complex_samples / 128.0

        # Store samples (or process them here)
        all_samples.extend(complex_samples)

        # Stop condition: have we received enough?
        if len(all_samples) >= 256000:
            return 1  # Non-zero = stop receiving

        return 0  # Zero = keep receiving

    # STEP 2: Create HackRF object
    sdr = hackrf.HackRF()

    # STEP 3: Configure parameters
    sdr.sample_rate = 2.4e6
    sdr.center_freq = 100e6

    # HackRF has TWO gains (unique feature)
    sdr.lna_gain = 16  # Low Noise Amplifier: 0, 8, 16, 24, 32, 40 dB (steps of 8)
    sdr.vga_gain = 20  # Variable Gain Amplifier: 0-62 dB (even numbers)
    # Total gain = LNA + VGA = 16 + 20 = 36 dB

    # STEP 4: Start receiving - pass YOUR callback function
    # HackRF will call your callback repeatedly with data chunks
    # This blocks until callback returns non-zero
    sdr.start_rx(callback)

    # STEP 5: Stop and cleanup
    sdr.stop_rx()
    sdr.close()

    print(f"HackRF: Received {len(all_samples)} samples via callbacks")
    return np.array(all_samples)


# ============================================================================
# EXAMPLE 4: BladeRF 2.0 (Complex - $650)
# ============================================================================
"""
BLADERF PATTERN: MANUAL CHUNKED LOOP

WHAT MAKES IT COMPLEX:
- You manually loop to receive chunks
- You manage buffers yourself
- You control when stream starts/stops
- More setup required

THE CHUNKED LOOP PATTERN:
1. Setup sync config (buffering system)
2. Create receive buffer
3. Enable channel
4. LOOP: Read chunk → convert → store → repeat
5. Disable channel

WHY SO COMPLEX?
- More control over data flow
- Better for high bandwidth (up to 61 MHz)
- Supports multiple channels (2 RX + 2 TX)
- You decide buffer sizes and timing

USE CASE:
- LTE/5G base station
- Wideband applications
- Dual-channel projects
- When you need >20 MHz bandwidth

ADVANTAGES:
- 2 TX + 2 RX channels
- Up to 61 MHz bandwidth
- Same AD9361 chip as USRP B210
- Good RF performance
"""


def bladerf_example():
    """
    BladeRF: Manual Loop - You Control Everything
    """
    from bladerf import _bladerf
    import numpy as np

    # STEP 1: Create BladeRF object and channel
    sdr = _bladerf.BladeRF()
    rx_ch = sdr.Channel(_bladerf.CHANNEL_RX(0))  # RX channel 0

    # STEP 2: Configure channel parameters
    rx_ch.sample_rate = 2.4e6
    rx_ch.frequency = 100e6
    rx_ch.gain = 50
    rx_ch.bandwidth = 2.4e6 / 2  # Filter bandwidth (usually sample_rate/2)

    # STEP 3: Setup synchronous streaming (buffering system)
    # This configures HOW data flows from SDR to computer
    sdr.sync_config(
        layout=_bladerf.ChannelLayout.RX_X1,  # Single RX channel
        fmt=_bladerf.Format.SC16_Q11,  # 16-bit ints, 12-bit ADC
        num_buffers=16,  # Number of buffers to allocate
        buffer_size=8192,  # Size of each buffer
        num_transfers=8,  # USB transfers in flight
        stream_timeout=3500  # Timeout in ms
    )

    # STEP 4: Create receive buffer
    # Buffer for receiving chunks (1024 samples at a time)
    # 4 bytes per sample (int16 I + int16 Q)
    bytes_per_sample = 4
    buf = bytearray(1024 * bytes_per_sample)

    # STEP 5: Enable the receive channel
    # This starts the hardware receiving
    rx_ch.enable = True

    # STEP 6: MANUAL LOOP - Receive chunks one at a time
    # We want 256,000 total samples, receiving 1024 at a time
    samples = np.zeros(256000, dtype=np.complex64)
    num_read = 0

    while num_read < 256000:
        # Read 1024 samples into buffer
        sdr.sync_rx(buf, 1024)

        # Convert buffer from int16 to complex samples
        # Buffer format: int16, int16, int16, int16... (I, Q, I, Q...)
        chunk = np.frombuffer(buf, dtype=np.int16)

        # Separate I and Q, combine to complex
        chunk = chunk[0::2] + 1j * chunk[1::2]

        # Scale from 12-bit range (-2048 to 2047) to float (-1 to 1)
        chunk /= 2048.0

        # Store this chunk in our main array
        samples[num_read:num_read + 1024] = chunk
        num_read += 1024

    # STEP 7: Disable channel (stop receiving)
    rx_ch.enable = False

    print(f"BladeRF: Received {len(samples)} samples via manual loop")
    return samples


# ============================================================================
# EXAMPLE 5: USRP B210 (Most Complex - $1,500)
# ============================================================================
"""
USRP PATTERN: FULL STREAMING API

WHAT MAKES IT MOST COMPLEX:
- Explicit stream start/stop commands
- Metadata handling
- Multi-channel support built-in
- Most configuration options
- Professional-grade control

THE STREAMING API PATTERN:
1. Configure radio parameters
2. Setup stream arguments (format, channels)
3. Get streamer object
4. Issue START stream command
5. LOOP: Receive into buffer → process → repeat
6. Issue STOP stream command

WHY SO COMPLEX?
- Maximum control and flexibility
- Professional features (10 MHz + PPS sync)
- Multi-USRP synchronization
- Precise timing control
- Metadata for error checking

USE CASE:
- Research labs
- MIMO systems (multiple synchronized radios)
- Direction finding (TDOA)
- Phased arrays
- Wireless protocol development (5G, LTE, WiFi)

ADVANTAGES:
- Best synchronization (can sync multiple USRPs)
- Precise timing (nanosecond-level)
- Professional support
- Highest quality components
- Can use with GPSDO
"""


def usrp_example():
    """
    USRP: Full Streaming API - Maximum Control
    """
    import uhd
    import numpy as np

    # STEP 1: Create USRP object
    usrp = uhd.usrp.MultiUSRP()

    # STEP 2: Configure radio parameters
    # Unlike others, each parameter is set with separate function
    usrp.set_rx_rate(2.4e6, 0)  # Sample rate, channel 0

    # Frequency tuning uses tune_request object
    # This gives finer control over LO vs DSP tuning
    usrp.set_rx_freq(uhd.libpyuhd.types.tune_request(100e6), 0)

    usrp.set_rx_gain(50, 0)  # Gain in dB, channel 0

    # STEP 3: Setup stream arguments
    # Define data format for CPU and over-the-wire
    st_args = uhd.usrp.StreamArgs(
        "fc32",  # CPU format: complex float32 (np.complex64)
        "sc16"  # Over-wire format: 16-bit ints (saves USB bandwidth)
    )
    st_args.channels = [0]  # Use channel 0 (can do [0,1] for dual channel)

    # STEP 4: Create metadata object and get streamer
    # Metadata will contain error info and timing data
    metadata = uhd.types.RXMetadata()
    streamer = usrp.get_rx_stream(st_args)

    # Create receive buffer (2D because API supports multi-channel)
    # Format: (num_channels, buffer_size)
    recv_buffer = np.zeros((1, 1000), dtype=np.complex64)

    # STEP 5: Start streaming - Issue START command
    # This is different from BladeRF's enable - more explicit control
    stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.start_cont)
    stream_cmd.stream_now = True  # Start immediately
    streamer.issue_stream_cmd(stream_cmd)

    # STEP 6: LOOP - Receive chunks
    # We want 256,000 samples total, receiving 1000 at a time
    samples = np.zeros(256000, dtype=np.complex64)

    for i in range(256):  # 256 iterations × 1000 samples = 256,000
        # Receive into buffer with metadata
        # Metadata contains error codes, timestamps, etc.
        streamer.recv(recv_buffer, metadata)

        # Extract samples from 2D buffer
        # recv_buffer[0] gets channel 0's data
        samples[i * 1000:(i + 1) * 1000] = recv_buffer[0]

        # Optional: Check for errors in metadata
        # if metadata.error_code != uhd.types.RXMetadataErrorCode.none:
        #     print("Error in receive!")

    # STEP 7: Stop streaming - Issue STOP command
    # Must explicitly stop the stream
    stream_cmd = uhd.types.StreamCMD(uhd.types.StreamMode.stop_cont)
    streamer.issue_stream_cmd(stream_cmd)

    print(f"USRP: Received {len(samples)} samples via streaming API")
    return samples


# ============================================================================
# COMPARISON SUMMARY
# ============================================================================

def print_comparison():
    """
    Print a summary of the differences
    """
    print("\n" + "=" * 70)
    print("SDR CODE PATTERN COMPARISON")
    print("=" * 70)

    print("\n1. RTL-SDR ($30)")
    print("   Pattern: samples = sdr.read_samples(N)")
    print("   Lines of code: ~10")
    print("   Complexity: ⭐ (Easiest)")
    print("   Best for: Learning, receive-only applications")

    print("\n2. PlutoSDR ($200)")
    print("   Pattern: samples = sdr.rx()")
    print("   Lines of code: ~12")
    print("   Complexity: ⭐⭐ (Easy)")
    print("   Best for: Learning TX/RX, education")

    print("\n3. HackRF One ($350)")
    print("   Pattern: sdr.start_rx(callback_function)")
    print("   Lines of code: ~20")
    print("   Complexity: ⭐⭐⭐ (Medium)")
    print("   Best for: Real-time processing, RF security")

    print("\n4. BladeRF 2.0 ($650)")
    print("   Pattern: while loop with sdr.sync_rx(buf, n)")
    print("   Lines of code: ~30")
    print("   Complexity: ⭐⭐⭐⭐ (Complex)")
    print("   Best for: High bandwidth, dual-channel apps")

    print("\n5. USRP B210 ($1,500)")
    print("   Pattern: streamer.issue_stream_cmd() + loop")
    print("   Lines of code: ~35")
    print("   Complexity: ⭐⭐⭐⭐⭐ (Most Complex)")
    print("   Best for: Research, MIMO, multi-device sync")

    print("\n" + "=" * 70)
    print("KEY INSIGHT:")
    print("=" * 70)
    print("Simple SDRs (RTL-SDR, PlutoSDR):")
    print("  → You focus on SIGNAL PROCESSING")
    print("  → API handles complexity")
    print("\nComplex SDRs (HackRF, BladeRF, USRP):")
    print("  → You focus on DATA FLOW MANAGEMENT")
    print("  → More control, more responsibility")
    print("=" * 70 + "\n")


# ============================================================================
# MAIN - Run All Examples
# ============================================================================

if __name__ == "__main__":
    print("SDR Code Comparison - All 5 Patterns")
    print("=" * 70)
    print("This file shows the code structure for all 5 SDRs.")
    print("Read the comments to understand the differences.")
    print("=" * 70 + "\n")

    # Print the comparison summary
    print_comparison()

    print("\nNOTE: These are code structure examples.")
    print("To run actual code, use the individual simulation files:")
    print("  - rtlsdr_simple.py")
    print("  - plutosdr_simple.py")
    print("  - hackrf_simple.py")
    print("  - bladerf_simple.py")
    print("  - usrp_simple.py")