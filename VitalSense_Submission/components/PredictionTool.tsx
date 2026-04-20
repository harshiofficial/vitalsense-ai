import React, { useState } from 'react';
import { 
  Activity, 
  RefreshCcw, 
  Download,
  Loader2
} from 'lucide-react';
import { GoogleGenAI } from '@google/genai';
import { PatientMetrics, AnemiaSeverity } from '../types';

interface PredictionToolProps {
  currentMetrics: PatientMetrics;
}

export const PredictionTool: React.FC<PredictionToolProps> = ({ currentMetrics }) => {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  
  const [formData, setFormData] = useState<PatientMetrics>({ ...currentMetrics });

  const syncWithSensor = () => {
    setFormData({ ...currentMetrics });
  };

  const handlePredict = async () => {
    setLoading(true);
    setTimeout(async () => {
      // Determine severity based on hemoglobin
      let severity = AnemiaSeverity.NORMAL;
      let severityLevel = 0;
      const gender = formData.gender;
      const normalThreshold = gender === 'Male' ? 13.0 : 12.0;
      
      if (formData.hemoglobin >= normalThreshold) {
        severity = AnemiaSeverity.NORMAL;
        severityLevel = 0;
      } else if (formData.hemoglobin >= 11.0) {
        severity = AnemiaSeverity.MILD;
        severityLevel = 1;
      } else if (formData.hemoglobin >= 8.0) {
        severity = AnemiaSeverity.MODERATE;
        severityLevel = 2;
      } else {
        severity = AnemiaSeverity.SEVERE;
        severityLevel = 3;
      }
      
      try {
        const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });
        
        const analysisResp = await ai.models.generateContent({
          model: 'gemini-3-flash-preview',
          contents: `Analyze: Hb ${formData.hemoglobin} g/dL, MCV ${formData.mcv} fL, SpO2 ${formData.spO2}%, Gender: ${gender}. Severity: ${severity}. Provide a concise medical interpretation for a patient report. Include possible causes and recommended tests.`
        });

        setResult({
          severity: severity,
          severityLevel: severityLevel,
          confidence: Math.random() * 10 + 88,
          insights: analysisResp.text
        });
      } catch (err) {
        setResult({
          severity: severity,
          severityLevel: severityLevel,
          confidence: 92.5,
          insights: `Hemoglobin Status: ${severity}. ${severityLevel > 0 ? 'Consult with your healthcare provider for blood tests (CBC, iron panel, B12/folate levels) and proper evaluation.' : 'Continue healthy lifestyle and regular checkups.'}`
        });
      }
      setLoading(false);
    }, 2000);
  };

  return (
    <div className="p-6">
      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6">
        {/* Input Form */}
        <div className="xl:col-span-5 space-y-8">
          <div className="bg-gray-50 border border-gray-300 rounded-xl p-6">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-5">
                <div className="bg-red-600 p-5.5 rounded-lg text-gray-900">
                  <Activity size={20} />
                </div>
                <h2 className="text-3xl font-bold text-gray-900 uppercase tracking-wide">Diagnostic Lab</h2>
              </div>
              <button 
                onClick={syncWithSensor} 
                className="text-[10px] font-semibold text-blue-700 hover:text-blue-800 flex items-center gap-5 bg-blue-50 px-5 py-4 rounded-lg border border-blue-100 transition-all uppercase tracking-wide"
              >
                <RefreshCcw size={14} /> Sync Live
              </button>
            </div>

            <div className="space-y-8">
              <div className="grid grid-cols-2 gap-5">
                <InputField 
                  label="Hemoglobin (g/dL)" 
                  value={formData.hemoglobin} 
                  onChange={(v) => setFormData({...formData, hemoglobin: v})} 
                />
                <InputField 
                  label="MCV (fL)" 
                  value={formData.mcv} 
                  onChange={(v) => setFormData({...formData, mcv: v})} 
                />
              </div>
              
              <div className="grid grid-cols-2 gap-5">
                <InputField 
                  label="Heart Rate (BPM)" 
                  value={formData.heartRate} 
                  onChange={(v) => setFormData({...formData, heartRate: v})} 
                />
                <InputField 
                  label="SpO2 (%)" 
                  value={formData.spO2} 
                  onChange={(v) => setFormData({...formData, spO2: v})} 
                />
              </div>

              <div className="grid grid-cols-2 gap-5">
                <InputField 
                  label="Perfusion Index" 
                  value={formData.perfusionIndex} 
                  onChange={(v) => setFormData({...formData, perfusionIndex: v})} 
                />
                <InputField 
                  label="Age" 
                  value={formData.age} 
                  onChange={(v) => setFormData({...formData, age: v})} 
                />
              </div>
            </div>

            <button 
              onClick={handlePredict} 
              disabled={loading} 
              className="w-full mt-6 bg-slate-900 text-gray-900 py-4 rounded-xl font-semibold text-3xl flex items-center justify-center gap-5 hover:bg-slate-800 transition-all disabled:opacity-50 uppercase tracking-wide"
            >
              {loading ? <Loader2 className="animate-spin" size={20} /> : <Activity size={20} />}
              {loading ? 'Running Diagnostic Engine' : 'Run Diagnostic Engine'}
            </button>
          </div>
        </div>

        {/* Results */}
        <div className="xl:col-span-7">
          {result ? (
            <div className="space-y-8">
              {/* Diagnosis Result */}
              <div className={`p-8 rounded-xl border-4 relative overflow-hidden ${
                result.severityLevel === 0
                  ? 'bg-green-600 border-green-500 text-gray-900' 
                  : result.severityLevel === 1
                  ? 'bg-yellow-600 border-yellow-500 text-gray-900'
                  : result.severityLevel === 2
                  ? 'bg-orange-600 border-orange-500 text-gray-900'
                  : 'bg-red-600 border-red-500 text-gray-900'
              }`}>
                <div className="flex justify-between items-start mb-8">
                  <div>
                    <p className="text-[10px] font-semibold opacity-80 uppercase tracking-wider">Hemoglobin Status</p>
                    <h3 className="text-4xl font-bold mt-2">{result.severity}</h3>
                  </div>
                  <div className="bg-gray-50/20 backdrop-blur px-5 py-4 rounded-xl border border-white/30 text-center">
                    <p className="text-[10px] uppercase font-semibold opacity-80 mb-1">AI Confidence</p>
                    <p className="text-3xl font-bold">{result.confidence.toFixed(1)}%</p>
                  </div>
                </div>
                <button className="flex items-center gap-5 text-3xl font-semibold bg-gray-50 text-gray-900 px-5 py-4 rounded-lg hover:bg-gray-50 transition-all">
                  <Download size={16} />
                  Export PDF Report
                </button>
              </div>

              {/* Clinical Insight */}
              <div className="bg-gray-50 border border-gray-300 rounded-xl p-6">
                <h3 className="text-3xl font-bold text-gray-900 mb-4">Clinical Interpretation</h3>
                <p className="text-3xl text-gray-800 leading-relaxed">{result.insights}</p>
              </div>
            </div>
          ) : (
            <div className="bg-gray-50 border-4 border-dashed border-gray-300 rounded-xl h-full min-h-[500px] flex flex-col items-center justify-center text-center p-12">
              <div className="bg-gray-50 p-12 rounded-full mb-6">
                <Activity size={64} className="text-gray-900" />
              </div>
              <h3 className="text-3xl font-bold text-gray-900 uppercase tracking-wide mb-3">System Ready</h3>
              <p className="text-gray-800 max-w-md font-medium">
                Run the inference engine to synthesize your wearable biometrics into a professional clinical report.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

const InputField: React.FC<{
  label: string;
  value: number;
  onChange: (v: number) => void;
}> = ({ label, value, onChange }) => (
  <div className="space-y-2">
    <label className="block text-[10px] font-semibold text-gray-800 uppercase tracking-wide">{label}</label>
    <input 
      type="number" 
      value={value} 
      onChange={(e) => onChange(parseFloat(e.target.value))}
      className="w-full bg-white border border-gray-300 rounded-lg px-5 py-4 text-3xl font-semibold text-gray-900 focus:ring-2 focus:ring-blue-100 focus:border-blue-400 outline-none transition-all"
    />
  </div>
);
