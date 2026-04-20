import { useEffect, useRef, useState } from 'react';

interface SensorData {
  heartRate: number;
  spO2: number;
  temperature: number;
  motion: {
    x: number;
    y: number;
    z: number;
    detected: boolean;
  };
  redIntensity: number;
  irIntensity: number;
  perfusionIndex: number;
  ratioRedIr: number;
  hemoglobin: number;
  severity: string;
  severityLevel: number;
  severityDescription: string;
  recommendedAction: string;
  severityColor: string;
  urgency: string;
  possibleCauses: Array<any>;
}

interface WebSocketMessage {
  type: string;
  timestamp: string;
  connected: boolean;
  data: SensorData;
}

export const useWebSocket = (url: string) => {
  const [data, setData] = useState<SensorData | null>(null);
  const [connected, setConnected] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<number | null>(null);

  const connect = () => {
    try {
      const ws = new WebSocket(url);
      
      ws.onopen = () => {
        console.log('[WebSocket] Connected');
        setConnected(true);
        setError(null);
      };
      
      ws.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          
          if (message.type === 'sensor_data') {
            setData(message.data);
            console.log('[WebSocket] Data received:', message.data);
          }
        } catch (err) {
          console.error('[WebSocket] Parse error:', err);
        }
      };
      
      ws.onerror = (event) => {
        console.error('[WebSocket] Error:', event);
        setError('WebSocket connection error');
      };
      
      ws.onclose = () => {
        console.log('[WebSocket] Disconnected');
        setConnected(false);
        
        // Attempt to reconnect after 3 seconds
        reconnectTimeoutRef.current = window.setTimeout(() => {
          console.log('[WebSocket] Attempting to reconnect...');
          connect();
        }, 3000);
      };
      
      wsRef.current = ws;
    } catch (err) {
      console.error('[WebSocket] Connection failed:', err);
      setError('Failed to connect to WebSocket server');
    }
  };

  useEffect(() => {
    connect();
    
    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, [url]);

  const sendMessage = (message: any) => {
    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify(message));
    }
  };

  return { data, connected, error, sendMessage };
};
