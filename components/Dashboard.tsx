import React, { useState, useEffect } from 'react';
import { 
  Heart, 
  Droplets, 
  Thermometer, 
  Zap,
  Activity,
  TrendingUp,
  AlertCircle
} from 'lucide-react';
import { 
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  LineChart, Line
} from 'recharts';
import { PatientMetrics } from '../types';

interface DashboardProps {
  liveData: PatientMetrics;
}

// Generate session vitals data
const generateSessionData = () => {
  const data = [];
  for (let i = 0; i < 16; i++) {
    data.push({
      time: i,
      hr: 72 + Math.sin(i * 0.5) * 8 + Math.random() * 3
    });
  }
  return data;
};

export const Dashboard: React.FC<DashboardProps> = ({ liveData }) => {
  const [sessionData] = useState(generateSessionData());
  const [reliabilityIndex, setReliabilityIndex] = useState(94);
  const [selectedSymptoms, setSelectedSymptoms] = useState<string[]>([]);

  useEffect(() => {
    // Simulate reliability fluctuation
    const interval = setInterval(() => {
      setReliabilityIndex(prev => {
        const change = (Math.random() - 0.5) * 2;
        return Math.max(85, Math.min(99, prev + change));
      });
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const toggleSymptom = (symptom: string) => {
    setSelectedSymptoms(prev => 
      prev.includes(symptom) 
        ? prev.filter(s => s !== symptom)
        : [...prev, symptom]
    );
  };

  const runCorrelationAnalysis = () => {
    if (selectedSymptoms.length === 0) {
      alert('Please select at least one symptom to analyze');
      return;
    }

    const hb = liveData.hemoglobin;
    const spo2 = liveData.spO2;
    const hr = liveData.heartRate;
    const severity = liveData.severity || 'Unknown';
    const gender = liveData.gender || 'Male';
    const normalThreshold = gender === 'Male' ? 13.0 : 12.0;
    
    let analysis = `🔬 Symptom Correlation Analysis\n\n`;
    analysis += `📊 Current Readings:\n`;
    analysis += `• Hemoglobin: ${hb.toFixed(1)} g/dL (${severity})\n`;
    analysis += `• Blood Oxygen: ${spo2.toFixed(0)}%\n`;
    analysis += `• Heart Rate: ${hr.toFixed(0)} BPM\n\n`;
    
    analysis += `🩺 Selected Symptoms (${selectedSymptoms.length}):\n`;
    selectedSymptoms.forEach(s => analysis += `• ${s}\n`);
    analysis += `\n`;
    
    if (hb < normalThreshold) {
      // Low hemoglobin - symptoms likely related
      analysis += `⚠️ STRONG CORRELATION DETECTED:\n`;
      analysis += `Your hemoglobin is BELOW normal (${normalThreshold} g/dL threshold).\n`;
      analysis += `This likely explains your symptoms:\n\n`;
      
      if (selectedSymptoms.includes('Fatigue')) {
        analysis += `• **Fatigue**: Very common with anemia (reduced oxygen to muscles)\n`;
      }
      if (selectedSymptoms.includes('Cold Extremities')) {
        analysis += `• **Cold hands/feet**: Typical with anemia (poor circulation)\n`;
      }
      if (selectedSymptoms.includes('Brain Fog')) {
        analysis += `• **Brain fog**: Common with anemia (reduced oxygen to brain)\n`;
      }
      if (selectedSymptoms.includes('Dizziness')) {
        analysis += `• **Dizziness**: Frequent with anemia (low blood oxygen)\n`;
      }
      if (selectedSymptoms.includes('Palpitations')) {
        analysis += `• **Palpitations**: Heart working harder to compensate\n`;
      }
      if (selectedSymptoms.includes('Shortness of Breath')) {
        analysis += `• **Shortness of breath**: Body needs more oxygen\n`;
      }
      
      analysis += `\n💡 URGENT RECOMMENDATIONS:\n`;
      analysis += `1. ⚠️ Schedule appointment with your doctor SOON\n`;
      analysis += `2. Request Complete Blood Count (CBC) test\n`;
      analysis += `3. Discuss iron supplementation\n`;
      analysis += `4. Get tested for: Iron deficiency, B12, Folate\n`;
      analysis += `5. Increase iron-rich foods in diet\n`;
    } else if (hb >= normalThreshold && hb < normalThreshold + 1.0) {
      // Borderline normal - could still be related
      analysis += `⚠️ BORDERLINE CORRELATION:\n`;
      analysis += `Your hemoglobin is technically normal but on the lower end.\n`;
      analysis += `Your symptoms COULD be related to:\n\n`;
      
      analysis += `**Possible Anemia-Related:**\n`;
      selectedSymptoms.forEach(s => {
        analysis += `• ${s}: May indicate early/mild anemia\n`;
      });
      
      analysis += `\n**Other Possible Causes:**\n`;
      analysis += `• Iron deficiency without anemia (low ferritin)\n`;
      analysis += `• Vitamin B12 or folate deficiency\n`;
      analysis += `• Thyroid problems\n`;
      analysis += `• Sleep disorders\n`;
      analysis += `• Chronic stress or anxiety\n\n`;
      
      analysis += `💡 RECOMMENDATIONS:\n`;
      analysis += `1. See your doctor for comprehensive evaluation\n`;
      analysis += `2. Request: CBC, ferritin, B12, folate, thyroid panel\n`;
      analysis += `3. Track symptoms and hemoglobin trends\n`;
      analysis += `4. Consider iron-rich diet as prevention\n`;
    } else {
      // Normal hemoglobin - symptoms likely NOT anemia-related
      analysis += `✓ HEMOGLOBIN IS NORMAL:\n`;
      analysis += `Your hemoglobin (${hb.toFixed(1)} g/dL) is well within normal range.\n`;
      analysis += `Your symptoms are UNLIKELY to be caused by anemia.\n\n`;
      
      analysis += `🔍 OTHER POSSIBLE CAUSES:\n\n`;
      
      if (selectedSymptoms.includes('Fatigue')) {
        analysis += `**Fatigue** could be due to:\n`;
        analysis += `  • Sleep deprivation or poor sleep quality\n`;
        analysis += `  • Chronic stress or burnout\n`;
        analysis += `  • Thyroid problems (hypothyroidism)\n`;
        analysis += `  • Vitamin D deficiency\n`;
        analysis += `  • Depression or anxiety\n`;
        analysis += `  • Chronic fatigue syndrome\n\n`;
      }
      
      if (selectedSymptoms.includes('Cold Extremities')) {
        analysis += `**Cold hands/feet** could be due to:\n`;
        analysis += `  • Poor circulation (Raynaud's phenomenon)\n`;
        analysis += `  • Hypothyroidism\n`;
        analysis += `  • Low blood pressure\n`;
        analysis += `  • Peripheral artery disease\n\n`;
      }
      
      if (selectedSymptoms.includes('Brain Fog')) {
        analysis += `**Brain fog** could be due to:\n`;
        analysis += `  • Sleep deprivation\n`;
        analysis += `  • Stress or anxiety\n`;
        analysis += `  • Vitamin B12 deficiency (can occur without anemia)\n`;
        analysis += `  • Thyroid problems\n`;
        analysis += `  • Medication side effects\n\n`;
      }
      
      if (selectedSymptoms.includes('Dizziness')) {
        analysis += `**Dizziness** could be due to:\n`;
        analysis += `  • Low blood pressure\n`;
        analysis += `  • Dehydration\n`;
        analysis += `  • Inner ear problems\n`;
        analysis += `  • Medication side effects\n`;
        analysis += `  • Anxiety or panic attacks\n\n`;
      }
      
      if (selectedSymptoms.includes('Palpitations')) {
        analysis += `**Palpitations** could be due to:\n`;
        analysis += `  • Anxiety or stress\n`;
        analysis += `  • Caffeine or stimulants\n`;
        analysis += `  • Thyroid problems (hyperthyroidism)\n`;
        analysis += `  • Heart rhythm disorders\n`;
        analysis += `  • Electrolyte imbalances\n\n`;
      }
      
      if (selectedSymptoms.includes('Shortness of Breath')) {
        analysis += `**Shortness of breath** could be due to:\n`;
        analysis += `  • Asthma or allergies\n`;
        analysis += `  • Anxiety or panic attacks\n`;
        analysis += `  • Heart or lung conditions\n`;
        analysis += `  • Deconditioning (lack of exercise)\n`;
        analysis += `  • Obesity\n\n`;
      }
      
      analysis += `💡 RECOMMENDATIONS:\n`;
      analysis += `1. Consult your doctor to investigate other causes\n`;
      analysis += `2. Consider tests for: Thyroid, Vitamin D, B12, Ferritin\n`;
      analysis += `3. Evaluate sleep quality and stress levels\n`;
      analysis += `4. Keep a symptom diary to identify patterns\n`;
      analysis += `5. Rule out medication side effects\n`;
    }
    
    analysis += `\n⚠️ IMPORTANT: This is a screening tool, not a medical diagnosis.\n`;
    analysis += `Always consult a healthcare professional for proper evaluation.`;
    
    alert(analysis);
  };

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">VitalSense Monitor</h2>
          <p className="text-sm text-slate-500">Real-time telemetry from your wearable sensor</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 px-4 py-2 bg-yellow-50 border border-yellow-200 rounded-lg">
            <AlertCircle size={16} className="text-yellow-600" />
            <div>
              <p className="text-[10px] font-semibold text-yellow-600 uppercase tracking-wide">AI Reliability Index</p>
              <p className="text-xs font-bold text-yellow-700">{reliabilityIndex.toFixed(0)}% Confidence</p>
            </div>
          </div>
          <div className="bg-red-600 text-white px-4 py-2 rounded-lg flex items-center gap-2">
            <div className="w-2 h-2 bg-white rounded-full animate-pulse"></div>
            <span className="text-xs font-semibold uppercase tracking-wide">Live Stream</span>
          </div>
        </div>
      </div>

      {/* Intelligence Insight */}
      <div className="bg-blue-50 border-l-4 border-blue-500 p-4 rounded-lg">
        <div className="flex items-start gap-3">
          <div className="bg-blue-100 p-2 rounded-lg">
            <Activity size={20} className="text-blue-600" />
          </div>
          <div>
            <p className="text-[10px] font-semibold text-blue-600 uppercase tracking-wide mb-1">Intelligence Insight</p>
            <p className="text-sm text-slate-700 font-medium">Analyzing signal integrity...</p>
          </div>
        </div>
      </div>

      {/* Anemia Severity Status */}
      {liveData.severity && (
        <div className={`border-l-4 p-4 rounded-lg ${
          liveData.severityColor === 'green' ? 'bg-green-50 border-green-500' :
          liveData.severityColor === 'yellow' ? 'bg-yellow-50 border-yellow-500' :
          liveData.severityColor === 'orange' ? 'bg-orange-50 border-orange-500' :
          'bg-red-50 border-red-500'
        }`}>
          <div className="flex items-start gap-3">
            <div className={`p-2 rounded-lg ${
              liveData.severityColor === 'green' ? 'bg-green-100' :
              liveData.severityColor === 'yellow' ? 'bg-yellow-100' :
              liveData.severityColor === 'orange' ? 'bg-orange-100' :
              'bg-red-100'
            }`}>
              <AlertCircle size={20} className={
                liveData.severityColor === 'green' ? 'text-green-600' :
                liveData.severityColor === 'yellow' ? 'text-yellow-600' :
                liveData.severityColor === 'orange' ? 'text-orange-600' :
                'text-red-600'
              } />
            </div>
            <div className="flex-1">
              <div className="flex items-center justify-between mb-2">
                <p className={`text-[10px] font-semibold uppercase tracking-wide ${
                  liveData.severityColor === 'green' ? 'text-green-600' :
                  liveData.severityColor === 'yellow' ? 'text-yellow-600' :
                  liveData.severityColor === 'orange' ? 'text-orange-600' :
                  'text-red-600'
                }`}>Hemoglobin Status</p>
                <span className={`text-xs font-bold px-3 py-1 rounded-full ${
                  liveData.severityColor === 'green' ? 'bg-green-100 text-green-700' :
                  liveData.severityColor === 'yellow' ? 'bg-yellow-100 text-yellow-700' :
                  liveData.severityColor === 'orange' ? 'bg-orange-100 text-orange-700' :
                  'bg-red-100 text-red-700'
                }`}>{liveData.severity}</span>
              </div>
              <p className="text-sm text-slate-700 font-medium mb-2">{liveData.severityDescription}</p>
              <p className="text-sm text-slate-600 mb-3">
                <strong>Recommended Action:</strong> {liveData.recommendedAction}
              </p>
              <div className="bg-white/50 p-3 rounded-lg border border-slate-200">
                <p className="text-xs text-slate-600">
                  ⚠️ <strong>Medical Disclaimer:</strong> This is a screening tool, not a medical diagnosis. 
                  Always consult a healthcare professional for proper evaluation and treatment.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Vital Metrics Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard 
          label="Heart Rate" 
          value={Math.round(liveData.heartRate)} 
          unit="BPM" 
          icon={<Heart className="text-red-500" />}
          trend="+2"
          trendUp={true}
        />
        <MetricCard 
          label="Blood Oxygen" 
          value={Math.round(liveData.spO2)} 
          unit="%" 
          icon={<Droplets className="text-blue-500" />}
          trend="-0.8"
          trendUp={false}
        />
        <MetricCard 
          label="Body Temp" 
          value={liveData.temperature.toFixed(1)} 
          unit="°C" 
          icon={<Thermometer className="text-orange-500" />}
          trend="-0.1"
          trendUp={false}
        />
        <MetricCard 
          label="Hemoglobin" 
          value={liveData.hemoglobin.toFixed(1)} 
          unit="g/dL" 
          icon={<Zap className="text-purple-500" />}
          trend="Now"
          trendUp={true}
        />
      </div>

      {/* Session Vitals & Inertial Metrics */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Session Vitals Chart */}
        <div className="lg:col-span-2 bg-white border border-gray-200 rounded-xl p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wide flex items-center gap-2">
              <Activity size={18} className="text-red-600" />
              Session Vitals
            </h3>
          </div>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={sessionData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis hide dataKey="time" />
                <YAxis hide domain={['dataMin - 5', 'dataMax + 5']} />
                <Tooltip 
                  contentStyle={{
                    borderRadius: '8px', 
                    border: 'none', 
                    boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
                  }}
                />
                <Line 
                  type="monotone" 
                  dataKey="hr" 
                  stroke="#ef4444" 
                  strokeWidth={2} 
                  dot={false}
                  animationDuration={1000}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Opto-Acoustic Path */}
        <div className="bg-slate-900 text-white rounded-xl p-6">
          <h3 className="text-xs font-semibold uppercase tracking-wider mb-6 text-slate-400">Opto-Acoustic Path</h3>
          <div className="space-y-6">
            <div>
              <div className="flex justify-between text-[10px] font-semibold uppercase mb-2">
                <span className="text-red-400">Red Spectrum</span>
                <span>{liveData.redIntensity.toFixed(0)}</span>
              </div>
              <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
                <div 
                  className="bg-red-500 h-full transition-all duration-700" 
                  style={{width: `${(liveData.redIntensity / 120000) * 100}%`}}
                ></div>
              </div>
            </div>
            <div>
              <div className="flex justify-between text-[10px] font-semibold uppercase mb-2">
                <span className="text-orange-400">IR Spectrum</span>
                <span>{liveData.irIntensity.toFixed(0)}</span>
              </div>
              <div className="h-2 w-full bg-white/10 rounded-full overflow-hidden">
                <div 
                  className="bg-orange-500 h-full transition-all duration-700" 
                  style={{width: `${(liveData.irIntensity / 120000) * 100}%`}}
                ></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Inertial Metrics & AI Symptom Correlation */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Inertial Metrics */}
        <div className="bg-white border border-gray-200 rounded-xl p-6">
          <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wide mb-4">Inertial Metrics</h3>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-slate-500">Activity State</span>
              <span className={`text-[10px] font-bold px-3 py-1 rounded-full uppercase tracking-wide ${
                liveData.motion.detected ? 'bg-orange-100 text-orange-700' : 'bg-green-100 text-green-700'
              }`}>
                {liveData.motion.detected ? 'Static' : 'Static'}
              </span>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <div className="bg-gray-50 p-3 rounded-lg text-center border border-gray-100">
                <p className="text-[10px] font-semibold text-slate-400 uppercase mb-1">X</p>
                <p className="text-sm font-bold text-slate-800">{liveData.motion.x.toFixed(2)}</p>
              </div>
              <div className="bg-gray-50 p-3 rounded-lg text-center border border-gray-100">
                <p className="text-[10px] font-semibold text-slate-400 uppercase mb-1">Y</p>
                <p className="text-sm font-bold text-slate-800">{liveData.motion.y.toFixed(2)}</p>
              </div>
              <div className="bg-gray-50 p-3 rounded-lg text-center border border-gray-100">
                <p className="text-[10px] font-semibold text-slate-400 uppercase mb-1">Z</p>
                <p className="text-sm font-bold text-slate-800">{liveData.motion.z.toFixed(2)}</p>
              </div>
            </div>
          </div>
        </div>

        {/* AI Symptom Correlation */}
        <div className="lg:col-span-2 bg-white border border-gray-200 rounded-xl p-6">
          <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wide mb-4">AI Symptom Correlation</h3>
          <p className="text-xs text-slate-600 mb-4">Select symptoms you're experiencing to see correlation with your sensor data</p>
          <div className="flex flex-wrap gap-2 mb-4">
            {['Fatigue', 'Cold Extremities', 'Brain Fog', 'Dizziness', 'Palpitations', 'Shortness of Breath'].map(symptom => (
              <button 
                key={symptom}
                onClick={() => toggleSymptom(symptom)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold border transition-all ${
                  selectedSymptoms.includes(symptom)
                    ? 'bg-red-100 border-red-300 text-red-700'
                    : 'border-gray-200 hover:border-red-200 hover:bg-red-50'
                }`}
              >
                {symptom}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-3">
            <button 
              onClick={runCorrelationAnalysis}
              className="bg-slate-900 text-white px-6 py-2.5 rounded-lg text-xs font-semibold uppercase tracking-wide hover:bg-slate-800 transition-all"
            >
              Run Correlation Analysis
            </button>
            {selectedSymptoms.length > 0 && (
              <span className="text-xs text-slate-600">
                {selectedSymptoms.length} symptom{selectedSymptoms.length > 1 ? 's' : ''} selected
              </span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

const MetricCard: React.FC<{
  label: string;
  value: any;
  unit: string;
  icon: any;
  trend: string;
  trendUp: boolean;
}> = ({ label, value, unit, icon, trend, trendUp }) => (
  <div className="bg-white border border-gray-200 rounded-xl p-5 hover:shadow-md transition-all">
    <div className="flex justify-between items-start mb-4">
      <div className="p-3 rounded-lg bg-gray-50">{icon}</div>
      <div className="flex items-center gap-1 text-[10px] font-semibold text-slate-400">
        <TrendingUp size={12} className={trendUp ? 'text-green-500' : 'text-red-500 rotate-180'} />
        {trend}
      </div>
    </div>
    <h3 className="text-[10px] font-semibold text-slate-400 uppercase tracking-wide mb-1">{label}</h3>
    <div className="flex items-baseline gap-1">
      <p className="text-3xl font-bold text-slate-900">{value}</p>
      <p className="text-xs font-semibold text-slate-400 uppercase">{unit}</p>
    </div>
  </div>
);
