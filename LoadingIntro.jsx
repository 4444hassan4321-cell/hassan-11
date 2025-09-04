import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';

const LoadingIntro = ({ progress }) => {
  const [currentMessage, setCurrentMessage] = useState('تهيئة النظام...');
  
  const messages = [
    'تهيئة النظام...',
    'تحميل الصياد الذكي...',
    'ربط الشبكات...',
    'تفعيل المؤثرات البصرية...',
    'مرحباً بك في Hassan-Core'
  ];

  useEffect(() => {
    const messageIndex = Math.floor((progress / 100) * messages.length);
    if (messageIndex < messages.length) {
      setCurrentMessage(messages[messageIndex]);
    }
  }, [progress]);

  return (
    <motion.div 
      className="fixed inset-0 bg-dark-bg flex flex-col items-center justify-center z-50"
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.5 }}
    >
      {/* Holographic Logo */}
      <motion.div
        className="mb-8"
        initial={{ scale: 0.5, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        transition={{ duration: 1, delay: 0.2 }}
      >
        <div className="relative">
          <motion.h1 
            className="text-6xl md:text-8xl font-cyber font-black text-transparent bg-clip-text bg-gradient-to-r from-cyber-blue via-cyber-purple to-cyber-pink neon-glow"
            animate={{ 
              textShadow: [
                '0 0 20px #00f5ff',
                '0 0 40px #8b5cf6',
                '0 0 20px #ec4899',
                '0 0 40px #00f5ff'
              ]
            }}
            transition={{ duration: 2, repeat: Infinity }}
          >
            HASSAN-CORE
          </motion.h1>
          
          {/* Glitch overlay */}
          <motion.div
            className="absolute inset-0 text-6xl md:text-8xl font-cyber font-black text-cyber-pink opacity-30"
            animate={{ 
              x: [0, -2, 2, 0],
              y: [0, 2, -2, 0]
            }}
            transition={{ duration: 0.1, repeat: Infinity, repeatType: 'mirror' }}
          >
            HASSAN-CORE
          </motion.div>
        </div>
      </motion.div>

      {/* Subtitle */}
      <motion.p 
        className="text-xl md:text-2xl text-cyber-purple mb-12 font-arabic text-center"
        initial={{ y: 20, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.8, delay: 0.5 }}
      >
        الصياد الذكي للعملات الرقمية
      </motion.p>

      {/* Loading Progress */}
      <div className="w-80 md:w-96 mb-8">
        <div className="flex justify-between items-center mb-2">
          <span className="text-cyber-blue font-mono">{Math.round(progress)}%</span>
          <span className="text-cyber-green font-arabic text-sm">{currentMessage}</span>
        </div>
        
        <div className="relative h-2 bg-dark-surface rounded-full overflow-hidden neon-border">
          <motion.div
            className="h-full bg-gradient-to-r from-cyber-blue via-cyber-purple to-cyber-pink"
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.5, ease: "easeOut" }}
          />
          
          {/* Scanning line effect */}
          <motion.div
            className="absolute top-0 h-full w-1 bg-white opacity-80"
            animate={{ 
              x: [`${Math.max(0, progress - 5)}%`, `${progress}%`]
            }}
            transition={{ duration: 0.3, ease: "easeOut" }}
          />
        </div>
      </div>

      {/* Loading Animation */}
      <motion.div
        className="relative"
        animate={{ rotate: 360 }}
        transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
      >
        <div className="w-16 h-16 border-4 border-cyber-blue border-t-transparent rounded-full"></div>
        
        {/* Inner spinning ring */}
        <motion.div
          className="absolute inset-2 w-8 h-8 border-2 border-cyber-purple border-b-transparent rounded-full"
          animate={{ rotate: -360 }}
          transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
        />
      </motion.div>

      {/* Floating particles */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        {[...Array(20)].map((_, i) => (
          <motion.div
            key={i}
            className="absolute w-1 h-1 bg-cyber-blue rounded-full"
            style={{
              left: `${Math.random() * 100}%`,
              top: `${Math.random() * 100}%`,
            }}
            animate={{
              y: [0, -20, 0],
              opacity: [0, 1, 0],
              scale: [0, 1, 0]
            }}
            transition={{
              duration: 3,
              repeat: Infinity,
              delay: Math.random() * 2,
              ease: "easeInOut"
            }}
          />
        ))}
      </div>

      {/* Bottom text */}
      <motion.div
        className="absolute bottom-8 text-center"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 1 }}
      >
        <p className="text-cyber-gold font-arabic text-sm mb-2">
          نظام متقدم للبحث عن المحافظ النشطة
        </p>
        <p className="text-cyber-green font-mono text-xs">
          Powered by Smart Hunter Technology
        </p>
      </motion.div>
    </motion.div>
  );
};

export default LoadingIntro;

