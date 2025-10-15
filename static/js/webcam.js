// Webcam verification and monitoring
let webcamStream = null;

// Initialize webcam
function initWebcam() {
    const video = document.getElementById('webcam');
    
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(stream => {
                webcamStream = stream;
                video.srcObject = stream;
            })
            .catch(err => {
                console.error('Webcam access error:', err);
                alert('Unable to access webcam. Please allow camera permissions and try again.');
            });
    } else {
        alert('Your browser does not support webcam access.');
    }
}

// Verify webcam before exam
function verifyWebcam(callback) {
    const video = document.getElementById('webcam');
    const canvas = document.getElementById('snapshot');
    const context = canvas.getContext('2d');
    
    if (!video.srcObject) {
        alert('Please allow webcam access first.');
        callback(false);
        return;
    }
    
    // Capture image
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    const imageData = canvas.toDataURL('image/jpeg');
    
    // Send to server for verification
    fetch('/proctor/verify_webcam', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            image: imageData
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            callback(true);
        } else {
            alert(data.message || 'Webcam verification failed');
            callback(false);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Verification failed. Please try again.');
        callback(false);
    });
}

// Stop webcam stream
function stopWebcam() {
    if (webcamStream) {
        webcamStream.getTracks().forEach(track => track.stop());
    }
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('webcam')) {
        initWebcam();
    }
});