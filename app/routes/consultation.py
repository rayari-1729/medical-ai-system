from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.models.consultation import Consultation, Question, Diagnosis, db
from app.services.ai_service import AIService
from app.services.cost_estimation import CostEstimationService
import uuid

consultation_bp = Blueprint('consultation', __name__, url_prefix='/api/consultation')

@consultation_bp.route('/start', methods=['POST'])
@login_required
def start_consultation():
    data = request.get_json()
    initial_symptoms = data.get('symptoms', '')
    
    # Create new consultation
    consultation = Consultation(
        user_id=current_user.id,
        session_id=str(uuid.uuid4())
    )
    db.session.add(consultation)
    db.session.commit()
    
    # Generate initial questions using AI
    ai_service = AIService()
    questions = ai_service.generate_medical_questions(initial_symptoms)
    
    return jsonify({
        'consultation_id': consultation.id,
        'session_id': consultation.session_id,
        'questions': questions
    })

@consultation_bp.route('/<int:consultation_id>/answer', methods=['POST'])
@login_required
def submit_answer():
    data = request.get_json()
    
    consultation = Consultation.query.filter_by(
        id=consultation_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Store the question and answer
    question = Question(
        consultation_id=consultation.id,
        question_text=data['question'],
        question_type=data['type'],
        answer=data['answer']
    )
    db.session.add(question)
    db.session.commit()
    
    # Check if we have enough information for diagnosis
    total_questions = consultation.questions.count()
    
    if total_questions >= 5:  # Minimum questions for diagnosis
        return jsonify({
            'status': 'ready_for_diagnosis',
            'message': 'Ready to generate diagnosis'
        })
    else:
        # Generate more questions if needed
        ai_service = AIService()
        next_questions = ai_service.generate_follow_up_questions(
            consultation.questions.all()
        )
        return jsonify({
            'status': 'continue',
            'questions': next_questions
        })

@consultation_bp.route('/<int:consultation_id>/diagnose', methods=['POST'])
@login_required
def generate_diagnosis(consultation_id):
    consultation = Consultation.query.filter_by(
        id=consultation_id,
        user_id=current_user.id
    ).first_or_404()
    
    # Prepare Q&A data for AI analysis
    qa_data = []
    for question in consultation.questions:
        qa_data.append({
            'question': question.question_text,
            'answer': question.answer,
            'type': question.question_type
        })
    
    # Generate diagnosis using AI
    ai_service = AIService()
    diagnosis_result = ai_service.analyze_consultation(qa_data)
    
    # Get cost estimations
    cost_service = CostEstimationService()
    cost_estimates = cost_service.estimate_test_costs(
        diagnosis_result['recommended_tests']
    )
    
    # Store diagnosis
    diagnosis = Diagnosis(
        consultation_id=consultation.id,
        summary=diagnosis_result['summary'],
        potential_conditions=diagnosis_result['potential_conditions'],
        recommended_tests=diagnosis_result['recommended_tests'],
        estimated_costs=cost_estimates
    )
    db.session.add(diagnosis)
    
    consultation.status = 'completed'
    consultation.completed_at = datetime.utcnow()
    db.session.commit()
    
    return jsonify({
        'diagnosis': {
            'summary': diagnosis.summary,
            'potential_conditions': diagnosis.potential_conditions,
            'recommended_tests': diagnosis.recommended_tests,
            'estimated_costs': diagnosis.estimated_costs
        }
    })

@consultation_bp.route('/history', methods=['GET'])
@login_required
def consultation_history():
    consultations = Consultation.query.filter_by(
        user_id=current_user.id
    ).order_by(Consultation.created_at.desc()).all()
    
    history = []
    for consultation in consultations:
        history.append({
            'id': consultation.id,
            'created_at': consultation.created_at.isoformat(),
            'status': consultation.status,
            'diagnosis_summary': consultation.diagnosis.summary if consultation.diagnosis else None
        })
    
    return jsonify({'history': history})
