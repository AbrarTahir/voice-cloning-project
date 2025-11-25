import sounddevice as sd
import soundfile as sf
import os

def record_voice(filename="voice_samples/recorded.wav", duration=5, samplerate=44100):
    os.makedirs("voice_samples", exist_ok=True)
    print(f"Recording for {duration} seconds...")
    recording = sd.rec(int(duration * samplerate), samplerate=samplerate, channels=1)
    sd.wait()
    sf.write(filename, recording, samplerate, subtype='PCM_16')
    print(f"Saved recording to {filename}")

if __name__ == "__main__":
    record_voice()
