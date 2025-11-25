from flask import Flask, render_template, request, jsonify, send_file
from TTS.api import TTS
import os
import uuid
import soundfile as sf
from pydub import AudioSegment


app = Flask(__name__)

# Load XTTS v2 model
print("\nLoading XTTS v2 model...")
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2").to("cpu")
print("Model loaded.\n")

# Directories
VOICE_DIR = "voice_samples"
OUTPUT_DIR = "outputs"
os.makedirs(VOICE_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload_voice", methods=["POST"])
def upload_voice():
    if "voice" not in request.files:
        return jsonify({"error": "No voice file"}), 400

    file = request.files["voice"]
    voice_path = os.path.join(VOICE_DIR, "recorded.wav")

    # Save temp file
    temp_path = os.path.join(VOICE_DIR, "temp_audio")
    file.save(temp_path)

    try:
        # Convert any format to PCM 16-bit WAV
        audio = AudioSegment.from_file(temp_path)
        audio = audio.set_channels(1).set_frame_rate(22050)  # mono, 22.05kHz
        audio.export(voice_path, format="wav", codec="pcm_s16le")
    except Exception as e:
        return jsonify({"error": f"Failed to process voice: {e}"}), 500
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    return jsonify({"message": "Voice sample saved and converted!"})


@app.route("/speak", methods=["POST"])
def speak():
    data = request.json
    text = data.get("text")
    if not text:
        return jsonify({"error": "No text provided"}), 400

    voice_path = os.path.join(VOICE_DIR, "recorded.wav")
    if not os.path.exists(voice_path):
        return jsonify({"error": "Record your voice first"}), 400

    output_path = os.path.join(OUTPUT_DIR, f"out_{uuid.uuid4()}.wav")

    try:
        tts.tts_to_file(
            text=text,
            speaker_wav=voice_path,
            language="en",
            file_path=output_path
        )
    except Exception as e:
        return jsonify({"error": f"TTS generation failed: {e}"}), 500

    return jsonify({"audio": output_path})


@app.route("/outputs/<path:filename>")
def serve_audio(filename):
    filepath = os.path.join(OUTPUT_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({"error": "File not found"}), 404
    return send_file(filepath, mimetype="audio/wav")


if __name__ == "__main__":
    app.run(debug=True)