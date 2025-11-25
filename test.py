import soundfile as sf

# Load your file (even if corrupted or another format)
data, samplerate = sf.read("voice_samples/recorded.wav", dtype='int16')
# Save as proper PCM WAV
sf.write("voice_samples/recorded.wav", data, samplerate)
