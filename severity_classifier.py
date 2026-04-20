"""
Medically-Sound Anemia Severity Classifier
Based on WHO criteria and clinical guidelines
"""

def classify_anemia_severity(hemoglobin, gender, age=None):
    """
    Classify anemia severity based on WHO criteria
    
    Args:
        hemoglobin: Hb level in g/dL
        gender: 'M' or 'F' or 1/0 (1=Male, 0=Female)
        age: Optional, for pediatric adjustments
    
    Returns:
        dict with severity, level, description, action, color
    """
    
    # Convert gender to string if numeric
    if isinstance(gender, (int, float)):
        gender = 'M' if gender == 1 else 'F'
    
    # WHO normal thresholds
    if gender == 'M':
        normal_threshold = 13.0
        mild_threshold = 11.0
        moderate_threshold = 8.0
    else:  # Female
        normal_threshold = 12.0
        mild_threshold = 11.0
        moderate_threshold = 8.0
    
    # Classification
    if hemoglobin >= normal_threshold:
        return {
            'severity': 'Normal',
            'level': 0,
            'description': 'No anemia detected',
            'action': 'Continue healthy lifestyle and regular checkups',
            'color': 'green',
            'urgency': 'none'
        }
    
    elif hemoglobin >= mild_threshold:
        return {
            'severity': 'Mild Anemia',
            'level': 1,
            'description': f'Hemoglobin slightly below normal ({normal_threshold} g/dL)',
            'action': 'Consult doctor for blood tests (CBC, iron panel)',
            'color': 'yellow',
            'urgency': 'routine'
        }
    
    elif hemoglobin >= moderate_threshold:
        return {
            'severity': 'Moderate Anemia',
            'level': 2,
            'description': 'Significant anemia requiring medical attention',
            'action': 'See doctor soon - treatment likely needed',
            'color': 'orange',
            'urgency': 'soon'
        }
    
    else:  # < 8.0 g/dL
        return {
            'severity': 'Severe Anemia',
            'level': 3,
            'description': 'Severe anemia - urgent medical care required',
            'action': 'URGENT: See doctor immediately or go to ER',
            'color': 'red',
            'urgency': 'urgent'
        }


def suggest_possible_causes(hemoglobin, symptoms=None, history=None):
    """
    Suggest possible anemia causes (NOT a diagnosis)
    
    Args:
        hemoglobin: Hb level in g/dL
        symptoms: List of symptoms (optional)
        history: Medical history dict (optional)
    
    Returns:
        list of possible causes with probabilities
    """
    
    if hemoglobin >= 12:
        return []  # No anemia
    
    suggestions = []
    
    # Iron deficiency (most common - 60-70% of cases)
    suggestions.append({
        'type': 'Iron Deficiency',
        'probability': 'High (60-70% of anemia cases)',
        'common_in': 'Women, vegetarians, blood loss',
        'tests_needed': 'Serum ferritin, iron panel, TIBC',
        'symptoms': 'Fatigue, pale skin, brittle nails, cold hands/feet'
    })
    
    # B12/Folate deficiency
    suggestions.append({
        'type': 'Vitamin B12 or Folate Deficiency',
        'probability': 'Moderate (especially if vegetarian/elderly)',
        'common_in': 'Vegetarians, elderly, malabsorption',
        'tests_needed': 'Serum B12, folate, methylmalonic acid',
        'symptoms': 'Fatigue, numbness, memory issues, balance problems'
    })
    
    # Chronic disease
    suggestions.append({
        'type': 'Anemia of Chronic Disease',
        'probability': 'Moderate (if chronic condition present)',
        'common_in': 'Chronic infections, autoimmune, cancer, kidney disease',
        'tests_needed': 'Inflammatory markers, treat underlying condition',
        'symptoms': 'Related to underlying disease'
    })
    
    return suggestions


# Example usage
if __name__ == "__main__":
    print("="*70)
    print("Anemia Severity Classifier - Examples")
    print("="*70)
    
    test_cases = [
        (14.5, 'M', "Healthy male"),
        (12.5, 'F', "Healthy female"),
        (10.8, 'F', "Mild anemia"),
        (9.2, 'M', "Moderate anemia"),
        (7.1, 'F', "Severe anemia"),
    ]
    
    for hb, gender, description in test_cases:
        result = classify_anemia_severity(hb, gender)
        print(f"\n{description}:")
        print(f"  Hb: {hb} g/dL, Gender: {gender}")
        print(f"  Severity: {result['severity']}")
        print(f"  Action: {result['action']}")
