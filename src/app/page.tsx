"use client";

import React, { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { EffectComposer, RenderPass, BloomEffect, EffectPass, NoiseEffect, VignetteEffect, ChromaticAberrationEffect } from 'postprocessing';

export default function PA_STT_Hologram() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [stats, setStats] = useState({ buildings: 0, maxSubsidence: 0, riskLevel: 'NOMINAL' });

  useEffect(() => {
    if (!containerRef.current) return;

    // --- 1. CORE ENGINE SETUP ---
    const scene = new THREE.Scene();
    scene.background = new THREE.Color('#020205');
    scene.fog = new THREE.FogExp2('#020205', 0.0015);

    const camera = new THREE.PerspectiveCamera(40, window.innerWidth / window.innerHeight, 0.1, 10000);
    camera.position.set(400, 350, 400);

    const renderer = new THREE.WebGLRenderer({
      antialias: false, // Post-processing handles AA better
      powerPreference: "high-performance"
    });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    containerRef.current.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.maxPolarAngle = Math.PI / 2.1;

    // --- 2. LIGHTING (CINEMATIC) ---
    const ambientLight = new THREE.AmbientLight(0x4040ff, 0.2);
    scene.add(ambientLight);

    const topLight = new THREE.DirectionalLight(0xffffff, 1.5);
    topLight.position.set(100, 500, 100);
    scene.add(topLight);

    const sideLight = new THREE.PointLight(0x00ffff, 2, 1000);
    sideLight.position.set(-200, 100, -200);
    scene.add(sideLight);

    // --- 3. SHADER DEFINITIONS ---
    const riskUniforms = {
      uTime: { value: 0 },
      uGlowColor: { value: new THREE.Color(0xff3300) }
    };

    // --- 4. DATA ARCHITECTURE ---
    fetch('/data/buildings.json')
      .then(res => res.json())
      .then(data => {
        const bbox = data.metadata.bbox;
        const centerLon = (bbox[1] + bbox[3]) / 2;
        const centerLat = (bbox[0] + bbox[2]) / 2;
        const scale = 80000;

        let maxSub = 0;
        let highRiskCount = 0;

        data.features.forEach((building: any) => {
          const coords = building.geometry.coordinates[0];
          const height = building.properties.height || 15;
          const risk = building.properties.risk_score || 0;
          const velocity = building.properties.min_velocity || 0;

          if (velocity < maxSub) maxSub = velocity;
          if (risk > 0.7) highRiskCount++;

          const shape = new THREE.Shape();
          coords.forEach((p: any, i: number) => {
            const x = (p[0] - centerLon) * scale;
            const y = (p[1] - centerLat) * scale;
            if (i === 0) shape.moveTo(x, y);
            else shape.lineTo(x, y);
          });

          const extrudeSettings = { depth: height, bevelEnabled: false };
          const geometry = new THREE.ExtrudeGeometry(shape, extrudeSettings);
          geometry.rotateX(-Math.PI / 2);

          // PBR Material with Holographic Overlays
          const material = new THREE.MeshStandardMaterial({
            color: new THREE.Color().setHSL(0.5 - risk * 0.5, 0.8, 0.1),
            metalness: 0.9,
            roughness: 0.1,
            transparent: true,
            opacity: 0.9,
          });

          // Inject Risk Pulse Shader
          material.onBeforeCompile = (shader) => {
            shader.uniforms.uTime = riskUniforms.uTime;
            shader.uniforms.uRisk = { value: risk };

            shader.fragmentShader = `
              uniform float uTime;
              uniform float uRisk;
              ${shader.fragmentShader}
            `.replace(
              `#include <dithering_fragment>`,
              `#include <dithering_fragment>
               if (uRisk > 0.7) {
                 float pulse = sin(uTime * 4.0) * 0.5 + 0.5;
                 gl_FragColor.rgb += vec3(1.0, 0.1, 0.1) * pulse * (uRisk - 0.7) * 2.0;
               }
               // Holographic scanline
               float scanline = sin(vViewPosition.y * 500.0 + uTime * 2.0) * 0.05;
               gl_FragColor.rgb += vec3(0.0, 0.5, 1.0) * scanline;
              `
            );
          };

          const mesh = new THREE.Mesh(geometry, material);
          scene.add(mesh);

          // Wireframe Overlay
          const edges = new THREE.EdgesGeometry(geometry);
          const wireMat = new THREE.LineBasicMaterial({
            color: risk > 0.7 ? 0xff3333 : 0x00ffff,
            transparent: true,
            opacity: 0.2 + risk * 0.5
          });
          scene.add(new THREE.LineSegments(edges, wireMat));
        });

        setStats({
          buildings: data.features.length,
          maxSubsidence: Math.abs(maxSub),
          riskLevel: highRiskCount > 0 ? 'WARNING' : 'NOMINAL'
        });
      });

    // --- 5. POST-PROCESSING (GEMINI CINEMATIC LOOK) ---
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));

    // Heavy Bloom for the "Hologram" glow
    const bloom = new BloomEffect({
      intensity: 1.5,
      luminanceThreshold: 0.1,
      luminanceSmoothing: 0.9,
      mipmapBlur: true
    });

    const chromaticAberration = new ChromaticAberrationEffect({
      offset: new THREE.Vector2(0.0015, 0.0015)
    });

    const vignette = new VignetteEffect({
      eskil: false,
      offset: 0.35,
      darkness: 0.5
    });

    composer.addPass(new EffectPass(camera, bloom, chromaticAberration, vignette, new NoiseEffect({ opacity: 0.05 })));

    // --- 6. ENVIRONMENT ---
    const grid = new THREE.GridHelper(2000, 40, 0x00ffff, 0x001122);
    grid.position.y = -1;
    scene.add(grid);

    // --- 7. ANIMATION ---
    const clock = new THREE.Clock();
    const animate = () => {
      const delta = clock.getDelta();
      const elapsed = clock.getElapsedTime();

      riskUniforms.uTime.value = elapsed;

      controls.update();
      composer.render(delta);
      requestAnimationFrame(animate);
    };
    animate();

    const handleResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
      composer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      containerRef.current?.removeChild(renderer.domElement);
      renderer.dispose();
    };
  }, []);

  return (
    <div className="relative w-full h-screen bg-black overflow-hidden font-sans">
      <div ref={containerRef} className="w-full h-full" />

      {/* CINEMATIC HUD OVERLAY */}
      <div className="absolute inset-0 pointer-events-none p-10 flex flex-col justify-between">

        {/* TOP BAR */}
        <div className="flex justify-between items-start">
          <div className="backdrop-blur-md bg-black/40 border-l-4 border-cyan-500 p-6 rounded-r-xl border-y border-r border-white/10">
            <h1 className="text-3xl font-black tracking-tighter text-white uppercase italic">
              PA-STT <span className="text-cyan-400">Tactical</span>
            </h1>
            <div className="flex items-center gap-4 mt-2">
              <span className="w-2 h-2 rounded-full bg-cyan-500 animate-pulse" />
              <p className="text-[10px] tracking-[3px] text-cyan-300 font-bold uppercase">
                Active InSAR Stream: Capella-X
              </p>
            </div>
          </div>

          <div className="backdrop-blur-md bg-black/40 border border-white/10 p-4 rounded-xl flex gap-8">
            <div className="text-center">
              <p className="text-[9px] text-zinc-500 uppercase font-black">Buildings</p>
              <p className="text-xl font-mono text-white">{stats.buildings}</p>
            </div>
            <div className="w-[1px] bg-white/10" />
            <div className="text-center">
              <p className="text-[9px] text-zinc-500 uppercase font-black">Max Sub.</p>
              <p className="text-xl font-mono text-red-500">{stats.maxSubsidence.toFixed(1)}<small className="text-[10px]">mm</small></p>
            </div>
          </div>
        </div>

        {/* BOTTOM DASHBOARD */}
        <div className="flex justify-between items-end">
          <div className="space-y-4">
            <div className={`backdrop-blur-lg border-l-4 p-5 rounded-r-xl border border-y border-r border-white/10 ${stats.riskLevel === 'WARNING' ? 'bg-red-950/20 border-red-500' : 'bg-emerald-950/20 border-emerald-500'}`}>
              <div className="flex items-center gap-3">
                <div className={`w-3 h-3 rounded-full ${stats.riskLevel === 'WARNING' ? 'bg-red-500 animate-ping' : 'bg-emerald-500'}`} />
                <div>
                  <p className="text-[10px] text-zinc-400 font-bold uppercase leading-none">System Status</p>
                  <p className={`text-2xl font-black italic tracking-tighter ${stats.riskLevel === 'WARNING' ? 'text-red-400' : 'text-emerald-400'}`}>
                    {stats.riskLevel}
                  </p>
                </div>
              </div>
            </div>

            <div className="backdrop-blur-md bg-black/40 border border-white/10 p-4 rounded-xl max-w-[280px]">
              <p className="text-[10px] text-zinc-500 leading-relaxed uppercase font-bold tracking-wider">
                Inference Engine: Physics-Aware Spatio-Temporal Transformer (PA-STT v2.4)
              </p>
              <div className="mt-3 h-1 w-full bg-zinc-800 rounded-full overflow-hidden">
                <div className="h-full bg-cyan-500 w-2/3 animate-[loading_2s_ease-in-out_infinite]" />
              </div>
            </div>
          </div>

          <div className="text-right">
            <div className="inline-block p-4 bg-cyan-500/10 border border-cyan-500/20 rounded-xl mb-4">
              <p className="text-[11px] font-mono text-cyan-400 uppercase tracking-widest">
                Lat: 43.6041 / Lon: 1.4442
              </p>
              <p className="text-[10px] font-mono text-cyan-700 mt-1">
                IEEE DFC 2026 Submission Node
              </p>
            </div>
          </div>
        </div>

      </div>

      <style jsx>{`
        @keyframes loading {
          0% { transform: translateX(-100%); }
          100% { transform: translateX(200%); }
        }
      `}</style>
    </div>
  );
}
