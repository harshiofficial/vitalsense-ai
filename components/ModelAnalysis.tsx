
import React, { useState } from 'react';
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  Cell, Legend
} from 'recharts';
import { Info, HelpCircle, Target } from 'lucide-react';

const confusionMatrix = [
  { actual: 'Iron Def.', predicted: 'Iron Def.', count: 27, color: 'rgb(29 78 216)' },
  { actual: 'Iron Def.', predicted: 'B12/Folate', count: 5, color: 'rgb(191 219 254)' },
  { actual: 'B12/Folate', predicted: 'Iron Def.', count: 4, color: 'rgb(191 219 254)' },
  { actual: 'B12/Folate', predicted: 'B12/Folate', count: 26, color: 'rgb(29 78 216)' },
  { actual: 'Hemolytic', predicted: 'Hemolytic', count: 32, color: 'rgb(29 78 216)' },
  { actual: 'Aplastic', predicted: 'Aplastic', count: 26, color: 'rgb(29 78 216)' },
  { actual: 'Chronic', predicted: 'Chronic', count: 20, color: 'rgb(29 78 216)' },
];

const featureImportance = [
  { name: 'Perfusion Index', importance: 0.26, highlight: false },
  { name: 'IR Intensity', importance: 0.16, highlight: true },
  { name: 'Heart Rate', importance: 0.15, highlight: false },
  { name: 'Temperature', importance: 0.14, highlight: false },
  { name: 'Red Intensity', importance: 0.13, highlight: true },
  { name: 'SpO2', importance: 0.05, highlight: false },
  { name: 'Ratio Red/IR', importance: 0.04, highlight: false },
  { name: 'Age', importance: 0.04, highlight: false },
  { name: 'Gender', importance: 0.01, highlight: false },
];

const modelComp = [
  { name: 'Log. Regression', accuracy: 0.62 },
  { name: 'Random Forest', accuracy: 0.63 },
  { name: 'Gradient Boosting', accuracy: 0.68, best: true },
  { name: 'SVM', accuracy: 0.58 },
];

export const ModelAnalysis: React.FC = () => {
  const [selectedFeature, setSelectedFeature] = useState<any>(null);

  return (
    <div className="space-y-8">
      <header className="flex flex-col md:flex-row md:items-center justify-between gap-5">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">Model Performance Engine</h2>
          <p className="text-gray-800">In-depth technical validation of the diagnostic algorithms</p>
        </div>
        <div className="flex gap-5">
          <button className="px-5 py-4 text-3xl font-semibold text-gray-900 bg-gray-50 border border-gray-300 rounded-xl hover:bg-white transition-all flex items-center gap-5">
            <HelpCircle size={18} /> Documentation
          </button>
          <button className="px-5 py-4 text-3xl font-semibold text-gray-900 bg-slate-900 rounded-xl hover:bg-slate-800 transition-all flex items-center gap-5 shadow-lg shadow-slate-200">
            <Target size={18} /> Retrain Model
          </button>
        </div>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-gray-50 p-8 rounded-3xl border border-slate-100 shadow-sm">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-bold text-gray-900 flex items-center gap-5">
              Feature Importance Analysis
            </h3>
            <span className="text-[10px] uppercase font-bold text-gray-800 bg-white px-2 py-1 rounded">SHAP Values</span>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart layout="vertical" data={featureImportance} margin={{left: 40}}>
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#f1f5f9" />
                <XAxis type="number" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} />
                <YAxis dataKey="name" type="category" axisLine={false} tickLine={false} tick={{fill: '#64748b', fontSize: 12}} />
                <Tooltip 
                  cursor={{fill: '#f8fafc'}}
                  contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)'}}
                />
                <Bar dataKey="importance" radius={[0, 4, 4, 0]} onClick={(v) => setSelectedFeature(v)}>
                  {featureImportance.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.highlight ? '#ef4444' : '#3b82f6'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="mt-4 p-5 bg-white rounded-2xl border border-slate-100">
            <div className="flex gap-5">
              <Info className="text-blue-500 shrink-0" size={20} />
              <p className="text-3xl text-gray-900 leading-relaxed">
                <strong>Insight:</strong> Perfusion Index is the strongest biometric signal for anemia detection, accounting for 26% of predictive weight. Light intensity (Red/IR) highlights tissue absorption variance.
              </p>
            </div>
          </div>
        </div>

        <div className="bg-gray-50 p-8 rounded-3xl border border-slate-100 shadow-sm">
          <div className="flex justify-between items-center mb-8">
            <h3 className="font-bold text-gray-900">Model Comparison</h3>
            <span className="text-3xl font-bold text-green-700">Gradient Boosting Peak</span>
          </div>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={modelComp}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} />
                <YAxis axisLine={false} tickLine={false} tick={{fill: '#94a3b8', fontSize: 12}} domain={[0, 1]} />
                <Tooltip 
                  cursor={{fill: '#f8fafc'}}
                  contentStyle={{borderRadius: '12px', border: 'none', boxShadow: '0 10px 15px -3px rgb(0 0 0 / 0.1)'}}
                />
                <Bar dataKey="accuracy" radius={[6, 6, 0, 0]} barSize={40}>
                  {modelComp.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.best ? '#10b981' : '#60a5fa'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="grid grid-cols-2 gap-5 mt-6">
            <div className="p-5 rounded-2xl bg-blue-50 text-blue-800">
              <p className="text-[10px] font-bold uppercase tracking-wider mb-1">Top Accuracy</p>
              <p className="text-3xl font-black">68.4%</p>
            </div>
            <div className="p-5 rounded-2xl bg-white text-gray-900">
              <p className="text-[10px] font-bold uppercase tracking-wider mb-1">Data Volume</p>
              <p className="text-3xl font-black">10,000+</p>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-gray-50 p-8 rounded-3xl border border-slate-100 shadow-sm">
        <h3 className="font-bold text-gray-900 mb-8">Confusion Matrix (Gradient Boosting)</h3>
        <div className="overflow-x-auto">
          <div className="min-w-[600px] flex flex-col">
            <div className="flex">
              <div className="w-32"></div>
              {['Iron Def.', 'B12/Folate', 'Hemolytic', 'Aplastic', 'Chronic'].map((label, i) => (
                <div key={i} className="flex-1 text-center text-3xl font-bold text-gray-800 uppercase py-4">Pred: {label}</div>
              ))}
            </div>
            {['Iron Def.', 'B12/Folate', 'Hemolytic', 'Aplastic', 'Chronic'].map((rowLabel, i) => (
              <div key={i} className="flex items-center">
                <div className="w-32 text-3xl font-bold text-gray-800 uppercase pr-4 text-right">Act: {rowLabel}</div>
                {Array(5).fill(0).map((_, j) => {
                   const cell = confusionMatrix.find(c => c.actual.startsWith(rowLabel.substring(0,4)) && c.predicted.startsWith(['Iron','B12','Hemo','Apla','Chro'][j].substring(0,4)));
                   const count = cell ? cell.count : 0;
                   const opacity = i === j ? 'bg-blue-600 text-gray-900' : count > 5 ? 'bg-blue-100 text-blue-800' : 'bg-white text-gray-800';
                   return (
                     <div key={j} className={`flex-1 h-16 border border-white flex flex-col items-center justify-center rounded-lg m-1 font-bold ${opacity}`}>
                       {count}
                       <span className="text-[10px] opacity-60 font-medium">samples</span>
                     </div>
                   );
                })}
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
