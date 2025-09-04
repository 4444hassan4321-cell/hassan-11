import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import './App.css';

// Import components
import LoadingIntro from './LoadingIntro.jsx';
import Dashboard from './Dashboard.jsx';
import MatrixBackground from './MatrixBackground.jsx';
import HolographicGrid from './HolographicGrid.jsx';
import ParticleField from './ParticleField.jsx';

function App() {
  const [isLoading, setIsLoading] = useState(true);
  const [loadingProgress, setLoadingProgress] = useState(0);

  useEffect(() => {
    // Simulate loading process
    const loadingSteps = [
      { progress: 20, message: 'تهيئة النظام...' },
      { progress: 40, message: 'تحميل الصياد الذكي...' },
      { progress: 60, message: 'ربط الشبكات...' },
      { progress: 80, message: 'تفعيل المؤثرات البصرية...' },
      { progress: 100, message: 'مرحباً بك في Hassan-Core' }
    ];

    let currentStep = 0;
    const interval = setInterval(() => {
      if (currentStep < loadingSteps.length) {
        setLoadingProgress(loadingSteps[currentStep].progress);
        currentStep++;
      } else {
        clearInterval(interval);
        setTimeout(() => setIsLoading(false), 1000);
      }
    }, 800);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="App min-h-screen bg-dark-bg text-white overflow-hidden">
      {/* Background Effects */}
      <MatrixBackground />
      <HolographicGrid />
      <ParticleField />
      
      <AnimatePresence mode="wait">
        {isLoading ? (
          <LoadingIntro 
            key="loading"
            progress={loadingProgress}
          />
        ) : (
          <motion.div
            key="dashboard"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ duration: 1 }}
            className="relative z-10"
          >
            <Dashboard />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default App;

