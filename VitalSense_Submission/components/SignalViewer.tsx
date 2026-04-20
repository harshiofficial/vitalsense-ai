import React from 'react';
import { 
  LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';
import { Download, Maximize2, ZoomIn } from 'lucide-react';

// PPG Signal data matching the screenshot
const ppgData = Array.from({ length: 12 }, (_, i) => ({
  time: i * 100,
  red: 115980 - i * 60 - Math.random() * 100,
  ir: 105740 - i * 40 - Math.random() * 80
}));

export const SignalViewer: React.FC = () => {
  return (
    <div className="p-6 space-y-8">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold text-gray-900">PPG Signal Snippet</h2>
          <p className="text-3xl text-gray-800">Live absorption trace at 100Hz frequency</p>
        </div>
        <div className="flex items-center gap-5">
          <button className="p-5 bg-gray-50 border border-gray-300 rounded-lg hover:bg-white transition-colors">
            <ZoomIn size={18} className="text-gray-900" />
          </button>
          <button className="p-5 bg-gray-50 border border-gray-300 rounded-lg hover:bg-white transition-colors">
            <Maximize2 size={18} className="text-gray-900" />
          </button>
          <button className="flex items-center gap-5 px-5 py-4 bg-blue-600 text-gray-900 rounded-lg hover:bg-blue-700 transition-all font-semibold text-3xl">
            <Download size={18} />
            Export CSV
          </button>
        </div>
      </div>

      {/* PPG Chart */}
      <div className="bg-gray-50 border border-gray-300 rounded-xl p-8 relative">
        {/* Measured Hb Display */}
        <div className="absolute top-8 right-8 text-right">
          <p className="text-3xl font-semibold text-gray-800 uppercase tracking-wide mb-1">Measured Hb</p>
          <p className="text-4xl font-bold text-gray-900">
            17.5 <span className="text-3xl font-semibold text-gray-800">g/dL</span>
          </p>
        </div>

        <div className="h-96 mt-12">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={ppgData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis 
                dataKey="time" 
                axisLine={false} 
                tickLine={false} 
                tick={{fill: '#94a3b8', fontSize: 12}}
                label={{ value: 'Time (ms)', position: 'insideBottom', offset: -5, fill: '#94a3b8', fontSize: 11 }}
              />
              <YAxis 
                axisLine={false} 
                tickLine={false} 
                tick={{fill: '#94a3b8', fontSize: 12}}
                domain={['dataMin - 500', 'dataMax + 500']}
              />
              <Tooltip 
                contentStyle={{
                  borderRadius: '8px', 
                  border: 'none', 
                  boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
                }}
              />
              <Line 
                name="IR LED (860nm)"
                type="monotone" 
                dataKey="red" 
                stroke="#ef4444" 
                strokeWidth={3} 
                dot={{fill: '#ef4444', r: 3}}
                activeDot={{r: 6}}
              />
              <Line 
                name="Red LED (660nm)"
                type="monotone" 
                dataKey="ir" 
                stroke="#f97316" 
                strokeWidth={3} 
                dot={{fill: '#f97316', r: 3}}
                activeDot={{r: 6}}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Signal Quality Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="bg-gray-50 border border-gray-300 rounded-xl p-5 flex items-center justify-between">
          <p className="text-3xl font-semibold text-gray-800 uppercase tracking-wide">Signal Stability</p>
          <p className="text-3xl font-bold text-green-700">Excellent</p>
        </div>
        <div className="bg-gray-50 border border-gray-300 rounded-xl p-5 flex items-center justify-between">
          <p className="text-3xl font-semibold text-gray-800 uppercase tracking-wide">Artifact Noise</p>
          <p className="text-3xl font-bold text-blue-700">Low (&lt;2%)</p>
        </div>
        <div className="bg-gray-50 border border-gray-300 rounded-xl p-5 flex items-center justify-between">
          <p className="text-3xl font-semibold text-gray-800 uppercase tracking-wide">Sampling Rate</p>
          <p className="text-3xl font-bold text-gray-900">100 Hz</p>
        </div>
      </div>
    </div>
  );
};
