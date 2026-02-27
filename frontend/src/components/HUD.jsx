import React from 'react';

const HUD = ({ telemetry }) => {
    // Extracting needed telemetry
    const rollDeg = (telemetry.roll * 180) / Math.PI || 0;
    const pitchDeg = (telemetry.pitch * 180) / Math.PI || 0;
    const headingDeg = telemetry.heading || 0;

    // We don't have missionDistance in the current mock telemetry, default to 0
    const distToWp = 0.00;
    // We don't have distToHome directly, calculate or default to 0
    const distToMav = 0.00;

    // Ground Speed calculation based on velocity
    const groundSpeed = Math.sqrt((telemetry.vx || 0) ** 2 + (telemetry.vy || 0) ** 2) || 0;
    const verticalSpeed = -(telemetry.vz || 0); // Assuming down is positive vz

    const getGpsStatusString = (fixType) => {
        switch (fixType) {
            case 0: return "No GPS";
            case 1: return "No Fix";
            case 2: return "2D Fix";
            case 3: return "3D Fix";
            case 4: return "DGPS";
            case 5: return "RTK Float";
            case 6: return "RTK Fixed";
            default: return "No GPS";
        }
    };
    const gpsStatusStr = `${getGpsStatusString(telemetry.gps_fix)} (${telemetry.satellites_visible || 0})`;

    return (
        <div className="flex flex-col w-[350px] shadow-2xl rounded-sm overflow-hidden border border-gray-600 bg-[#2b2b2b] pointer-events-auto">

            {/* ========================================================= */}
            {/* TOP HALF: ARTIFICIAL HORIZON */}
            {/* ========================================================= */}
            <div className="relative w-full h-[250px] bg-black overflow-hidden border-b-2 border-gray-900">

                {/* Rotating/Translating Horizon Background Group */}
                <div
                    className="absolute top-1/2 left-1/2 w-[200%] h-[200%] -translate-x-1/2 -translate-y-1/2 flex flex-col transition-transform duration-100 ease-linear"
                    style={{
                        transform: `translate(-50%, -50%) rotate(${-rollDeg}deg) translateY(${pitchDeg * 3}px)`
                    }}
                >
                    {/* Sky */}
                    <div className="flex-1 bg-[#5C9BDE]"></div>
                    {/* Ground */}
                    <div className="flex-1 bg-[#7B9A22]"></div>

                    {/* Pitch Ladder (Anchored to the rotating group) */}
                    <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 flex flex-col items-center justify-center space-y-[20px]">
                        {[20, 10, 0, -10, -20].map((pitchVal, idx) => (
                            <div key={idx} className="flex items-center space-x-2">
                                <span className={`text-[10px] font-bold text-white drop-shadow-md ${pitchVal === 0 ? 'opacity-0' : ''}`}>{pitchVal > 0 ? pitchVal : -pitchVal}</span>
                                <div className={`h-[2px] bg-white ${pitchVal === 0 ? 'w-[120px]' : 'w-[40px]'}`}></div>
                                <span className={`text-[10px] font-bold text-white drop-shadow-md ${pitchVal === 0 ? 'opacity-0' : ''}`}>{pitchVal > 0 ? pitchVal : -pitchVal}</span>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Fixed Center Reticle Pattern (Red) */}
                <div className="absolute top-1/2 left-1/2 w-[140px] h-[30px] -translate-x-1/2 -translate-y-1/2 flex items-center justify-between">
                    {/* Left line */}
                    <div className="w-[35px] h-[3px] bg-red-600 shadow-sm border border-red-900"></div>

                    {/* Center bracket */}
                    <div className="flex flex-col items-center">
                        {/* Top vertical notch */}
                        <div className="w-[3px] h-[10px] bg-red-600 shadow-sm border border-red-900 mb-1"></div>
                        <div className="w-[20px] h-[15px] border-b-4 border-l-4 border-r-4 border-red-600 shadow-sm"></div>
                    </div>

                    {/* Right line */}
                    <div className="w-[35px] h-[3px] bg-red-600 shadow-sm border border-red-900"></div>
                </div>

                {/* Top Heading Strip */}
                <div className="absolute top-0 w-full h-6 bg-black/60 flex items-center justify-center border-b border-white/20">
                    <span className="text-white font-bold tracking-wider font-mono shadow-black">{headingDeg.toFixed(0)}°</span>
                </div>

                {/* DISARMED WARNING (Centered) */}
                {!telemetry.armed && (
                    <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-[40px] z-20">
                        <span className="text-red-500 text-3xl font-extrabold tracking-widest drop-shadow-[0_2px_2px_rgba(0,0,0,1)] font-sans border-text">
                            DISARMED
                        </span>
                    </div>
                )}

                {/* Speed Tape (Left) */}
                <div className="absolute left-1 top-[10%] h-[80%] w-[45px] bg-[#333333]/80 border border-gray-500 rounded-sm flex flex-col justify-center items-center">
                    <div className="absolute -right-2 top-1/2 -translate-y-1/2 w-0 h-0 border-t-4 border-b-4 border-l-[8px] border-t-transparent border-b-transparent border-l-black"></div>
                    <span className="text-white font-bold font-mono text-lg">{groundSpeed.toFixed(1)}</span>
                    <span className="absolute -bottom-4 bg-black/80 text-white text-[9px] px-1 font-bold whitespace-nowrap">GS m/s</span>
                </div>

                {/* Altitude Tape (Right) */}
                <div className="absolute right-1 top-[10%] h-[80%] w-[45px] bg-[#333333]/80 border border-gray-500 rounded-sm flex flex-col justify-center items-center">
                    <div className="absolute -left-2 top-1/2 -translate-y-1/2 w-0 h-0 border-t-4 border-b-4 border-r-[8px] border-t-transparent border-b-transparent border-r-black"></div>
                    <span className="text-white font-bold font-mono text-lg">{telemetry.relative_alt.toFixed(1)}</span>
                    <span className="absolute -bottom-4 bg-black/80 text-white text-[9px] px-1 font-bold whitespace-nowrap">Alt m</span>
                </div>

                {/* Bottom Status Bar */}
                <div className="absolute bottom-0 w-full h-[18px] flex justify-between px-1 text-[11px] font-black drop-shadow-[0_1px_1px_rgba(0,0,0,1)]">
                    <span className="text-red-500">Bat: {telemetry.battery_voltage.toFixed(2)}v</span>
                    <span className={`${telemetry.gps_fix >= 3 ? 'text-green-500' : 'text-red-500'}`}>GPS: {gpsStatusStr}</span>
                </div>
            </div>

            {/* ========================================================= */}
            {/* BOTTOM HALF: MISSION PLANNER QUICK GRID */}
            {/* ========================================================= */}
            <div className="w-full flex flex-col bg-[#2b2b2b]">
                {/* Tabs Row */}
                <div className="flex h-7 bg-white">
                    {['Quick', 'Actions', 'Messages', 'PreFlight', 'Gauges'].map((tab, i) => (
                        <div key={tab} className={`flex-1 flex items-center justify-center text-[10px] font-semibold border-r border-gray-300 ${i === 0 ? 'bg-white text-black border-b-2 border-b-transparent border-t border-t-transparent' : 'bg-[#e2e2e2] text-gray-700 border-b border-b-gray-400'}`}>
                            {tab}
                        </div>
                    ))}
                </div>

                {/* 2x3 Data Grid */}
                <div className="grid grid-cols-2 gap-y-6 gap-x-2 py-6 px-4 font-sans border-t border-gray-500">

                    {/* Altitude */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">Altitude (m)</span>
                        <span className="text-[#dda0dd] text-3xl">{telemetry.relative_alt.toFixed(2)}</span>
                    </div>

                    {/* GroundSpeed */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">GroundSpeed (m/s)</span>
                        <span className="text-[#ffdab9] text-3xl">{groundSpeed.toFixed(2)}</span>
                    </div>

                    {/* Dist to WP */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">Dist to WP (m)</span>
                        <span className="text-[#ffb6c1] text-3xl">{distToWp.toFixed(2)}</span>
                    </div>

                    {/* Yaw */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">Yaw (deg)</span>
                        <span className="text-[#98fb98] text-3xl">{headingDeg.toFixed(2)}</span>
                    </div>

                    {/* Vertical Speed */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">Vertical Speed (m/s)</span>
                        <span className="text-[#fffacd] text-3xl">{verticalSpeed.toFixed(2)}</span>
                    </div>

                    {/* DistToMAV */}
                    <div className="flex flex-col items-center text-center">
                        <span className="text-white text-xs font-semibold mb-2">DistToMAV</span>
                        <span className="text-[#afeeee] text-3xl">{distToMav.toFixed(2)}</span>
                    </div>

                </div>
            </div>
        </div>
    );
};

export default HUD;
