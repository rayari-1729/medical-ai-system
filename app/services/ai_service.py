import openai
import json
import os
from typing import Dict, List, Any

class AIService:
    def __init__(self):
        self.client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
    def generate_medical_questions(self, initial_symptoms: str) -> List[Dict[str, Any]]:
        """Generate follow-up questions based on initial symptoms"""
        prompt = f"""
Based on the following initial symptoms: {initial_symptoms}

Generate 5-7 relevant medical questions to help narrow down the potential diagnosis. 
For each question, specify the type (yes_no, multiple_choice, or text) and provide options if applicable.

Format your response as valid JSON:
{{
    "questions": [
        {{
            "question": "Do you have fever?",
            "type": "yes_no"
        }},
        {{
            "question": "How long have you been experiencing these symptoms?",
            "type": "multiple_choice",
            "options": ["Less than 24 hours", "1-3 days", "4-7 days", "More than a week"]
        }},
        {{
            "question": "Describe the severity of your pain (1-10 scale)",
            "type": "text"
        }}
    ]
}}

IMPORTANT: Return ONLY valid JSON, no other text.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a medical AI assistant that generates diagnostic questions. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            response_text = response.choices[0].message.content.strip()
            return json.loads(response_text)['questions']
            
        except json.JSONDecodeError:
            # Fallback questions if AI response is malformed
            return [
                {"question": "Do you have fever?", "type": "yes_no"},
                {"question": "Rate your pain level (1-10)", "type": "text"},
                {"question": "How long have symptoms persisted?", "type": "multiple_choice", 
                 "options": ["Less than 24 hours", "1-3 days", "4-7 days", "More than a week"]}
            ]
        except Exception as e:
            print(f"Error generating questions: {e}")
            return []
    
    def analyze_consultation(self, questions_and_answers: List[Dict]) -> Dict[str, Any]:
        """Analyze consultation data and provide diagnosis"""
        qa_text = "\n".join([f"Q: {qa['question']}\nA: {qa['answer']}" for qa in questions_and_answers])
        
        prompt = f"""
Based on the following patient consultation data:
{qa_text}

Provide a comprehensive medical analysis. Return ONLY valid JSON with this exact structure:
{{
    "summary": "Brief summary of key findings",
    "potential_conditions": [
        {{
            "condition": "condition name",
            "confidence": "percentage like 75%",
            "reasoning": "brief explanation"
        }}
    ],
    "recommended_tests": [
        {{
            "test": "test name",
            "reason": "why this test is needed",
            "urgency": "low"
        }}
    ],
    "overall_urgency": "low",
    "disclaimer": "This is for informational purposes only. Consult a healthcare professional for proper diagnosis."
}}

IMPORTANT: Return ONLY valid JSON, no other text. Use urgency levels: low, medium, high.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are a medical AI providing preliminary diagnosis. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            response_text = response.choices[0].message.content.strip()
            return json.loads(response_text)
            
        except Exception as e:
            print(f"Error analyzing consultation: {e}")
            return {
                "summary": "Unable to analyze symptoms at this time",
                "potential_conditions": [],
                "recommended_tests": [],
                "overall_urgency": "medium",
                "disclaimer": "Please consult a healthcare professional for proper diagnosis."
            }
