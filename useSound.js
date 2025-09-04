import { useCallback, useRef } from 'react';

const useSound = () => {
  const audioContextRef = useRef(null);

  const initAudioContext = useCallback(() => {
    if (!audioContextRef.current) {
      audioContextRef.current = new (window.AudioContext || window.webkitAudioContext)();
    }
    return audioContextRef.current;
  }, []);

  const playBeep = useCallback((frequency = 800, duration = 100, volume = 0.1) => {
    const audioContext = initAudioContext();
    
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.setValueAtTime(frequency, audioContext.currentTime);
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0, audioContext.currentTime);
    gainNode.gain.linearRampToValueAtTime(volume, audioContext.currentTime + 0.01);
    gainNode.gain.exponentialRampToValueAtTime(0.001, audioContext.currentTime + duration / 1000);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + duration / 1000);
  }, [initAudioContext]);

  const playHover = useCallback(() => {
    playBeep(600, 50, 0.05);
  }, [playBeep]);

  const playClick = useCallback(() => {
    playBeep(1000, 100, 0.1);
  }, [playBeep]);

  const playSuccess = useCallback(() => {
    const audioContext = initAudioContext();
    
    // Play a sequence of ascending tones
    [800, 1000, 1200].forEach((freq, index) => {
      setTimeout(() => {
        playBeep(freq, 150, 0.08);
      }, index * 100);
    });
  }, [initAudioContext, playBeep]);

  const playError = useCallback(() => {
    playBeep(300, 200, 0.1);
  }, [playBeep]);

  const playNotification = useCallback(() => {
    const audioContext = initAudioContext();
    
    // Golden discovery sound - ascending then descending
    [1200, 1400, 1600, 1400, 1200].forEach((freq, index) => {
      setTimeout(() => {
        playBeep(freq, 100, 0.06);
      }, index * 80);
    });
  }, [initAudioContext, playBeep]);

  return {
    playHover,
    playClick,
    playSuccess,
    playError,
    playNotification,
    playBeep
  };
};

export default useSound;

