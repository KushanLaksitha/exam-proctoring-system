// Exam Interface JavaScript
let currentQuestion = 1;
let totalQuestions = parseInt(document.getElementById('total-questions').value);
let remainingSeconds = parseInt(document.getElementById('remaining-seconds').value);
let resultId = document.getElementById('result-id').value;
let examId = document.getElementById('exam-id').value;
let proctoringEnabled = document.getElementById('proctoring-enabled').value === 'True';
let answeredQuestions = new Set();
let tabSwitchCount = 0;

// Timer function
function startTimer() {
    const timerElement = document.getElementById('timer');
    
    const timerInterval = setInterval(() => {
        remainingSeconds--;
        
        const hours = Math.floor(remainingSeconds / 3600);
        const minutes = Math.floor((remainingSeconds % 3600) / 60);
        const seconds = remainingSeconds % 60;
        
        timerElement.textContent = 
            `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        // Change color when time is running out
        if (remainingSeconds <= 300) { // 5 minutes
            timerElement.parentElement.classList.remove('bg-danger');
            timerElement.parentElement.classList.add('bg-warning', 'text-dark');
        }
        
        if (remainingSeconds <= 60) { // 1 minute
            timerElement.parentElement.classList.remove('bg-warning');
            timerElement.parentElement.classList.add('bg-danger', 'text-white');
        }
        
        // Auto-submit when time expires
        if (remainingSeconds <= 0) {
            clearInterval(timerInterval);
            alert('Time is up! Your exam will be submitted automatically.');
            document.querySelector('#submitModal form').submit();
        }
    }, 1000);
}

// Show/hide questions
function showQuestion(questionNum) {
    // Save current answer before switching
    saveCurrentAnswer();
    
    // Hide all questions
    document.querySelectorAll('.question-container').forEach(q => {
        q.style.display = 'none';
    });
    
    // Show selected question
    document.getElementById(`question-${questionNum}`).style.display = 'block';
    currentQuestion = questionNum;
    
    // Update current question display
    document.getElementById('current-question').textContent = questionNum;
    
    // Update navigation buttons
    document.getElementById('prev-btn').style.display = questionNum === 1 ? 'none' : 'block';
    document.getElementById('next-btn').style.display = questionNum === totalQuestions ? 'none' : 'block';
    document.getElementById('submit-btn').style.display = questionNum === totalQuestions ? 'block' : 'none';
    
    // Update navigator
    updateNavigator();
}

// Save answer via AJAX
function saveCurrentAnswer() {
    const questionContainer = document.getElementById(`question-${currentQuestion}`);
    const questionId = questionContainer.querySelector('.question-id').value;
    
    let answer = null;
    
    // Get answer based on question type
    const radioInput = questionContainer.querySelector(`input[name="question_${questionId}"]:checked`);
    const textInput = questionContainer.querySelector(`textarea[name="question_${questionId}"]`);
    
    if (radioInput) {
        answer = radioInput.value;
    } else if (textInput) {
        answer = textInput.value.trim();
    }
    
    if (answer) {
        answeredQuestions.add(currentQuestion);
        
        // AJAX save
        fetch('/exam/save_answer', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                result_id: resultId,
                question_id: questionId,
                answer: answer
            })
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                console.log('Answer saved');
            }
        })
        .catch(error => console.error('Error:', error));
    }
    
    updateNavigator();
}

// Update question navigator
function updateNavigator() {
    for (let i = 1; i <= totalQuestions; i++) {
        const navBtn = document.getElementById(`nav-${i}`);
        navBtn.classList.remove('btn-success', 'btn-primary', 'btn-outline-primary');
        
        if (i === currentQuestion) {
            navBtn.classList.add('btn-primary');
        } else if (answeredQuestions.has(i)) {
            navBtn.classList.add('btn-success');
        } else {
            navBtn.classList.add('btn-outline-primary');
        }
    }
    
    // Update modal counts
    document.getElementById('answered-count').textContent = answeredQuestions.size;
    document.getElementById('unanswered-count').textContent = totalQuestions - answeredQuestions.size;
}

// Navigation buttons
document.getElementById('prev-btn').addEventListener('click', () => {
    if (currentQuestion > 1) {
        showQuestion(currentQuestion - 1);
    }
});

document.getElementById('next-btn').addEventListener('click', () => {
    if (currentQuestion < totalQuestions) {
        showQuestion(currentQuestion + 1);
    }
});

document.getElementById('submit-btn').addEventListener('click', () => {
    saveCurrentAnswer();
    const submitModal = new bootstrap.Modal(document.getElementById('submitModal'));
    submitModal.show();
});

document.getElementById('final-submit').addEventListener('click', () => {
    saveCurrentAnswer();
    const submitModal = new bootstrap.Modal(document.getElementById('submitModal'));
    submitModal.show();
});

// Question navigator buttons
document.querySelectorAll('.question-nav-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        const questionNum = parseInt(btn.getAttribute('data-question'));
        showQuestion(questionNum);
    });
});

// Detect tab switching
document.addEventListener('visibilitychange', () => {
    if (document.hidden) {
        tabSwitchCount++;
        
        // Log alert
        fetch('/proctor/log_alert', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                result_id: resultId,
                exam_id: examId,
                alert_type: 'tab_switch',
                description: `Tab switch detected (Count: ${tabSwitchCount})`,
                severity: tabSwitchCount > 3 ? 'high' : 'medium'
            })
        });
        
        if (tabSwitchCount >= 5) {
            alert('Warning: Multiple tab switches detected. This activity is being monitored.');
        }
    }
});

// Prevent right-click
document.addEventListener('contextmenu', (e) => {
    e.preventDefault();
    return false;
});

// Prevent keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Prevent F12, Ctrl+Shift+I, Ctrl+Shift+J, Ctrl+U
    if (e.keyCode === 123 || 
        (e.ctrlKey && e.shiftKey && (e.keyCode === 73 || e.keyCode === 74)) ||
        (e.ctrlKey && e.keyCode === 85)) {
        e.preventDefault();
        return false;
    }
});

// Warn before leaving page
window.addEventListener('beforeunload', (e) => {
    e.preventDefault();
    e.returnValue = '';
    return '';
});

// Auto-save answers periodically
setInterval(() => {
    saveCurrentAnswer();
}, 30000); // Save every 30 seconds

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    startTimer();
    showQuestion(1);
    
    // Check initial answers
    document.querySelectorAll('.question-container').forEach((container, index) => {
        const questionNum = index + 1;
        const questionId = container.querySelector('.question-id').value;
        const answered = container.querySelector(`input[name="question_${questionId}"]:checked`) ||
                        container.querySelector(`textarea[name="question_${questionId}"]`)?.value;
        
        if (answered) {
            answeredQuestions.add(questionNum);
        }
    });
    
    updateNavigator();
    
    // Start proctoring if enabled
    if (proctoringEnabled) {
        startProctoring();
    }
});

// Proctoring function
function startProctoring() {
    const video = document.getElementById('proctor-webcam');
    const canvas = document.getElementById('proctor-canvas');
    
    if (navigator.mediaDevices && navigator.mediaDevices.getUserMedia) {
        navigator.mediaDevices.getUserMedia({ video: true })
            .then(stream => {
                video.srcObject = stream;
                
                // Capture snapshot every 30 seconds
                setInterval(() => {
                    captureSnapshot(video, canvas);
                }, 30000);
            })
            .catch(err => {
                console.error('Webcam error:', err);
                alert('Failed to access webcam. Proctoring may not work properly.');
            });
    }
}

function captureSnapshot(video, canvas) {
    const context = canvas.getContext('2d');
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    context.drawImage(video, 0, 0, canvas.width, canvas.height);
    
    const imageData = canvas.toDataURL('image/jpeg');
    
    // Send to server
    fetch('/proctor/capture_snapshot', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            result_id: resultId,
            exam_id: examId,
            image: imageData,
            alert_type: 'suspicious_activity'
        })
    })
    .then(response => response.json())
    .then(data => {
        console.log('Snapshot captured:', data);
    })
    .catch(error => console.error('Error:', error));
}