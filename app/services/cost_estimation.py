from app.models.test_costs import MedicalTest
from app import db
from datetime import datetime

class CostEstimationService:
    def __init__(self):
        # self._initialize_test_costs_if_needed()
        pass
    
    def estimate_test_costs(self, recommended_tests):
        """Estimate costs for recommended medical tests"""
        if not recommended_tests:
            return {
                'tests': [],
                'total_estimated_cost': 0,
                'note': 'No tests recommended'
            }
        
        cost_estimates = []
        
        for test in recommended_tests:
            test_name = test.get('test', '')
            cost_info = self._find_test_cost(test_name)
            
            if cost_info:
                cost_estimates.append({
                    'test': test_name,
                    'average_cost': cost_info['average_cost'],
                    'cost_range': f"${cost_info['cost_range_min']:.2f} - ${cost_info['cost_range_max']:.2f}",
                    'category': cost_info['category'],
                    'description': cost_info['description'],
                    'reason': test.get('reason', 'Diagnostic purpose')
                })
            else:
                # Fallback estimation
                estimated_cost = self._estimate_unknown_test_cost(test_name)
                cost_estimates.append({
                    'test': test_name,
                    'average_cost': estimated_cost,
                    'cost_range': f"${estimated_cost*0.8:.2f} - ${estimated_cost*1.2:.2f}",
                    'category': 'General',
                    'description': 'Estimated cost - consult healthcare provider for exact pricing',
                    'reason': test.get('reason', 'Diagnostic purpose')
                })
        
        total_cost = sum([test['average_cost'] for test in cost_estimates])
        
        return {
            'tests': cost_estimates,
            'total_estimated_cost': total_cost,
            'note': 'Costs may vary by location, insurance coverage, and healthcare provider'
        }
    
    def _find_test_cost(self, test_name):
        """Find cost information for a specific test"""
        test = MedicalTest.query.filter(
            MedicalTest.test_name.ilike(f'%{test_name}%')
        ).first()
        
        if test:
            return {
                'average_cost': test.average_cost,
                'cost_range_min': test.cost_range_min,
                'cost_range_max': test.cost_range_max,
                'category': test.category,
                'description': test.description
            }
        
        return None
    
    def _estimate_unknown_test_cost(self, test_name):
        """Provide fallback cost estimation for unknown tests"""
        test_lower = test_name.lower()
        
        if any(keyword in test_lower for keyword in ['blood', 'lab', 'basic', 'urine']):
            return 50.0
        elif any(keyword in test_lower for keyword in ['x-ray', 'xray', 'imaging']):
            return 150.0
        elif any(keyword in test_lower for keyword in ['ultrasound', 'echo']):
            return 300.0
        elif any(keyword in test_lower for keyword in ['mri', 'ct', 'scan']):
            return 800.0
        elif any(keyword in test_lower for keyword in ['biopsy', 'procedure']):
            return 500.0
        else:
            return 100.0  # Default estimation
    
    def _initialize_test_costs_if_needed(self):
        """Initialize database with common medical test costs"""
        if MedicalTest.query.count() == 0:
            common_tests = [
                {
                    'test_name': 'Complete Blood Count',
                    'category': 'Laboratory',
                    'average_cost': 25.0,
                    'cost_range_min': 15.0,
                    'cost_range_max': 35.0,
                    'description': 'Basic blood test measuring various blood components'
                },
                {
                    'test_name': 'Basic Metabolic Panel',
                    'category': 'Laboratory',
                    'average_cost': 35.0,
                    'cost_range_min': 25.0,
                    'cost_range_max': 45.0,
                    'description': 'Blood test measuring glucose, electrolytes, and kidney function'
                },
                {
                    'test_name': 'Chest X-Ray',
                    'category': 'Imaging',
                    'average_cost': 120.0,
                    'cost_range_min': 80.0,
                    'cost_range_max': 160.0,
                    'description': 'X-ray imaging of chest and lungs'
                },
                {
                    'test_name': 'Urinalysis',
                    'category': 'Laboratory',
                    'average_cost': 30.0,
                    'cost_range_min': 20.0,
                    'cost_range_max': 40.0,
                    'description': 'Analysis of urine sample'
                },
                {
                    'test_name': 'MRI Scan',
                    'category': 'Advanced Imaging',
                    'average_cost': 1200.0,
                    'cost_range_min': 800.0,
                    'cost_range_max': 1600.0,
                    'description': 'Magnetic Resonance Imaging scan'
                },
                {
                    'test_name': 'CT Scan',
                    'category': 'Advanced Imaging',
                    'average_cost': 700.0,
                    'cost_range_min': 500.0,
                    'cost_range_max': 900.0,
                    'description': 'Computed Tomography scan'
                }
            ]
            
            for test_data in common_tests:
                test = MedicalTest(**test_data)
                db.session.add(test)
            
            try:
                db.session.commit()
                print("Initialized medical test costs database")
            except Exception as e:
                db.session.rollback()
                print(f"Error initializing test costs: {e}")
