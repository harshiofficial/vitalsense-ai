
import React, { useState, useEffect, useRef, useMemo } from 'react';
import { 
  Activity, 
  BarChart3, 
  Waves, 
  Bell,
  Search,
  Apple,
  Cpu,
  Bluetooth,
  FlaskConical,
  User,
  MessageSquareText,
  X,
  Send,
  Loader2,
  Sparkles,
  Bot,
  Globe,
  Wifi,
  WifiOff,
  History,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Signal,
  SignalHigh,
  SignalLow,
  SignalMedium,
  Maximize2
} from 'lucide-react';
import { GoogleGenAI } from '@google/genai';

interface LayoutProps {
  children: React.ReactNode;
  activeTab: string;
  onTabChange: (tab: any) => void;
  sensorConnected: boolean;
  userProfileComponent?: React.ReactNode;
}

interface ConnectionLog {
  timestamp: string;
  status: 'connected' | 'disconnected' | 'reconnecting' | 'failed';
  message: string;
}

export const Layout: React.FC<LayoutProps> = ({ children, activeTab, onTabChange, sensorConnected, userProfileComponent }) => {
  const [isAssistantOpen, setIsAssistantOpen] = useState(false);
  const [chatInput, setChatInput] = useState('');
  const [chatHistory, setChatHistory] = useState<{role: 'user' | 'ai', text: string}[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  
  // Connection states
  const [connectionLogs, setConnectionLogs] = useState<ConnectionLog[]>([]);
  const [showLogs, setShowLogs] = useState(false);
  const [reconnectAttempt, setReconnectAttempt] = useState(0);
  const [isReconnecting, setIsReconnecting] = useState(false);
  const [nextRetryIn, setNextRetryIn] = useState<number | null>(null);
  const lastStatus = useRef<boolean | null>(null);
  const retryTimerRef = useRef<number | null>(null);

  // Simulated RSSI based on connection state
  const rssiValue = useMemo(() => {
    if (!sensorConnected) return -100;
    // Simulate a slightly fluctuating strong signal
    return -40 - Math.floor(Math.random() * 10);
  }, [sensorConnected, Date.now()]);

  const signalStrength = useMemo(() => {
    if (!sensorConnected) return 0;
    if (rssiValue > -50) return 4;
    if (rssiValue > -70) return 3;
    if (rssiValue > -85) return 2;
    return 1;
  }, [rssiValue, sensorConnected]);

  const addLog = (status: ConnectionLog['status'], message: string) => {
    const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    setConnectionLogs(prev => [{ timestamp: now, status, message }, ...prev].slice(0, 15));
  };

  useEffect(() => {
    if (lastStatus.current !== sensorConnected) {
      if (sensorConnected) {
        // Just connected
        setIsReconnecting(false);
        setReconnectAttempt(0);
        setNextRetryIn(null);
        if (retryTimerRef.current) window.clearTimeout(retryTimerRef.current);
        addLog('connected', 'Secure BLE link established');
      } else {
        // Connection lost
        addLog('disconnected', 'Link lost: Signal dropped below threshold');
        initiateReconnection();
      }
      lastStatus.current = sensorConnected;
    }
  }, [sensorConnected]);

  const initiateReconnection = () => {
    if (sensorConnected) return;
    
    setIsReconnecting(true);
    const delay = Math.min(Math.pow(2, reconnectAttempt) * 1000, 30000); // Exponential backoff max 30s
    setNextRetryIn(Math.ceil(delay / 1000));
    
    addLog('reconnecting', `Attempting sync (${reconnectAttempt + 1})...`);

    // Simulated countdown
    const countdownInterval = window.setInterval(() => {
      setNextRetryIn(prev => {
        if (prev === null || prev <= 1) {
          clearInterval(countdownInterval);
          return null;
        }
        return prev - 1;
      });
    }, 1000);

    retryTimerRef.current = window.setTimeout(() => {
      setReconnectAttempt(prev => prev + 1);
      // In a real app, this would trigger a hardware scan or BLE connect
      if (!sensorConnected) initiateReconnection();
    }, delay);
  };

  const navItems = [
    { id: 'dashboard', label: 'Live Monitor', icon: <Activity size={18} /> },
    { id: 'signals', label: 'PPG Waveforms', icon: <Waves size={18} /> },
    { id: 'lab', label: 'Diagnostic Lab', icon: <FlaskConical size={18} /> },
    { id: 'nutrition', label: 'Nutrition AI', icon: <Apple size={18} /> },
    { id: 'research', label: 'Research Hub', icon: <Globe size={18} /> },
    { id: 'analysis', label: 'Insights', icon: <BarChart3 size={18} /> },
  ];

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatInput.trim()) return;

    const userMessage = chatInput;
    setChatInput('');
    setChatHistory(prev => [...prev, { role: 'user', text: userMessage }]);
    setIsTyping(true);

    try {
      const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });
      const response = await ai.models.generateContent({
        model: 'gemini-3-flash-preview',
        contents: `Context: You are VitalSense AI, a clinical assistant for a smart anemia wearable. 
        Help the user understand their sensor data, explain anemia concepts (Hb, MCV, PPG), 
        and provide professional medical context. User says: "${userMessage}"`,
      });
      setChatHistory(prev => [...prev, { role: 'ai', text: response.text }]);
    } catch (err) {
      setChatHistory(prev => [...prev, { role: 'ai', text: "I'm having trouble connecting right now. Please try again later." }]);
    } finally {
      setIsTyping(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col md:flex-row relative bg-gray-50">
      {/* Sidebar */}
      <aside className="w-full md:w-64 bg-white border-r border-gray-200 flex-shrink-0 z-20 flex flex-col h-screen sticky top-0">
        <div className="p-5 border-b border-gray-100 bg-white">
          <div className="flex items-center gap-2.5">
            <div className="bg-red-600 p-2 rounded-lg text-white">
              <Activity size={20} />
            </div>
            <div>
              <h1 className="font-bold text-lg text-slate-900 leading-none">VitalSense<span className="text-red-600">AI</span></h1>
              <p className="text-[9px] font-medium text-slate-400 uppercase tracking-wider mt-0.5">Bio-Telemetry Suite</p>
            </div>
          </div>
        </div>
        
        <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
          <p className="px-3 pb-2 text-[10px] font-semibold text-slate-400 uppercase tracking-wider">Medical Analysis</p>
          {navItems.map((item) => (
            <button
              key={item.id}
              onClick={() => onTabChange(item.id)}
              className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                activeTab === item.id 
                ? 'bg-slate-900 text-white' 
                : 'text-slate-600 hover:bg-gray-50 hover:text-slate-900'
              }`}
            >
              <span className={`${activeTab === item.id ? 'text-white' : 'text-slate-400'}`}>{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="p-4 border-t border-gray-100 bg-white space-y-4">
          <button 
            onClick={() => setIsAssistantOpen(true)}
            className="w-full flex items-center justify-between px-4 py-3 bg-slate-900 text-white rounded-xl text-sm font-semibold transition-all hover:bg-slate-800 group"
          >
            <div className="flex items-center gap-2">
              <Bot size={18} className="text-red-400" />
              Ask BloodWise AI
            </div>
            <Sparkles size={16} />
          </button>

          {/* ESP32 Connectivity Card */}
          <div className={`relative overflow-hidden rounded-xl border transition-all p-4 ${
            sensorConnected 
              ? 'bg-green-50 border-green-200' 
              : 'bg-gray-50 border-gray-200'
          }`}>
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <div className={`p-1.5 rounded-lg ${sensorConnected ? 'bg-green-100 text-green-600' : 'bg-gray-200 text-gray-500'}`}>
                  <Bluetooth size={16} />
                </div>
                <div>
                  <span className="text-[9px] font-semibold uppercase tracking-wide text-slate-400 block leading-none">Vitals Hub</span>
                  <span className={`text-[10px] font-semibold ${sensorConnected ? 'text-slate-900' : 'text-slate-500'}`}>ESP32-S3 Core</span>
                </div>
              </div>
            </div>

            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${sensorConnected ? 'bg-green-500 animate-pulse' : 'bg-gray-300'}`}></div>
                <span className={`text-xs font-semibold ${sensorConnected ? 'text-slate-900' : 'text-slate-500'}`}>
                  {sensorConnected ? 'Live Syncing' : 'Disconnected'}
                </span>
              </div>
              
              {sensorConnected && (
                <div className="flex items-center gap-1">
                  <Signal size={14} className="text-green-600" />
                  <span className="text-[10px] font-semibold text-green-600">{Math.abs(rssiValue)} dBm</span>
                </div>
              )}
            </div>
            
            <p className="text-[9px] text-slate-400 font-medium mt-2">
              {sensorConnected ? 'Encrypted Channel #09' : 'Attempting reconnection...'}
            </p>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 flex flex-col min-h-screen">
        {/* Top Header Bar */}
        <header className="bg-slate-900 text-white px-6 py-3 flex items-center justify-between border-b border-slate-800 sticky top-0 z-10">
          <h2 className="text-sm font-medium">VitalSense AI Anemia Diagnostic Suite</h2>
          <div className="flex items-center gap-4">
            <button className="text-xs font-medium hover:text-gray-300 transition-colors flex items-center gap-1">
              <Cpu size={14} />
              Device
            </button>
            <button className="text-xs font-medium hover:text-gray-300 transition-colors">
              <RefreshCw size={14} />
            </button>
            <button className="text-xs font-medium hover:text-gray-300 transition-colors">
              <Maximize2 size={14} />
            </button>
          </div>
        </header>

        {/* User Profile and Connection Status Bar */}
        <div className="bg-white border-b border-gray-200 px-6 py-3">
          <div className="flex items-center justify-end gap-3">
            {/* User Profile */}
            {userProfileComponent}
            
            <div className={`flex items-center gap-2 px-3 py-1.5 rounded-full text-[10px] font-semibold ${
              sensorConnected ? 'bg-green-50 text-green-700' : 'bg-gray-100 text-gray-600'
            }`}>
              <div className={`w-1.5 h-1.5 rounded-full ${sensorConnected ? 'bg-green-500' : 'bg-gray-400'}`}></div>
              Sync Integrity: {sensorConnected ? 'Optimal' : 'Lost'}
            </div>
            
            <button className="p-2 hover:bg-gray-100 rounded-lg transition-colors">
              <Bell size={18} className="text-slate-600" />
            </button>
          </div>
        </div>

        {/* Page Content */}
        <div className="flex-1 bg-gray-50 overflow-auto">
          {children}
        </div>
      </main>

      {/* BloodWise AI Assistant Modal */}
      {isAssistantOpen && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between p-6 border-b border-gray-200">
              <div className="flex items-center gap-3">
                <div className="bg-red-600 p-2 rounded-lg text-white">
                  <Bot size={20} />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-slate-900">BloodWise AI</h3>
                  <p className="text-xs text-slate-500">Medical AI Assistant</p>
                </div>
              </div>
              <button onClick={() => setIsAssistantOpen(false)} className="p-2 hover:bg-gray-100 rounded-lg transition-colors">
                <X size={20} className="text-slate-600" />
              </button>
            </div>

            <div className="flex-1 overflow-y-auto p-6 space-y-4">
              {chatHistory.length === 0 ? (
                <div className="text-center py-12">
                  <div className="bg-red-50 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                    <Sparkles size={32} className="text-red-600" />
                  </div>
                  <h4 className="text-lg font-bold text-slate-900 mb-2">Diagnostics & Guidance</h4>
                  <p className="text-sm text-slate-500 max-w-md mx-auto">
                    Ask me to synthesize your PPG waveforms, analyze recent hemoglobin trends, or provide dietary advice based on your anemia profile.
                  </p>
                </div>
              ) : (
                chatHistory.map((msg, idx) => (
                  <div key={idx} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                    {msg.role === 'ai' && (
                      <div className="bg-red-100 p-2 rounded-lg shrink-0">
                        <Bot size={16} className="text-red-600" />
                      </div>
                    )}
                    <div className={`max-w-[80%] p-4 rounded-2xl ${
                      msg.role === 'user' 
                        ? 'bg-slate-900 text-white' 
                        : 'bg-gray-100 text-slate-900'
                    }`}>
                      <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.text}</p>
                    </div>
                  </div>
                ))
              )}
              {isTyping && (
                <div className="flex gap-3">
                  <div className="bg-red-100 p-2 rounded-lg">
                    <Bot size={16} className="text-red-600" />
                  </div>
                  <div className="bg-gray-100 p-4 rounded-2xl">
                    <Loader2 size={16} className="animate-spin text-slate-600" />
                  </div>
                </div>
              )}
            </div>

            <form onSubmit={handleSendMessage} className="p-6 border-t border-gray-200">
              <div className="relative">
                <input 
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Ask about your waveforms, hemoglobin, or dietary advice..."
                  className="w-full bg-gray-50 border border-gray-200 rounded-xl px-4 py-3 pr-12 text-sm focus:ring-2 focus:ring-red-100 focus:border-red-400 outline-none transition-all"
                />
                <button 
                  type="submit"
                  disabled={isTyping || !chatInput.trim()}
                  className="absolute right-2 top-2 bg-red-600 text-white p-2 rounded-lg hover:bg-red-700 transition-all disabled:opacity-50"
                >
                  <Send size={16} />
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};