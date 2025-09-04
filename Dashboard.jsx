import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Play, Pause, Activity, Zap, Target, Globe, Coins, Clock } from 'lucide-react';
import useSound from '../hooks/useSound';
import ParticleField from './ParticleField';
import HolographicGrid from './HolographicGrid';
import ResultsTable from './ResultsTable';

const Dashboard = () => {
  const [isScanning, setIsScanning] = useState(false);
  const [stats, setStats] = useState({
    totalChecked: 0,
    positiveResults: 0,
    currentSpeed: 0,
    uptime: 0
  });
  const [results, setResults] = useState([]);
  const [wsConnection, setWsConnection] = useState(null);
  const [showGoldenParticles, setShowGoldenParticles] = useState(false);
  
  const { playHover, playClick, playSuccess, playNotification } = useSound();

  // WebSocket connection
  useEffect(() => {
    const connectWebSocket = () => {
      const ws = new WebSocket('ws://localhost:8000/ws');
      
      ws.onopen = () => {
        console.log('WebSocket connected');
        setWsConnection(ws);
      };
      
      ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        
        if (data.type === 'status_update') {
          setStats(data.data.stats);
          setIsScanning(data.data.is_scanning);
        } else if (data.type === 'positive_result') {
          setResults(prev => [data.data, ...prev]);
          setShowGoldenParticles(true);
          playNotification();
          // Hide golden particles after 5 seconds
          setTimeout(() => setShowGoldenParticles(false), 5000);
        }
      };
      
      ws.onclose = () => {
        console.log('WebSocket disconnected');
        setWsConnection(null);
        // Reconnect after 3 seconds
        setTimeout(connectWebSocket, 3000);
      };
      
      ws.onerror = (error) => {
        console.error('WebSocket error:', error);
      };
    };

    connectWebSocket();

    return () => {
      if (wsConnection) {
        wsConnection.close();
      }
    };
  }, []);

  const handleStartStop = async () => {
    playClick();
    try {
      const endpoint = isScanning ? '/stop_scan' : '/start_scan';
      const response = await fetch(`http://localhost:8000${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (response.ok) {
        const data = await response.json();
        console.log(data.message);
        if (!isScanning) {
          playSuccess();
        }
      }
    } catch (error) {
      console.error('Error:', error);
    }
  };

  const formatNumber = (num) => {
    return new Intl.NumberFormat('ar-EG').format(num);
  };

  const formatTime = (seconds) => {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    return `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="min-h-screen p-6 scanlines relative">
      <ParticleField showGolden={showGoldenParticles} />
      <HolographicGrid />
      
      {/* Header */}
      <motion.div
        className="text-center mb-8"
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8 }}
      >
        <h1 className="text-5xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-green-400 to-yellow-400 arabic-text mb-4">
          الهاكر حسان
        </h1>
        <div className="text-xl text-yellow-400 font-mono">Hassan-Core Control Center</div>
        <div className="text-sm text-green-400 mt-2">السيادة الرقمية الفاخرة</div>
      </motion.div>

      {/* Main Control Panel */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        {/* Control Section */}
        <motion.div
          className="lg:col-span-1"
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          <div className="holo-card p-6 rounded-lg">
            <h2 className="text-2xl font-bold text-green-400 mb-6 text-center arabic-text">
              مركز التحكم
            </h2>
            
            <div className="space-y-4">
              <motion.button
                onClick={handleStartStop}
                onMouseEnter={playHover}
                className={`w-full neon-button ${isScanning ? 'neon-button-gold' : ''} rounded-lg flex items-center justify-center space-x-3`}
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                {isScanning ? <Pause size={24} /> : <Play size={24} />}
                <span className="text-lg font-bold">
                  {isScanning ? 'إيقاف المسح' : 'بدء المسح'}
                </span>
              </motion.button>

              <div className="grid grid-cols-2 gap-4 mt-6">
                <div className="text-center p-4 border border-green-400/30 rounded-lg">
                  <Activity className="mx-auto mb-2 text-green-400" size={24} />
                  <div className="text-sm text-green-400">الحالة</div>
                  <div className={`font-bold ${isScanning ? 'text-yellow-400' : 'text-gray-400'}`}>
                    {isScanning ? 'نشط' : 'متوقف'}
                  </div>
                </div>
                
                <div className="text-center p-4 border border-green-400/30 rounded-lg">
                  <Zap className="mx-auto mb-2 text-yellow-400" size={24} />
                  <div className="text-sm text-green-400">السرعة</div>
                  <div className="font-bold text-yellow-400">
                    {formatNumber(Math.floor(stats.currentSpeed))}/ث
                  </div>
                </div>
              </div>
            </div>
          </div>
        </motion.div>

        {/* Statistics Section */}
        <motion.div
          className="lg:col-span-2"
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
        >
          <div className="holo-card p-6 rounded-lg">
            <h2 className="text-2xl font-bold text-green-400 mb-6 text-center arabic-text">
              إحصائيات المسح
            </h2>
            
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="text-center p-4 border border-green-400/30 rounded-lg">
                <Target className="mx-auto mb-2 text-green-400" size={32} />
                <div className="text-sm text-green-400 mb-1">المحافظ المفحوصة</div>
                <div className="text-2xl font-bold text-white">
                  {formatNumber(stats.totalChecked)}
                </div>
              </div>
              
              <div className="text-center p-4 border border-yellow-400/30 rounded-lg">
                <Coins className="mx-auto mb-2 text-yellow-400" size={32} />
                <div className="text-sm text-green-400 mb-1">النتائج الإيجابية</div>
                <div className="text-2xl font-bold text-yellow-400">
                  {formatNumber(stats.positiveResults)}
                </div>
              </div>
              
              <div className="text-center p-4 border border-green-400/30 rounded-lg">
                <Globe className="mx-auto mb-2 text-green-400" size={32} />
                <div className="text-sm text-green-400 mb-1">الشبكات النشطة</div>
                <div className="text-2xl font-bold text-white">6</div>
              </div>
              
              <div className="text-center p-4 border border-green-400/30 rounded-lg">
                <Clock className="mx-auto mb-2 text-green-400" size={32} />
                <div className="text-sm text-green-400 mb-1">وقت التشغيل</div>
                <div className="text-lg font-bold text-white">
                  {formatTime(stats.uptime)}
                </div>
              </div>
            </div>
          </div>
        </motion.div>
      </div>

      {/* Results Section */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.8, delay: 0.6 }}
      >
        <ResultsTable results={results} />
      </motion.div>

      {/* Network Status Indicators */}
      <motion.div
        className="fixed bottom-6 right-6 space-y-2"
        initial={{ opacity: 0, x: 20 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.8, delay: 0.8 }}
      >
        {['Bitcoin', 'Ethereum', 'BSC', 'Solana', 'Litecoin', 'Tron'].map((network, index) => (
          <div key={network} className="flex items-center space-x-2 text-xs">
            <div className={`w-2 h-2 rounded-full ${isScanning ? 'bg-green-400 pulse-green' : 'bg-gray-600'}`} />
            <span className="text-green-400 font-mono">{network}</span>
          </div>
        ))}
      </motion.div>
    </div>
  );
};

export default Dashboard;

