class MedicalAI {
    constructor() {
        this.currentConsultation = null;
        this.currentQuestions = [];
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.checkAuthStatus();
    }

    setupEventListeners() {
        document.getElementById('loginForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.login();
        });
    }

    async login() {
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;

        try {
            const response = await fetch('/api/auth/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ email, password })
            });

            if (response.ok) {
                document.getElementById('loginSection').style.display = 'none';
                document.getElementById('consultationSection').style.display = 'block';
                this.showConsultationStart();
            } else {
                alert('Login failed');
            }
        } catch (error) {
            console.error('Login error:', error);
        }
    }

    showConsultationStart() {
        const container = document.getElementById('questionContainer');
        container.innerHTML = `
            <div class="mb-3">
                <label>What symptoms are you experiencing?</label>
                <textarea class="form-control" id="initialSymptoms" rows="3"></textarea>
            </div>
            <button class="btn btn-primary" onclick="medicalAI.startConsultation()">Start Consultation</button>
        `;
    }

    async startConsultation() {
        const symptoms = document.getElementById('initialSymptoms').value;
        
        try {
            const response = await fetch('/api/consultation/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ symptoms })
            });

            const data = await response.json();
            this.currentConsultation = data.consultation_id;
            this.showQuestions(data.questions);
        } catch (error) {
            console.error('Error starting consultation:', error);
        }
    }

    showQuestions(questions) {
        const container = document.getElementById('questionContainer');
        let html = '<h3>Please answer the following questions:</h3>';
        
        questions.forEach((question, index) => {
            html += this.renderQuestion(question, index);
        });
        
        html += '<button class="btn btn-success mt-3" onclick="medicalAI.submitAnswers()">Submit Answers</button>';
        container.innerHTML = html;
        this.currentQuestions = questions;
    }

    renderQuestion(question, index) {
        let html = `<div class="mb-3"><label>${question.question}</label>`;
        
        if (question.type === 'yes_no') {
            html += `
                <div>
                    <input type="radio" name="q${index}" value="yes" id="q${index}_yes">
                    <label for="q${index}_yes">Yes</label>
                    <input type="radio" name="q${index}" value="no" id="q${index}_no">
                    <label for="q${index}_no">No</label>
                </div>
            `;
        } else if (question.type === 'multiple_choice') {
            question.options.forEach((option, optIndex) => {
                html += `
                    <div>
                        <input type="radio" name="q${index}" value="${option}" id="q${index}_${optIndex}">
                        <label for="q${index}_${optIndex}">${option}</label>
                    </div>
                `;
            });
        } else {
            html += `<textarea class="form-control" name="q${index}" rows="2"></textarea>`;
        }
        
        html += '</div>';
        return html;
    }

    async submitAnswers() {
        // Collect answers and submit to backend
        // Implementation for collecting form data and sending to API
    }
}

const medicalAI = new MedicalAI();
