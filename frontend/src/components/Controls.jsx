import React from 'react';
import { Power, ShieldAlert, Navigation, Home, RefreshCw, Hand } from 'lucide-react';

const Controls = ({ telemetry, sendCommand }) => {
    const handleArm = () => {
        sendCommand({ action: 'arm' });
    };

    const handleDisarm = () => {
        sendCommand({ action: 'disarm' });
    };

    const handleModeChange = (mode) => {
        sendCommand({ action: 'set_mode', mode });
    };

    // Helper mode definitions
    const modeButtons = [
        { id: 'GUIDED', icon: <Navigation size={14} />, color: 'bg-indigo-500/20 text-indigo-300 border-indigo-500/30 hover:bg-indigo-500/40' },
        { id: 'AUTO', icon: <RefreshCw size={14} />, color: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/40' },
        { id: 'RTL', icon: <Home size={14} />, color: 'bg-amber-500/20 text-amber-300 border-amber-500/30 hover:bg-amber-500/40' },
        { id: 'LOITER', icon: <Hand size={14} />, color: 'bg-sky-500/20 text-sky-300 border-sky-500/30 hover:bg-sky-500/40' },
    ];

    return (
        <div className="glass-panel p-5 w-full flex flex-col gap-6 text-white" style={{ pointerEvents: 'auto' }}>
            <h2 className="text-xl font-bold tracking-widest text-[#4f46e5] border-b border-white/10 pb-3">CONTROLS</h2>

            {/* Arm State */}
            <div className="flex flex-col gap-3">
                <span className="text-[10px] text-gray-400 font-semibold tracking-widest uppercase">Flight System</span>
                <div className="flex gap-3">
                    <button
                        onClick={handleArm}
                        className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-bold transition-all duration-300 ${telemetry.armed ? 'bg-black/40 text-gray-500 cursor-not-allowed border border-white/5' : 'bg-red-500/20 text-red-400 hover:bg-red-500/40 border border-red-500/50 hover:shadow-[0_0_15px_rgba(239,68,68,0.5)]'}`}
                        disabled={telemetry.armed}
                    >
                        <Power size={18} />
                        ARM
                    </button>
                    <button
                        onClick={handleDisarm}
                        className={`flex-1 flex items-center justify-center gap-2 py-3 rounded-xl font-bold transition-all duration-300 ${!telemetry.armed ? 'bg-black/40 text-gray-500 cursor-not-allowed border border-white/5' : 'bg-yellow-500/20 text-yellow-400 hover:bg-yellow-500/40 border border-yellow-500/50 hover:shadow-[0_0_15px_rgba(234,179,8,0.5)]'}`}
                        disabled={!telemetry.armed}
                    >
                        <ShieldAlert size={18} />
                        DISARM
                    </button>
                </div>
            </div>

            {/* Flight Modes */}
            <div className="flex flex-col gap-3">
                <div className="flex justify-between items-center">
                    <span className="text-[10px] text-gray-400 font-semibold tracking-widest uppercase">Flight Mode</span>
                    <span className="text-xs font-mono font-bold text-indigo-300 bg-indigo-500/20 px-3 py-1 rounded-full border border-indigo-500/30">{telemetry.mode || 'UNKNOWN'}</span>
                </div>
                <div className="grid grid-cols-2 gap-3">
                    {modeButtons.map((btn) => (
                        <button
                            key={btn.id}
                            onClick={() => handleModeChange(btn.id)}
                            className={`py-3 rounded-xl text-xs font-semibold tracking-widest transition-all duration-300 flex items-center justify-center gap-2 border ${telemetry.mode === btn.id ? btn.color + ' shadow-[0_0_10px_rgba(255,255,255,0.1)]' : 'bg-black/40 border-white/10 text-gray-300 hover:text-white hover:bg-white/10'}`}
                        >
                            {btn.icon}
                            {btn.id}
                        </button>
                    ))}
                </div>
            </div>
        </div>
    );
};

export default Controls;
