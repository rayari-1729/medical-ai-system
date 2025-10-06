from app.models.test_costs import MedicalTest, db

class CostEstimationService:
    def __init__(self):
        self.cost_database = self._load_test_costs()
    
    def estimate_test_costs(self, recommended_tests):
        """Estimate costs for recommended medical tests"""
        cost_estimates = []
        
        for test in recommended_tests:
            test_name = test['test']
            cost_info = self._find_test_cost(test_name)
            
            if cost_info:
                cost_estimates.append({
                    'test': test_name,
                    'average_cost': cost_info['average_cost'],
                    'cost_range': f"${cost_info['cost_range_min']:.2f} - ${cost_info['cost_range_max']:.2f}",
                    'category': cost_info['category'],
                    'description': cost_info['description']
                })
            else:
                # Fallback estimation
                estimated_cost = self._estimate_unknown_test_cost(test_name)
                cost_estimates.append({
                    'test': test_name,
                    'average_cost': estimated_cost,
                    'cost_range': f"${estimated_cost*0.8:.2f} - ${estimated_cost*1.2:.2f}",
                    'category': 'General',
                    'description': 'Estimated cost - consult healthcare provider for exact pricing'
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
        # Basic heuristics for test cost estimation
        if any(keyword in test_name.lower() for keyword in ['blood', 'lab', 'basic']):
            return 50.0
        elif any(keyword in test_name.lower() for keyword in ['x-ray', 'imaging']):
            return 150.0
        elif any(keyword in test_name.lower() for keyword in ['mri', 'ct', 'scan']):
            return 800.0
        elif any(keyword in test_name.lower() for keyword in ['biopsy', 'procedure']):
            return 500.0
        else:
            return 100.0  # Default estimation
    
    def _load_test_costs(self):
        """Load test costs from database or initialize with default values"""
        if MedicalTest.query.count() == 0:
            self._initialize_test_costs()
        
        return MedicalTest.query.all()
    
    def _initialize_test_costs(self):
        """Initialize database with common medical test costs"""
        common_tests = [
            {
                'test_name': 'Complete Blood Count (CBC)',
                'category': 'Laboratory',
                'average_cost': 25.0,
                'cost_range_min': 15.0,
                'cost_range_max': 35.0,
                'description': 'Basic blood test measuring various blood components'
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
                'test_name': 'MRI Scan',
                'category': 'Advanced Imaging',
                'average_cost': 1200.0,
                'cost_range_min': 800.0,
                'cost_range_max': 1600.0,
                'description': 'Magnetic Resonance Imaging scan'
            }
            # Add more tests as needed
        ]
        
        for test_data in common_tests:
            test = MedicalTest(**test_data)
            db.session.add(test)
        
        db.session.commit()
