import React, { useState, useEffect } from 'react';
import { Camera, Clapperboard, AlertTriangle, CheckCircle, Activity, Layers, Zap, X, Play, Loader, RefreshCw } from 'lucide-react';
import './index.css';

function App() {
    const [pitch, setPitch] = useState('');
    const [analyzing, setAnalyzing] = useState(false);
    const [data, setData] = useState(null);

    // Selection State
    const [selectedVariantId, setSelectedVariantId] = useState('A');
    const [checkCameraView, setCheckCameraView] = useState('eagle_view');

    // Video State
    const [videoUrl, setVideoUrl] = useState(null);
    const [generatingVideo, setGeneratingVideo] = useState(false);
    const [videoRiskReport, setVideoRiskReport] = useState(null);

    // Image Regeneration State
    const [imageLoading, setImageLoading] = useState(false);

    // Regenerate specific camera view
    const handleRegenerateImage = async () => {
        if (!data || !pitch) return;
        setImageLoading(true);

        try {
            const response = await fetch('http://localhost:8000/regenerate-image', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    scene_prompt: pitch,
                    variant_id: selectedVariantId,
                    camera_view: checkCameraView
                }),
            });

            if (!response.ok) throw new Error('Regeneration failed');

            const result = await response.json();

            // Update the current variant's camera view with new image
            setData(prevData => {
                const newData = { ...prevData };
                const variantIndex = newData.variants.findIndex(v => v.variant_id === selectedVariantId);
                if (variantIndex !== -1) {
                    newData.variants[variantIndex].camera_views[checkCameraView] = result.image_url;
                }
                return newData;
            });

        } catch (error) {
            console.error("Regeneration failed:", error);
            alert("Failed to regenerate image. Please try again.");
        } finally {
            setImageLoading(false);
        }
    };

    // Reset video when variant/pitch changes
    useEffect(() => {
        setVideoUrl(null);
    }, [pitch, selectedVariantId]);

    const handleCameraChange = (newView) => {
        // Set loading state when changing views
        setImageLoading(true);
        setCheckCameraView(newView);
        setVideoUrl(null);
    };

    const handleAnalyze = async () => {
        if (!pitch.trim()) return;
        setAnalyzing(true);
        setVideoUrl(null); // Reset video on new analysis

        try {
            const response = await fetch('http://localhost:8000/analyze-scene', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ scene_prompt: pitch }),
            });
            const result = await response.json();
            setData(result);

            // Set defaults based on recommendation or first item
            if (result.recommendation) {
                setSelectedVariantId(result.recommendation.recommended_option.variant_id);
                setCheckCameraView(result.recommendation.recommended_option.camera_view);
            }

        } catch (error) {
            console.error("Backend failed:", error);
            alert("Failed to connect to backend. Make sure it's running on port 8000.");
        } finally {
            setAnalyzing(false);
        }
    };

    const handleGenerateVideo = async () => {
        if (!data) return;
        setGeneratingVideo(true);
        setVideoRiskReport(null);
        try {
            const response = await fetch('http://localhost:8000/generate-video', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    scene_data: data.scene_data,
                    variant_id: selectedVariantId,
                    camera_view: checkCameraView
                }),
            });

            if (!response.ok) throw new Error('Video generation failed');

            // Extract Report ID from custom header
            const reportId = response.headers.get('X-Report-ID');
            if (reportId) {
                const reportResponse = await fetch(`http://localhost:8000/get-video-report/${reportId}`);
                if (reportResponse.ok) {
                    const reportJson = await reportResponse.json();
                    setVideoRiskReport(reportJson);
                }
            }

            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            setVideoUrl(url);
        } catch (err) {
            console.error(err);
            alert("Failed to generate video sequence.");
        } finally {
            setGeneratingVideo(false);
        }
    };

    // Helpers to safely get current data
    const currentVariant = data?.variants.find(v => v.variant_id === selectedVariantId);
    const currentRisk = currentVariant?.risk_analysis[checkCameraView];
    const currentImage = currentVariant?.camera_views[checkCameraView];

    return (
        <div className="min-h-screen bg-[#0a0a0f] text-white flex flex-col font-sans selection:bg-cyan-500 selection:text-black">
            {/* Header */}
            <header className="h-14 border-b border-white/10 flex items-center px-6 bg-[#0a0a0f]/80 backdrop-blur-md fixed w-full z-50 justify-between">
                <div className="flex items-center gap-2 text-cyan-400">
                    <Clapperboard size={20} />
                    <span className="text-lg font-bold tracking-tight font-display text-white">CineRisk<span className="text-cyan-400">AI</span></span>
                </div>
                <div className="text-xs text-gray-500 font-mono border border-white/10 px-2 py-1 rounded">Prod. Ready v1.0</div>
            </header>

            <div className="flex pt-14 h-screen overflow-hidden">

                {/* LEFT: Input & Scene Data */}
                <aside className="w-[340px] bg-[#13131f] border-r border-white/5 flex flex-col z-20 shadow-2xl">
                    <div className="p-6 flex-1 overflow-y-auto">
                        <h2 className="text-xs uppercase tracking-wider text-gray-400 mb-3 font-semibold">1. Scene Pitch</h2>
                        <div className="relative mb-6">
                            <textarea
                                value={pitch}
                                onChange={(e) => setPitch(e.target.value)}
                                placeholder="Describe your scene..."
                                className="w-full h-32 bg-black/40 border border-white/10 rounded-lg p-4 text-white placeholder-gray-600 focus:border-cyan-500 focus:outline-none resize-none text-sm leading-relaxed"
                            />
                            <button
                                onClick={handleAnalyze}
                                disabled={analyzing || !pitch}
                                className={`absolute bottom-3 right-3 px-4 py-1.5 rounded text-xs font-bold uppercase tracking-wide transition-all flex items-center gap-2
                  ${analyzing ? 'bg-gray-700 text-gray-400' : 'bg-cyan-600 hover:bg-cyan-500 text-white shadow-lg shadow-cyan-900/50'}
                `}
                            >
                                {analyzing ? <Activity size={14} className="animate-spin" /> : <Zap size={14} />}
                                {analyzing ? 'Processing...' : 'Analyze'}
                            </button>
                        </div>

                        {data && (
                            <div className="animate-in slide-in-from-left-4 fade-in duration-500 space-y-6">
                                <div>
                                    <h3 className="text-xs font-mono text-cyan-400 mb-2 border-b border-cyan-500/20 pb-1">SCENE INTENT</h3>
                                    <div className="grid grid-cols-2 gap-2 text-xs">
                                        <div className="bg-white/5 p-2 rounded border border-white/5">
                                            <div className="text-gray-500 mb-1">Type</div>
                                            <select
                                                value={data.scene_data.scene_type}
                                                onChange={(e) => {
                                                    const val = e.target.value;
                                                    setData(prev => ({
                                                        ...prev,
                                                        scene_data: { ...prev.scene_data, scene_type: val }
                                                    }));
                                                }}
                                                className="bg-[#13131f] text-white w-full focus:outline-none focus:ring-1 focus:ring-cyan-500 rounded capitalize"
                                            >
                                                <option value="action">Action</option>
                                                <option value="drama">Drama</option>
                                                <option value="romance">Romance</option>
                                                <option value="thriller">Thriller</option>
                                            </select>
                                        </div>
                                        <div className="bg-white/5 p-2 rounded border border-white/5">
                                            <div className="text-gray-500 mb-1">Time</div>
                                            <select
                                                value={data.scene_data.time_of_day}
                                                onChange={(e) => {
                                                    const val = e.target.value;
                                                    setData(prev => ({
                                                        ...prev,
                                                        scene_data: { ...prev.scene_data, time_of_day: val }
                                                    }));
                                                }}
                                                className="bg-[#13131f] text-white w-full focus:outline-none focus:ring-1 focus:ring-cyan-500 rounded capitalize"
                                            >
                                                <option value="day">Day</option>
                                                <option value="night">Night</option>
                                                <option value="golden hour">Golden Hour</option>
                                                <option value="dawn">Dawn</option>
                                            </select>
                                        </div>
                                        <div className="col-span-2 bg-white/5 p-2 rounded border border-white/5">
                                            <div className="text-gray-500 mb-1 flex justify-between">
                                                <span>Base Velocity (KM/H)</span>
                                                <span className="text-cyan-400 font-mono text-[10px]">HUD OVERRIDE</span>
                                            </div>
                                            <input
                                                type="number"
                                                value={data.scene_data.est_velocity_kmh}
                                                onChange={(e) => {
                                                    const val = parseInt(e.target.value);
                                                    setData(prev => ({
                                                        ...prev,
                                                        scene_data: { ...prev.scene_data, est_velocity_kmh: val }
                                                    }));
                                                }}
                                                className="bg-[#13131f] text-white w-full focus:outline-none focus:ring-1 focus:ring-cyan-500 rounded font-bold text-cyan-100"
                                            />
                                        </div>
                                        <div className="col-span-2 bg-white/5 p-2 rounded border border-white/5">
                                            <div className="text-gray-500 mb-1">Core Actions</div>
                                            <div className="flex flex-wrap gap-1">
                                                {data.scene_data.core_actions.map(a => (
                                                    <span key={a} className="bg-white/10 px-1.5 py-0.5 rounded text-[10px]">{a}</span>
                                                ))}
                                            </div>
                                        </div>
                                    </div>
                                </div>

                                <div>
                                    <h3 className="text-xs font-mono text-cyan-400 mb-2 border-b border-cyan-500/20 pb-1">EXECUTION VARIANTS</h3>
                                    <div className="space-y-2">
                                        {data.variants.map((v) => (
                                            <button
                                                key={v.variant_id}
                                                onClick={() => setSelectedVariantId(v.variant_id)}
                                                className={`w-full text-left p-3 rounded border transition-all relative overflow-hidden group
                            ${selectedVariantId === v.variant_id
                                                        ? 'bg-cyan-950/40 border-cyan-500 text-cyan-100 shadow-[0_0_20px_rgba(6,182,212,0.15)]'
                                                        : 'bg-white/5 border-transparent text-gray-400 hover:bg-white/10 hover:text-gray-200'}
                          `}
                                            >
                                                <div className="flex justify-between items-center relative z-10">
                                                    <span className="font-bold text-sm tracking-wide">VAR {v.variant_id}: {v.name}</span>
                                                    {selectedVariantId === v.variant_id && <CheckCircle size={14} className="text-cyan-400" />}
                                                </div>
                                                <div className="text-[11px] opacity-70 mt-1 relative z-10">{v.location_type}</div>
                                            </button>
                                        ))}
                                    </div>
                                </div>
                            </div>
                        )}
                    </div>
                </aside>

                {/* MIDDLE: Visual Stage */}
                <main className="flex-1 bg-black relative flex flex-col items-center justify-center overflow-hidden">
                    {data ? (
                        <>
                            {/* Camera Controls Floating Top */}
                            <div className="absolute top-6 z-30 bg-[#0a0a0f]/90 backdrop-blur border border-white/20 p-1.5 rounded-full flex gap-1 shadow-2xl">
                                {['eagle_view', 'top_view', 'low_angle', 'bottom_view'].map((view) => (
                                    <button
                                        key={view}
                                        onClick={() => handleCameraChange(view)}
                                        disabled={imageLoading}
                                        className={`px-4 py-2 rounded-full text-xs font-bold uppercase tracking-wider transition-all flex items-center gap-2
                        ${checkCameraView === view ? 'bg-white text-black' : 'text-gray-400 hover:text-white hover:bg-white/10'}
                        ${imageLoading ? 'opacity-50 cursor-not-allowed' : ''}
                      `}
                                    >
                                        <Camera size={14} /> {view.replace('_', ' ')}
                                    </button>
                                ))}

                                {/* Regenerate Button */}
                                <div className="w-px bg-white/20 mx-1" />
                                <button
                                    onClick={handleRegenerateImage}
                                    disabled={imageLoading || !data}
                                    className={`px-3 py-2 rounded-full text-xs font-bold uppercase tracking-wider transition-all flex items-center gap-2
                                        ${imageLoading ? 'opacity-50 cursor-not-allowed' : 'text-cyan-400 hover:text-cyan-300 hover:bg-cyan-500/10'}
                                    `}
                                    title="Generate new image for current view"
                                >
                                    <RefreshCw size={14} className={imageLoading ? 'animate-spin' : ''} />
                                    {imageLoading ? 'Generating...' : 'Regenerate'}
                                </button>
                            </div>

                            {/* Image/Video Container */}
                            <div className="w-full h-full relative group bg-black flex items-center justify-center">

                                {videoUrl ? (
                                    <video
                                        src={videoUrl}
                                        autoPlay
                                        controls
                                        loop
                                        className="w-full h-full object-contain"
                                    />
                                ) : (
                                    <>
                                        {/* Image Loader Overlay */}
                                        {imageLoading && (
                                            <div className="absolute inset-0 z-40 bg-black/60 backdrop-blur-sm flex items-center justify-center">
                                                <Loader className="animate-spin text-white" size={32} />
                                            </div>
                                        )}

                                        <div className="w-full h-full overflow-hidden relative bg-black">
                                            {/* DEBUG LABEL */}
                                            <div className="absolute top-4 left-4 z-50 bg-black/70 text-white text-xs px-3 py-1 rounded font-mono border border-white/20">
                                                VIEW: {checkCameraView.toUpperCase()}
                                            </div>

                                            {/* Display the actual camera view image */}
                                            <img
                                                src={currentVariant?.camera_views[checkCameraView] || currentImage}
                                                alt={`${checkCameraView} view`}
                                                className={`w-full h-full object-cover transition-opacity duration-500 ease-in-out
                                                    ${generatingVideo || imageLoading ? 'opacity-40' : 'opacity-100'}
                                                `}
                                                key={`${selectedVariantId}-${checkCameraView}`} // Force reload on view change
                                                onLoad={() => setImageLoading(false)}
                                                onLoadStart={() => setImageLoading(true)}
                                            />
                                        </div>

                                        {/* Play Button Overlay */}
                                        {!imageLoading && (
                                            <div className="absolute inset-0 flex flex-col gap-2 items-center justify-center z-20">
                                                <button
                                                    onClick={handleGenerateVideo}
                                                    className={`pointer-events-auto bg-white/10 backdrop-blur-md border border-white/30 rounded-full p-6 transition-all transform hover:scale-110 hover:bg-white/20 cursor-pointer ${generatingVideo ? 'opacity-100' : 'opacity-80'}`}
                                                >
                                                    {generatingVideo ? (
                                                        <Loader className="animate-spin text-cyan-400" size={48} />
                                                    ) : (
                                                        <Play className="text-white fill-white ml-2" size={48} />
                                                    )}
                                                </button>
                                                {!generatingVideo && <div className="text-[10px] font-mono tracking-widest text-cyan-400 bg-black/50 px-2 py-1 rounded border border-cyan-900/50">GENERATE PHYSICS SIMULATION</div>}
                                            </div>
                                        )}

                                        {generatingVideo && (
                                            <div className="absolute bottom-32 flex flex-col items-center gap-3 z-20">
                                                <div className="bg-black/80 px-4 py-2 rounded-full border border-cyan-500/20 text-cyan-400 font-mono text-[10px] animate-pulse flex items-center gap-3">
                                                    <span className="w-2 h-2 bg-cyan-500 rounded-full animate-ping" />
                                                    GENERATING CINEMATIC MOTION (30-60S)
                                                </div>
                                                <div className="flex gap-1">
                                                    {['DIRECTOR', 'GENERATING', 'SCANNING'].map((step, i) => (
                                                        <div key={step} className="text-[8px] px-2 py-0.5 bg-black/40 border border-white/5 rounded text-gray-500 font-mono">
                                                            {step}
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        )}
                                    </>
                                )}

                                {/* <div className="absolute inset-0 bg-gradient-to-t from-[#0a0a0f] via-transparent to-black/20 pointer-events-none" /> */}


                                {/* Bottom Text Overlay */}
                                <div className="absolute bottom-0 left-0 right-0 p-10 pb-12 flex justify-between items-end pointer-events-none">
                                    <div>
                                        <h1 className="text-4xl font-display font-bold mb-2 tracking-tight">
                                            {currentVariant?.name} <span className="text-gray-500 mx-2 text-2xl font-light">/</span> {checkCameraView.replace('_', ' ').toUpperCase()}
                                        </h1>
                                        <div className="flex gap-4 text-sm text-gray-400 font-mono">
                                            <span className="flex items-center gap-2"><Layers size={14} /> {currentVariant?.location_type}</span>
                                            <span className="flex items-center gap-2"><Activity size={14} /> Feasibility: {currentRisk?.feasibility_score}/100</span>
                                        </div>
                                    </div>
                                </div>
                            </div>
                        </>
                    ) : (
                        <div className="text-center opacity-30">
                            <Clapperboard size={64} className="mx-auto mb-4" />
                            <div className="text-xl font-display tracking-widest uppercase">Visual Intelligence System</div>
                            <div className="text-sm font-mono mt-2">Awaiting Scenario Data</div>
                        </div>
                    )}
                </main>

                {/* RIGHT: Risk Analysis Panel */}
                {data && (
                    <aside className="w-[360px] bg-[#13131f] border-l border-white/5 flex flex-col z-20 shadow-[-10px_0_30px_rgba(0,0,0,0.5)]">
                        <div className="p-6 flex-1 overflow-y-auto">
                            <h2 className="text-xs uppercase tracking-wider text-gray-400 mb-6 font-semibold flex items-center gap-2">
                                <AlertTriangle size={14} /> Risk Assessment
                            </h2>

                            {/* Score Card (Editable) */}
                            <div className="bg-white/5 rounded-xl p-5 border border-white/10 mb-6 text-center relative overflow-hidden group">
                                <div className={`absolute inset-0 opacity-10 ${currentRisk?.feasibility_score > 60 ? 'bg-green-500' : 'bg-red-500'}`} />
                                <div className="relative z-10">
                                    <input
                                        type="number"
                                        value={currentRisk?.feasibility_score}
                                        onChange={(e) => {
                                            const val = parseInt(e.target.value);
                                            setData(prev => {
                                                const newData = { ...prev };
                                                const vIdx = newData.variants.findIndex(v => v.variant_id === selectedVariantId);
                                                newData.variants[vIdx].risk_analysis[checkCameraView].feasibility_score = val;
                                                return newData;
                                            });
                                        }}
                                        className="bg-transparent text-4xl font-bold mb-1 font-display w-24 text-center focus:outline-none focus:ring-1 focus:ring-cyan-500 rounded"
                                    />
                                    <div className="text-xs uppercase tracking-widest text-gray-400">Feasibility Score (OVERRIDE)</div>
                                </div>
                            </div>

                            {/* Risk Grid (Editable) */}
                            <div className="space-y-3 mb-6">
                                {Object.entries(currentRisk?.risk_breakdown || {}).map(([key, level]) => (
                                    <div key={key} className="flex justify-between items-center text-sm border-b border-white/5 pb-2">
                                        <span className="capitalize text-gray-400">{key}</span>
                                        <select
                                            value={level}
                                            onChange={(e) => {
                                                const val = e.target.value;
                                                setData(prev => {
                                                    const newData = { ...prev };
                                                    const vIdx = newData.variants.findIndex(v => v.variant_id === selectedVariantId);
                                                    newData.variants[vIdx].risk_analysis[checkCameraView].risk_breakdown[key] = val;
                                                    return newData;
                                                });
                                            }}
                                            className={`bg-transparent px-2 py-0.5 rounded text-[10px] uppercase font-bold focus:outline-none focus:ring-1 focus:ring-cyan-500
                                                ${level === 'Low' ? 'text-green-400' : level === 'Medium' ? 'text-yellow-400' : 'text-red-400'}
                                            `}
                                        >
                                            <option value="Low">Low</option>
                                            <option value="Medium">Medium</option>
                                            <option value="High">High</option>
                                        </select>
                                    </div>
                                ))}
                            </div>

                            {/* Reasoning */}
                            {videoRiskReport ? (
                                <div className="mb-6 animate-in fade-in zoom-in duration-500">
                                    <h3 className="text-xs font-mono text-red-500 mb-4 border-b border-red-500/20 pb-2 uppercase tracking-widest text-left flex justify-between items-center">
                                        <span>AGGREGATED PHYSICS SCAN</span>
                                        <span className={`px-2 py-0.5 rounded text-[10px] ${videoRiskReport.stunt_safety_status === 'PRECISION_VERIFIED' ? 'bg-cyan-500 text-black' : 'bg-red-500 text-white'}`}>
                                            {videoRiskReport.stunt_safety_status}
                                        </span>
                                    </h3>

                                    <div className="grid grid-cols-2 gap-2 mb-4">
                                        {videoRiskReport.physics_summary && Object.entries(videoRiskReport.physics_summary).map(([label, val]) => (
                                            <div key={label} className="bg-white/5 p-2 rounded border border-white/5">
                                                <div className="text-[9px] uppercase text-gray-500">{label.replace('max_', '').replace('_', ' ')}</div>
                                                <div className="text-sm font-bold text-cyan-400 font-mono">{val}</div>
                                            </div>
                                        ))}
                                    </div>

                                    <div className="space-y-4">
                                        <div className="text-[10px] font-mono text-red-400 bg-red-400/10 px-2 py-1 rounded inline-block uppercase font-bold tracking-tighter italic border border-red-400/10">
                                            DANGEROUS MOMENTS DETECTED
                                        </div>
                                        <div className="space-y-2 pl-1">
                                            {videoRiskReport.dangerous_moments && videoRiskReport.dangerous_moments.map((moment, mIdx) => (
                                                <div key={mIdx} className="border-l-2 border-red-500 pl-4 py-1.5 bg-red-500/5 rounded-r">
                                                    <div className="text-[10px] font-bold text-white uppercase tracking-tight">{moment.replace(/_/g, ' ')}</div>
                                                    <div className="text-[9px] text-gray-400 font-mono uppercase mt-1">PHYSICS ANOMALY DETECTED</div>
                                                </div>
                                            ))}
                                        </div>
                                        <div className="mt-4 p-3 bg-white/5 border-l-4 border-cyan-500 rounded text-left">
                                            <div className="text-[10px] font-mono text-cyan-400 mb-1 uppercase">COORDINATOR RECOMMENDATION:</div>
                                            <div className="text-xs text-white font-bold">{videoRiskReport.recommendation}</div>
                                        </div>
                                    </div>
                                </div>
                            ) : (
                                <div className="mb-6">
                                    <h3 className="text-xs font-mono text-cyan-400 mb-4 border-b border-cyan-500/20 pb-2 uppercase tracking-widest text-left">Precision Safety Protocol</h3>

                                    {/* Safety Thresholds */}
                                    {currentRisk?.thresholds && (
                                        <div className="grid grid-cols-3 gap-2 mb-6">
                                            <div className="bg-red-500/10 border border-red-500/20 p-2 rounded text-center">
                                                <div className="text-[8px] text-gray-500 uppercase">Limit G</div>
                                                <div className="text-xs font-bold text-red-400">{currentRisk.thresholds.max_g}</div>
                                            </div>
                                            <div className="bg-cyan-500/10 border border-cyan-500/20 p-2 rounded text-center">
                                                <div className="text-[8px] text-gray-500 uppercase">Limit N</div>
                                                <div className="text-xs font-bold text-cyan-400">{currentRisk.thresholds.max_newtons}</div>
                                            </div>
                                            <div className="bg-yellow-500/10 border border-yellow-500/20 p-2 rounded text-center">
                                                <div className="text-[8px] text-gray-500 uppercase">Redline V</div>
                                                <div className="text-xs font-bold text-yellow-400">{currentRisk.thresholds.redline_velocity}</div>
                                            </div>
                                        </div>
                                    )}

                                    <div className="space-y-8 max-h-[500px] overflow-y-auto pr-2 custom-scrollbar text-left scroll-smooth">
                                        {currentRisk?.deep_scan && Object.entries(currentRisk.deep_scan).map(([category, items], catIdx) => (
                                            <div key={catIdx} className="space-y-3">
                                                <div className="text-[10px] font-mono text-red-500 bg-red-500/10 px-2 py-1 rounded inline-block uppercase font-bold tracking-tighter italic border border-red-500/10">
                                                    ST STUDIO PROTOCOL: {category.toUpperCase()}
                                                </div>
                                                <div className="space-y-4 pl-1">
                                                    {items.map((item, i) => (
                                                        <div key={i} className="border-l-2 border-red-500/20 pl-4 py-1 hover:border-red-500/50 transition-colors">
                                                            <div className="text-[11px] font-bold text-white flex gap-2 mb-1.5 leading-tight">
                                                                <span className="text-red-600">⚡</span>
                                                                <span>{item.risk.toUpperCase()}</span>
                                                            </div>
                                                            <div className="text-[10px] text-gray-100 font-mono mb-1">
                                                                <span className="text-cyan-500 shrink-0 uppercase text-[9px] mr-1">MITIGATION:</span>
                                                                <span className="italic">{item.mitigation}</span>
                                                            </div>
                                                            {item.technical_spec && (
                                                                <div className="text-[9px] text-cyan-400/60 font-mono bg-cyan-400/5 px-2 py-0.5 rounded border border-cyan-400/10">
                                                                    SPEC: {item.technical_spec}
                                                                </div>
                                                            )}
                                                        </div>
                                                    ))}
                                                </div>
                                            </div>
                                        ))}
                                    </div>
                                </div>
                            )}

                            {/* Recommendation Highlight */}
                            <div className="mt-auto bg-gradient-to-br from-cyan-900/40 to-blue-900/20 border border-cyan-500/30 rounded-xl p-5 relative">
                                <div className="absolute top-3 right-3 text-cyan-400 opacity-50"><Zap size={20} /></div>
                                <h3 className="text-[10px] font-mono text-cyan-400 mb-2 uppercase tracking-wider">AI Recommendation</h3>
                                <div className="text-sm font-bold text-white mb-2 leading-tight">
                                    {data.recommendation.recommended_option.variant_name} / {data.recommendation.recommended_option.camera_view.replace('_', ' ').toUpperCase()}
                                </div>
                                <p className="text-[11px] text-gray-400 leading-relaxed italic">
                                    "{data.recommendation.justification[0]}"
                                </p>
                            </div>

                        </div>
                    </aside>
                )}
            </div>
        </div>
    );
}

export default App;
