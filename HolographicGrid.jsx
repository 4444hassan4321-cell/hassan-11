import React, { useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import * as THREE from 'three';

function Grid() {
  const gridRef = useRef();
  
  useFrame((state) => {
    if (gridRef.current) {
      gridRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.5) * 0.1;
      gridRef.current.rotation.z = Math.sin(state.clock.elapsedTime * 0.3) * 0.05;
    }
  });

  const gridGeometry = new THREE.PlaneGeometry(100, 100, 50, 50);
  
  return (
    <mesh ref={gridRef} rotation={[-Math.PI / 2, 0, 0]} position={[0, -20, 0]}>
      <primitive object={gridGeometry} />
      <meshBasicMaterial 
        color="#39FF14" 
        wireframe 
        transparent 
        opacity={0.2}
      />
    </mesh>
  );
}

function FloatingRings() {
  const ringsRef = useRef();
  
  useFrame((state) => {
    if (ringsRef.current) {
      ringsRef.current.rotation.y = state.clock.elapsedTime * 0.5;
      ringsRef.current.rotation.x = Math.sin(state.clock.elapsedTime * 0.3) * 0.2;
    }
  });

  return (
    <group ref={ringsRef}>
      {[...Array(5)].map((_, i) => (
        <mesh key={i} position={[0, 0, 0]} rotation={[0, 0, (i * Math.PI) / 5]}>
          <ringGeometry args={[10 + i * 5, 12 + i * 5, 32]} />
          <meshBasicMaterial 
            color={i % 2 === 0 ? "#39FF14" : "#B48811"} 
            transparent 
            opacity={0.3}
            side={THREE.DoubleSide}
          />
        </mesh>
      ))}
    </group>
  );
}

const HolographicGrid = () => {
  return (
    <div className="fixed inset-0 -z-20">
      <Canvas
        camera={{ position: [0, 10, 50], fov: 75 }}
        style={{ background: 'transparent' }}
      >
        <Grid />
        <FloatingRings />
        <ambientLight intensity={0.5} />
      </Canvas>
    </div>
  );
};

export default HolographicGrid;

