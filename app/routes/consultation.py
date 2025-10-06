from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.models.consultation import Consultation, Question, Diagnosis
from app.models.user import User
from app import db
from app.services.ai_service import AIService
from app.services.cost_estimation import CostEstimationService
import uuid
from datetime import datetime

consultation_bp = Blueprint('consultation', __name__, url_prefix='/api/consultation')

@consultation_bp.route('/start', methods=['POST'])
@login_required
def start_consultation():
    try:
        data = request.get_json()
        initial_symptoms = data.get('symptoms', '')
        
        if not initial_symptoms.strip():
            return jsonify({'error': 'Please provide initial symptoms'}), 400
        
        # Create new consultation
        consultation = Consultation(
            user_id=current_user.id,
            session_id=str(uuid.uuid4()),
            initial_symptoms=initial_symptoms
        )
        db.session.add(consultation)
        db.session.commit()
        
        # Generate initial questions using AI
        try:
            ai_service = AIService()
            questions = ai_service.generate_medical_questions(initial_symptoms)
        except Exception as e:
            # Fallback questions if AI service fails
            questions = [
                {"question": "Do you have fever?", "type": "yes_no"},
                {"question": "Rate your pain level (1-10)", "type": "text"},
                {"question": "How long have symptoms persisted?", "type": "multiple_choice", 
                 "options": ["Less than 24 hours", "1-3 days", "4-7 days", "More than a week"]}
            ]
        
        return jsonify({
            'consultation_id': consultation.id,
            'session_id': consultation.session_id,
            'questions': questions
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to start consultation'}), 500

@consultation_bp.route('/<int:consultation_id>/answer', methods=['POST'])
@login_required
def submit_answer(consultation_id):
    try:
        data = request.get_json()
        
        consultation = Consultation.query.filter_by(
            id=consultation_id,
            user_id=current_user.id
        ).first()
        
        if not consultation:
            return jsonify({'error': 'Consultation not found'}), 404
        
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
        
        return jsonify({
            'message': 'Answer recorded successfully',
            'total_questions': total_questions,
            'status': 'ready_for_diagnosis' if total_questions >= 3 else 'continue'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to submit answer'}), 500

@consultation_bp.route('/<int:consultation_id>/diagnose', methods=['POST'])
@login_required
def generate_diagnosis(consultation_id):
    try:
        consultation = Consultation.query.filter_by(
            id=consultation_id,
            user_id=current_user.id
        ).first()
        
        if not consultation:
            return jsonify({'error': 'Consultation not found'}), 404
        
        # Prepare Q&A data for AI analysis
        qa_data = []
        for question in consultation.questions:
            qa_data.append({
                'question': question.question_text,
                'answer': question.answer,
                'type': question.question_type
            })
        
        # Add initial symptoms
        qa_data.insert(0, {
            'question': 'Initial symptoms described',
            'answer': consultation.initial_symptoms,
            'type': 'text'
        })
        
        # Generate diagnosis using AI
        try:
            ai_service = AIService()
            diagnosis_result = ai_service.analyze_consultation(qa_data)
        except Exception as e:
            diagnosis_result = {
                'summary': 'Unable to analyze symptoms at this time. Please consult a healthcare professional.',
                'potential_conditions': [],
                'recommended_tests': [],
                'overall_urgency': 'medium',
                'disclaimer': 'Please consult a healthcare professional for proper diagnosis.'
            }
        
        # Get cost estimations
        cost_estimates = {}
        try:
            if diagnosis_result.get('recommended_tests'):
                cost_service = CostEstimationService()
                cost_estimates = cost_service.estimate_test_costs(
                    diagnosis_result['recommended_tests']
                )
        except Exception as e:
            cost_estimates = {'error': 'Cost estimation unavailable'}
        
        # Store diagnosis
        diagnosis = Diagnosis(
            consultation_id=consultation.id,
            summary=diagnosis_result['summary'],
            potential_conditions=diagnosis_result.get('potential_conditions', []),
            recommended_tests=diagnosis_result.get('recommended_tests', []),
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
                'estimated_costs': diagnosis.estimated_costs,
                'overall_urgency': diagnosis_result.get('overall_urgency', 'medium'),
                'disclaimer': diagnosis_result.get('disclaimer', 'Please consult a healthcare professional for proper diagnosis.')
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to generate diagnosis'}), 500

@consultation_bp.route('/history', methods=['GET'])
@login_required
def consultation_history():
    try:
        consultations = Consultation.query.filter_by(
            user_id=current_user.id
        ).order_by(Consultation.created_at.desc()).all()
        
        history = []
        for consultation in consultations:
            history.append({
                'id': consultation.id,
                'created_at': consultation.created_at.isoformat(),
                'status': consultation.status,
                'initial_symptoms': consultation.initial_symptoms,
                'diagnosis_summary': consultation.diagnosis.summary if consultation.diagnosis else None
            })
        
        return jsonify({'history': history})
        
    except Exception as e:
        return jsonify({'error': 'Failed to fetch consultation history'}), 500
