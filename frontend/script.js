const recordButton = document.getElementById("recordButton");
const guide = document.getElementById("guide");
const lamp = document.getElementById("lamp");
let mediaRecorder;
let audioChunks = [];

// Lamp image URLs (replace with your own images)
const lampOnImage = "lamp_on.png";
const lampOffImage = "lamp_off.png";

recordButton.addEventListener("click", async () => {
    if (recordButton.textContent === "Start Recording") {
        // Start recording
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            mediaRecorder = new MediaRecorder(stream);
            audioChunks = [];

            mediaRecorder.ondataavailable = (e) => {
                audioChunks.push(e.data);
            };

            mediaRecorder.onstop = async () => {
                const audioBlob = new Blob(audioChunks, { type: "audio/wav" });
                const formData = new FormData();
                formData.append("audio", audioBlob, "temp_audio.wav");

                // Send audio to backend
                const response = await fetch("http://localhost:5000/process_audio", {
                    method: "POST",
                    body: formData,
                });
                const result = await response.json();

                // Update lamp based on lamp_state
                if (result.command === "on") {
                    lamp.src = lampOnImage;
                    guide.textContent = "Lamp turned on!";
                } else if (result.command === "off") {
                    lamp.src = lampOffImage;
                    guide.textContent = "Lamp turned off!";
                } else {
                    guide.textContent = "Unrecognized command: " + result.transcription;
                }
            };

            mediaRecorder.start();
            recordButton.textContent = "Stop Recording";
            recordButton.classList.add("recording");
            guide.textContent = "Recording... Speak now!";
        } catch (err) {
            console.error("Error accessing microphone:", err);
            guide.textContent = "Error accessing microphone.";
        }
    } else {
        // Stop recording
        mediaRecorder.stop();
        recordButton.textContent = "Start Recording";
        recordButton.classList.remove("recording");
    }
});