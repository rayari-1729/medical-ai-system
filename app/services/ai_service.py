import openai
from app.utils.prompts import MEDICAL_PROMPT_TEMPLATES
import json
import os

class AIService:
    def __init__(self):
        openai.api_key = os.getenv('OPENAI_API_KEY')
    
    def generate_medical_questions(self, initial_symptoms):
        """Generate follow-up questions based on initial symptoms"""
        prompt = MEDICAL_PROMPT_TEMPLATES['question_generation'].format(
            symptoms=initial_symptoms
        )
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a medical AI assistant that helps generate diagnostic questions."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1000
        )
        
        return self._parse_questions(response.choices[0].message.content)
    
    def analyze_consultation(self, questions_and_answers):
        """Analyze consultation data and provide diagnosis"""
        prompt = MEDICAL_PROMPT_TEMPLATES['diagnosis_analysis'].format(
            qa_data=json.dumps(questions_and_answers, indent=2)
        )
        
        response = openai.chat.completions.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a medical AI assistant providing preliminary diagnosis based on symptoms and patient responses."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1500
        )
        
        return self._parse_diagnosis(response.choices[0].message.content)
    
    def _parse_questions(self, response_text):
        """Parse GPT response into structured questions"""
        # Implementation to extract questions with types
        pass
    
    def _parse_diagnosis(self, response_text):
        """Parse GPT response into structured diagnosis"""
        # Implementation to extract diagnosis components
        pass
