import React from 'react';

const HUD = ({ telemetry }) => {
    return (
        <div className="glass-panel p-6 w-80 text-white flex flex-col gap-6" style={{ pointerEvents: 'auto' }}>
            <div className="flex justify-between items-center border-b border-white/10 pb-4">
                <h2 className="text-xl font-bold tracking-widest text-indigo-400">FLIGHT HUD</h2>
                <div className={`h-3 w-3 rounded-full ${telemetry.armed ? 'bg-red-500 shadow-[0_0_12px_rgba(239,68,68,0.8)]' : 'bg-gray-500 shadow-inner'}`}></div>
            </div>

            <div className="grid grid-cols-2 gap-4">
                {/* Altitude */}
                <div className="bg-black/40 rounded-xl p-4 border border-white/5 flex flex-col">
                    <span className="text-[10px] tracking-widest text-gray-400 mb-1 font-semibold">ALTITUDE (m)</span>
                    <span className="text-2xl font-mono text-blue-400 hud-value">{telemetry.relative_alt.toFixed(1)}</span>
                </div>

                {/* Speed */}
                <div className="bg-black/40 rounded-xl p-4 border border-white/5 flex flex-col">
                    <span className="text-[10px] tracking-widest text-gray-400 mb-1 font-semibold">GROUND SPD</span>
                    <span className="text-2xl font-mono text-emerald-400 hud-value">
                        {Math.sqrt(telemetry.vx ** 2 + telemetry.vy ** 2).toFixed(1)}
                    </span>
                </div>

                {/* Yaw/Heading */}
                <div className="bg-black/40 rounded-xl p-4 border border-white/5 flex flex-col">
                    <span className="text-[10px] tracking-widest text-gray-400 mb-1 font-semibold">HEADING (deg)</span>
                    <span className="text-2xl font-mono text-amber-400 hud-value">
                        {((telemetry.yaw * 180) / Math.PI > 0 ? (telemetry.yaw * 180) / Math.PI : 360 + (telemetry.yaw * 180) / Math.PI).toFixed(0)}°
                    </span>
                </div>

                {/* Climb Rate */}
                <div className="bg-black/40 rounded-xl p-4 border border-white/5 flex flex-col">
                    <span className="text-[10px] tracking-widest text-gray-400 mb-1 font-semibold">CLIMB (m/s)</span>
                    <span className="text-2xl font-mono text-fuchsia-400 hud-value">{-telemetry.vz.toFixed(1)}</span>
                </div>
            </div>

            {/* Artificial Horizon */}
            <div className="relative w-full h-44 bg-gradient-to-b from-blue-900/60 to-amber-900/40 rounded-xl overflow-hidden border border-white/10 flex items-center justify-center shadow-inner">
                {/* Horizon Line Container */}
                <div
                    className="absolute w-[200%] h-[200%] flex flex-col transition-transform duration-100 ease-linear"
                    style={{
                        transform: `rotate(${telemetry.roll}rad) translateY(${telemetry.pitch * 60}px)`,
                    }}
                >
                    {/* Sky */}
                    <div className="flex-1 bg-sky-500/20"></div>
                    {/* Ground */}
                    <div className="flex-1 bg-amber-700/30 border-t-2 border-emerald-500"></div>
                </div>

                {/* Fixed Reticle overlay */}
                <div className="z-10 absolute w-4 h-4 border-2 border-red-500 rounded-full flex items-center justify-center">
                    <div className="w-1 h-1 bg-red-500 rounded-full"></div>
                </div>
                <div className="z-10 absolute w-16 h-0 border-t-2 border-red-500 opacity-90 left-1/2 -ml-24"></div>
                <div className="z-10 absolute w-16 h-0 border-t-2 border-red-500 opacity-90 right-1/2 -mr-24"></div>
            </div>
        </div>
    );
};

export default HUD;
