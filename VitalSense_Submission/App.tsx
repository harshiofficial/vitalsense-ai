import React, { useState, useEffect, useRef } from 'react';
import { Layout } from './components/Layout';
import { Dashboard } from './components/Dashboard';
import { PredictionTool } from './components/PredictionTool';
import { ModelAnalysis } from './components/ModelAnalysis';
import { SignalViewer } from './components/SignalViewer';
import { NutritionGuide } from './components/NutritionGuide';
import { ResearchHub } from './components/ResearchHub';
import { UserProfile, UserProfile as UserProfileType } from './components/UserProfile';
import { PatientMetrics } from './types';
import { useWebSocket } from './useWebSocket';

type Tab = 'dashboard' | 'signals' | 'nutrition' | 'lab' | 'analysis' | 'research';

const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<Tab>('dashboard');
  const wsRef = useRef<WebSocket | null>(null);
  
  // WebSocket connection for real-time data
  const { data: wsData, connected: wsConnected } = useWebSocket('ws://localhost:8765');
  
  // Store WebSocket reference
  useEffect(() => {
    const ws = new WebSocket('ws://localhost:8765');
    wsRef.current = ws;
    
    return () => {
      ws.close();
    };
  }, []);
  
  // Handle user profile updates
  const handleProfileUpdate = (profile: UserProfileType) => {
    console.log('Profile updated:', profile);
    
    // Send profile to WebSocket server
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({
        type: 'update_user_profile',
        profile: profile
      }));
    }
  };
  
  // Simulated Live State (fallback if WebSocket not connected)
  const [liveData, setLiveData] = useState<PatientMetrics>({
    redIntensity: 45200,
    irIntensity: 41800,
    perfusionIndex: 1.2,
    ratioRedIr: 1.08,
    heartRate: 72,
    spO2: 98,
    temperature: 36.6,
    mcv: 88,
    hemoglobin: 13.5,
    gender: 'Male',
    age: 28,
    motion: { x: 0.01, y: 0.02, z: 0.98, detected: false },
    connected: false,
    preferences: ['Mediterranean', 'High Protein', 'Low Sugar'],
    allergies: ['Gluten', 'Lactose'],
    severity: 'Normal',
    severityLevel: 0,
    severityDescription: 'No anemia detected',
    recommendedAction: 'Continue healthy lifestyle',
    severityColor: 'green',
    urgency: 'none'
  });

  // Update liveData when WebSocket data arrives
  useEffect(() => {
    if (wsData) {
      console.log('[App] WebSocket data received:', wsData);
      setLiveData(prev => ({
        ...prev,
        heartRate: wsData.heartRate,
        spO2: wsData.spO2,
        temperature: wsData.temperature,
        redIntensity: wsData.redIntensity,
        irIntensity: wsData.irIntensity,
        perfusionIndex: wsData.perfusionIndex,
        ratioRedIr: wsData.ratioRedIr,
        hemoglobin: wsData.hemoglobin,
        motion: wsData.motion,
        connected: wsConnected,
        severity: wsData.severity,
        severityLevel: wsData.severityLevel,
        severityDescription: wsData.severityDescription,
        recommendedAction: wsData.recommendedAction,
        severityColor: wsData.severityColor,
        urgency: wsData.urgency
      }));
    }
  }, [wsData, wsConnected]);

  // Fallback simulation ONLY if WebSocket not connected
  useEffect(() => {
    if (!wsConnected) {
      console.log('[App] WebSocket disconnected, using simulation');
      const interval = setInterval(() => {
        setLiveData(prev => ({
          ...prev,
          heartRate: prev.heartRate + (Math.random() > 0.5 ? 1 : -1) * Math.random(),
          redIntensity: prev.redIntensity + (Math.random() - 0.5) * 10,
          irIntensity: prev.irIntensity + (Math.random() - 0.5) * 10,
          motion: {
            x: (Math.random() - 0.5) * 0.1,
            y: (Math.random() - 0.5) * 0.1,
            z: 1.0 + (Math.random() - 0.5) * 0.05,
            detected: Math.random() > 0.95
          },
          connected: false
        }));
      }, 1000);
      return () => clearInterval(interval);
    } else {
      console.log('[App] WebSocket connected, using real data');
    }
  }, [wsConnected]);

  return (
    <Layout 
      activeTab={activeTab} 
      onTabChange={setActiveTab} 
      sensorConnected={wsConnected || liveData.connected}
      userProfileComponent={<UserProfile onProfileUpdate={handleProfileUpdate} />}
    >
      <div className="max-w-7xl mx-auto px-4 py-8">
        {activeTab === 'dashboard' && <Dashboard liveData={liveData} />}
        {activeTab === 'signals' && <SignalViewer />}
        {activeTab === 'nutrition' && <NutritionGuide metrics={liveData} />}
        {activeTab === 'lab' && <PredictionTool currentMetrics={liveData} />}
        {activeTab === 'analysis' && <ModelAnalysis />}
        {activeTab === 'research' && <ResearchHub />}
      </div>
    </Layout>
  );
};

export default App;
