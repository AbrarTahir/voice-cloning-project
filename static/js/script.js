let mediaRecorder;
let audioChunks = [];
let isRecording = false;

function toggleRecording() {
    if (!isRecording) {
        startRecording();
    } else {
        stopRecording();
    }
}

function startRecording() {
    navigator.mediaDevices.getUserMedia({ audio: true })
    .then(stream => {
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = e => {
            audioChunks.push(e.data);
        };

        mediaRecorder.onstop = e => {
            const blob = new Blob(audioChunks, { type: "audio/wav" });
            uploadRecording(blob);
        };

        mediaRecorder.start();
        isRecording = true;
        document.getElementById("recordBtn").innerText = "⛔ Stop Recording";
        document.getElementById("recordStatus").innerText = "Recording...";
    });
}

function stopRecording() {
    mediaRecorder.stop();
    isRecording = false;
    document.getElementById("recordBtn").innerText = "🎤 Start Recording";
    document.getElementById("recordStatus").innerText = "Processing audio...";
}

function uploadRecording(blob) {
    let formData = new FormData();
    formData.append("voice", blob, "recorded.wav");

    fetch("/upload_voice", {
        method: "POST",
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById("recordStatus").innerText = data.message;
    });
}

function generateVoice() {
    let text = document.getElementById("textInput").value;
    document.getElementById("status").innerText = "Generating voice...";

    fetch("/speak", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text })
    })
    .then(res => res.json())
    .then(data => {
        if (data.audio) {
            document.getElementById("audioPlayer").src = "/" + data.audio;
            document.getElementById("status").innerText = "Done!";
        }
    });
}