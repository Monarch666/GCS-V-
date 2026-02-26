import React, { useEffect } from 'react';
import { MapContainer, TileLayer, Marker, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { Navigation } from 'lucide-react';
import ReactDOMServer from 'react-dom/server';

// Create a custom SVG icon using lucide-react for the drone
const iconHtml = ReactDOMServer.renderToString(
    <div className="bg-indigo-600 rounded-full p-2 border-2 border-white shadow-[0_0_15px_rgba(79,70,229,0.8)] flex items-center justify-center transform -rotate-45">
        <Navigation size={24} color="white" />
    </div>
);

const droneIcon = new L.DivIcon({
    html: iconHtml,
    className: 'custom-drone-icon',
    iconSize: [40, 40],
    iconAnchor: [20, 20],
});

// Component to handle map center updates
function MapUpdater({ center, heading }) {
    const map = useMap();
    useEffect(() => {
        if (center[0] !== 0 && center[1] !== 0) {
            map.setView(center, map.getZoom(), { animate: false });
        }
    }, [center, map]);

    // Rotate the drone icon based on heading
    useEffect(() => {
        const icons = document.querySelectorAll('.custom-drone-icon > div');
        icons.forEach(icon => {
            icon.style.transform = `rotate(${heading}deg)`;
        });
    }, [heading]);

    return null;
}

const Map = ({ telemetry }) => {
    // Default to somewhere cool (e.g. San Francisco) or 0,0 
    const defaultPosition = [0, 0];
    
    // Only use telemetry position if it's a valid GPS lock (not exactly 0,0)
    const hasGpsLock = telemetry.lat !== 0 && telemetry.lon !== 0;
    const position = hasGpsLock ? [telemetry.lat, telemetry.lon] : defaultPosition;
    
    const heading = telemetry.heading || 0;

    return (
        <div className="w-full h-full relative">
            {!hasGpsLock && (
                <div className="absolute inset-0 z-[400] bg-black/50 flex items-center justify-center backdrop-blur-sm pointer-events-none transition-opacity duration-500">
                    <div className="bg-orange-500/20 text-orange-400 border border-orange-500/50 px-6 py-3 rounded-full font-bold tracking-widest animate-pulse flex items-center gap-3 shadow-[0_0_20px_rgba(249,115,22,0.3)]">
                        WAITING FOR GPS LOCK...
                    </div>
                </div>
            )}
            <MapContainer
                center={position}
                zoom={18}
                style={{ height: '100%', width: '100%', background: '#0f0f15' }}
                zoomControl={false}
            >
                <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                    url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png"
                />
                {position[0] !== 0 && (
                    <Marker position={position} icon={droneIcon} />
                )}
                <MapUpdater center={position} heading={heading} />
            </MapContainer>
        </div>
    );
};

export default Map;
