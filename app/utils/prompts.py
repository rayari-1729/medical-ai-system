MEDICAL_PROMPT_TEMPLATES = {
    'question_generation': """
Based on the following initial symptoms: {symptoms}

Generate 5-7 relevant medical questions to help narrow down the potential diagnosis. 
For each question, specify the type (yes_no, multiple_choice, or text) and provide options if applicable.

Format your response as JSON:
{{
    "questions": [
        {{
            "question": "question text",
            "type": "yes_no|multiple_choice|text",
            "options": ["option1", "option2"] // only for multiple_choice
        }}
    ]
}}
""",
    
    'diagnosis_analysis': """
Based on the following patient consultation data: {qa_data}

Provide a comprehensive medical analysis including:
1. Summary of key findings
2. Top 3 potential conditions with confidence levels
3. Recommended medical tests
4. Urgency level (low, medium, high)

Format your response as JSON:
{{
    "summary": "brief summary of key findings",
    "potential_conditions": [
        {{
            "condition": "condition name",
            "confidence": "percentage",
            "reasoning": "brief explanation"
        }}
    ],
    "recommended_tests": [
        {{
            "test": "test name",
            "reason": "why this test is needed",
            "urgency": "low|medium|high"
        }}
    ],
    "overall_urgency": "low|medium|high"
}}

Remember: This is for informational purposes only and should not replace professional medical advice.
"""
}
