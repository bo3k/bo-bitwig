"""bo Verb profiles: the numbers that make Plate, Room and Hall different. Shared by the builder (which writes
them into the Nitro source as tables) and reference.py. Starting points for listening, not acoustic constants.

Delay times are in ms at Size 50 %; Size scales the FDN lines and the early reflections by 0.5 .. 1.5.
"""

MODES = ["Plate", "Room", "Hall"]

# 8 FDN lines per mode: mutually incommensurate (no simple ratios), unevenly spaced
LINE_MS = [
    [23.31, 28.97, 34.71, 41.13, 48.89, 57.37, 67.61, 78.83],     # Plate: fast density, smooth sustain
    [7.31, 10.13, 13.87, 17.69, 22.27, 27.91, 34.13, 42.71],      # Room: compact late field
    [31.73, 39.11, 47.27, 56.93, 67.09, 79.31, 94.67, 112.91],    # Hall: long, spacious
]

# input diffusion: 4 series allpasses per channel (fixed lengths; Diffusion sets the coefficient)
AP_MS_L = [4.771, 3.595, 12.73, 9.307]
AP_MS_R = [4.913, 3.371, 13.21, 8.873]

# early reflections: 6 taps per channel after the pre-delay, (ms, gain); Plate has none
ER_L = [
    [(0.0, 0.0)] * 6,
    [(3.1, 0.80), (5.9, 0.62), (8.7, -0.55), (12.3, 0.45), (16.9, -0.35), (22.1, 0.28)],
    [(11.3, 0.62), (19.7, 0.55), (27.1, -0.49), (37.9, 0.42), (49.3, -0.36), (63.7, 0.30)],
]
ER_R = [
    [(0.0, 0.0)] * 6,
    [(4.3, 0.78), (7.1, 0.60), (10.3, -0.52), (13.7, 0.43), (18.7, -0.33), (24.9, 0.26)],
    [(13.9, 0.60), (22.3, 0.53), (31.7, -0.47), (41.9, 0.40), (55.1, -0.34), (69.7, 0.28)],
]

#                     Plate  Room   Hall
ER_LEVEL =           [0.0,   0.55,  0.35]   # early reflections in the wet signal
ER_LOWPASS_HZ =      [8000., 7000., 5000.]  # surface / air absorption of the reflections
HF_FACTOR =          [1.0,   0.6,   0.45]   # HF decay time relative to Tone's (Plate keeps its highs)
DIFFUSION_MAX =      [0.75,  0.55,  0.70]   # allpass coefficient at Diffusion 100 %
MOD_DEPTH_MS =       [0.30,  0.05,  0.18]   # delay modulation depth (peak)
MOD_RATE_HZ =        [0.80,  0.60,  0.40]   # base rate; each line runs at a different multiple
OUT_GAIN =           [1.0,   0.88,  1.13]   # loudness trim per mode: equal wet level for noise at ~1.7 s (reference.py)

MOD_MULT = [0.71, 0.83, 0.97, 1.09, 1.21, 1.37, 1.51, 1.67]
MOD_PHASE = [0.0, 0.39, 0.78, 0.17, 0.56, 0.95, 0.34, 0.73]   # in turns

# input injection: even lines get L, odd lines R; output vectors (orthogonal, decorrelated L/R)
IN_SIGN = [1, 1, -1, 1, 1, -1, -1, -1]
OUT_L = [1, -1, 1, 1, -1, 1, 1, -1]
OUT_R = [1, 1, -1, 1, 1, 1, -1, -1]

INPUT_HP_HZ = 30.0
