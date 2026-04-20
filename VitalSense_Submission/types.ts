
export enum AnemiaSeverity {
  NORMAL = 'Normal',
  MILD = 'Mild Anemia',
  MODERATE = 'Moderate Anemia',
  SEVERE = 'Severe Anemia'
}

export interface PatientMetrics {
  redIntensity: number;
  irIntensity: number;
  perfusionIndex: number;
  ratioRedIr: number;
  heartRate: number;
  spO2: number;
  temperature: number;
  mcv: number;
  hemoglobin: number;
  gender: 'Male' | 'Female';
  age: number;
  motion: {
    x: number;
    y: number;
    z: number;
    detected: boolean;
  };
  connected: boolean;
  preferences?: string[];
  allergies?: string[];
  // Severity-based classification (WHO criteria)
  severity?: string;
  severityLevel?: number;
  severityDescription?: string;
  recommendedAction?: string;
  severityColor?: string;
  urgency?: string;
}

export interface DiagnosticResult {
  severity: AnemiaSeverity;
  severityLevel: number;
  description: string;
  action: string;
  possibleCauses?: Array<{
    type: string;
    probability: string;
    common_in: string;
    tests_needed: string;
    symptoms: string;
  }>;
}

export interface MealLog {
  id: string;
  name: string;
  category: 'Breakfast' | 'Lunch' | 'Dinner';
  status: 'pending' | 'completed' | 'skipped';
  timestamp: number;
}
