import { useState, useRef, useEffect, useCallback } from "react";
import WaveSurfer from "wavesurfer.js";
import RegionsPlugin from "wavesurfer.js/dist/plugins/regions.esm.js";
import TimelinePlugin from 'wavesurfer.js/dist/plugins/timeline.esm.js';
import Spectrogram from 'wavesurfer.js/dist/plugins/spectrogram.esm.js';
import {
  Box,
  Typography,
  Button,
  Paper,
  IconButton,
  TextField,
  MenuItem,
  Select,
} from "@mui/material";
import {
  PlayArrow,
  Pause,
  ZoomIn,
  ZoomOut,
  Save,
  Cancel,
  Delete,
} from "@mui/icons-material";

// --- Configuration Objects ---
const annotationTypes = {
  transcription: { label: "Transcription", color: "#1976d2" },
  speaker: { label: "Speaker", color: "#d32f2f" },
  language: { label: "Language", color: "#388e3c" },
  emotion: { label: "Emotion", color: "#fbc02d" },
  quality: { label: "Audio Quality", color: "#7c4dff" },
  noise: { label: "Noise", color: "#616161" },
  music: { label: "Music", color: "#0288d1" },
  sound: { label: "Sound Class", color: "#ff9800" },
};

const annotationOptions = {
  speaker: ["Speaker A", "Speaker B", "Speaker C", "Speaker D", "Other"],
  language: ["English", "Hindi", "Spanish", "French", "German", "Chinese", "Other"],
  emotion: ["Joy","Sadness","Anger","Fear","Surprise","Neutral","Disgust","Excitement","Boredom","Confusion","Other"],
  quality: ["Excellent","Good","Fair","Poor","Noisy","Other"],
  noise: ["Static","Air turbulence","Crackling","Background chatter","Wind noise","Echo","Other"],
  music: ["Guitar","Piano","Violin","Drums","Singing","Background instrumental","Other"],
  sound: ["Laugh","Giggle","Whisper","Shout","Cough","Sneeze","Clap","Footsteps","Door slam","Other"],
};

// --- Initial State ---
const initialAnnotations = () =>
  Object.keys(annotationTypes).reduce((acc, key) => {
    acc[key] = [];
    return acc;
  }, {});

// --- Main Component ---
function App() {
  const waveformRef = useRef(null);
  const timelineRef = useRef(null);
  const spectrogramRef = useRef(null);
  const wavesurfer = useRef(null);
  const regionsPlugin = useRef(null);
  const dawContentRef = useRef(null);

  const [audioFile, setAudioFile] = useState(null);
  const [audioFilename, setAudioFilename] = useState('');
  const [projectName, setProjectName] = useState('MyAnnotationProject');
  const [isPlaying, setIsPlaying] = useState(false);
  const [pxPerSec, setPxPerSec] = useState(100);
  
  const [annotations, setAnnotations] = useState(initialAnnotations());
  const [activeLayer, setActiveLayer] = useState("transcription");
  const [editingAnnotation, setEditingAnnotation] = useState(null);

  const updatePxPerSec = useCallback(() => {
    const ws = wavesurfer.current;
    if (!ws) return;
    const duration = ws.getDuration();
    if (duration > 0) {
      if (dawContentRef.current) {
         dawContentRef.current.style.minWidth = `${duration * ws.options.minPxPerSec}px`;
      }
      const newPxPerSec = ws.getWrapper().scrollWidth / duration;
      setPxPerSec(newPxPerSec);
    }
  }, []);
  
  const syncRegionVisibility = useCallback((activeRegionId = null) => {
    if (!regionsPlugin.current) return;
    const allAnnotations = Object.entries(annotations).flatMap(([layer, anns]) =>
      anns.map(ann => ({ ...ann, layer }))
    );

    regionsPlugin.current.getRegions().forEach(region => {
      const annData = allAnnotations.find(a => a.regionId === region.id);
      if (!annData) return;
      
      const isEditing = region.id === activeRegionId;
      const color = annotationTypes[annData.layer].color + '55';

      region.setOptions({ color: isEditing ? color : 'transparent' });
    });
  }, [annotations]);

  const handleFileChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      setAudioFile(file);
      setAudioFilename(file.name.split('.').slice(0, -1).join('.'));
    }
  };

  useEffect(() => {
    if (!audioFile || !waveformRef.current || !timelineRef.current || !spectrogramRef.current) return;
    if (wavesurfer.current) wavesurfer.current.destroy();

    wavesurfer.current = WaveSurfer.create({
      container: waveformRef.current, waveColor: "#90caf9", progressColor: "#1976d2",
      height: 128, minPxPerSec: 100,
    });
    
    regionsPlugin.current = wavesurfer.current.registerPlugin(RegionsPlugin.create());
    wavesurfer.current.registerPlugin(TimelinePlugin.create({ container: timelineRef.current }));
    wavesurfer.current.registerPlugin(Spectrogram.create({
        container: spectrogramRef.current,
        labels: true,
        height: 128,
    }));
    
    const reader = new FileReader();
    reader.onload = (e) => wavesurfer.current.load(e.target.result);
    reader.readAsDataURL(audioFile);

    const ws = wavesurfer.current;
    ws.on("ready", () => {
      updatePxPerSec();
      regionsPlugin.current.enableDragSelection({ color: annotationTypes[activeLayer].color + '55' });
    });
    ws.on('zoom', updatePxPerSec);
    ws.on("play", () => setIsPlaying(true));
    ws.on("pause", () => setIsPlaying(false));

    regionsPlugin.current.on("region-created", (region) => {
        const newAnnotation = { start: region.start, end: region.end, label: '', regionId: region.id };
        setAnnotations(prev => ({ ...prev, [activeLayer]: [...prev[activeLayer], newAnnotation]}));
        setEditingAnnotation({ layer: activeLayer, regionId: region.id, tempValue: '', tempCustomValue: '' });
        syncRegionVisibility(region.id);
    });

    return () => ws.destroy();
  }, [audioFile, activeLayer, updatePxPerSec, syncRegionVisibility]);
  
  const handleStartEdit = (layerKey, ann) => {
    setEditingAnnotation({ layer: layerKey, regionId: ann.regionId, tempValue: ann.label,
        tempCustomValue: (annotationOptions[layerKey] || []).includes(ann.label) ? '' : ann.label });
    syncRegionVisibility(ann.regionId);
  }

  const handleCancelEdit = () => {
    setEditingAnnotation(null);
    syncRegionVisibility(null);
  };
  
  const handleUpdateAnnotation = () => {
    if (!editingAnnotation) return;
    const { layer, regionId, tempValue, tempCustomValue } = editingAnnotation;
    const finalLabel = tempValue === 'Other' ? tempCustomValue : tempValue;

    setAnnotations(prev => ({...prev, [layer]: prev[layer].map(ann =>
        ann.regionId === regionId ? { ...ann, label: finalLabel } : ann ),
    }));
    setEditingAnnotation(null);
    syncRegionVisibility(null);
  };

  const handleDelete = (layer, regionId) => {
    const region = regionsPlugin.current.getRegions().find(r => r.id === regionId);
    if(region) region.remove();
    setAnnotations(prev => ({...prev, [layer]: prev[layer].filter(ann => ann.regionId !== regionId) }));
  };

  const handleExport = () => {
    Object.entries(annotations).forEach(([layerKey, annotationsArray]) => {
      if (annotationsArray.length === 0) return;
      const dataToExport = { projectName: projectName, annotations: annotationsArray };
      const dataStr = JSON.stringify(dataToExport, null, 2);
      const blob = new Blob([dataStr], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `${audioFilename}_${layerKey}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
    });
  }

  return (
    <Box sx={{ display: "flex", height: "100vh", width: "100vw", overflow: "hidden" }}>
      {/* Sidebar */}
      <Box sx={{ width: 220, background: "#1a1a2e", p: 2, flexShrink: 0, display: 'flex', flexDirection: 'column', zIndex: 20 }}>
        <Typography variant="h6" sx={{ color: "#90caf9", mb: 2 }}>Annotation Layers</Typography>
        {Object.keys(annotationTypes).map((key) => (
          <Button key={key} fullWidth variant={activeLayer === key ? "contained" : "outlined"}
            onClick={() => setActiveLayer(key)}
            sx={{ mb: 1, borderRadius: 2, borderColor: annotationTypes[key].color, color: activeLayer !== key ? annotationTypes[key].color : '#fff', backgroundColor: activeLayer === key ? annotationTypes[key].color : 'transparent' }}
          >
            {annotationTypes[key].label}
          </Button>
        ))}
        <Box sx={{ mt: 'auto' }}>
           <Button fullWidth onClick={handleExport}
            sx={{ background: "#4caf50", color: "#fff", borderRadius: 2, '&:hover': { background: '#45a049'}}}
           >
            Export All Layers
          </Button>
        </Box>
      </Box>

      {/* Main Content */}
      <Box sx={{ flexGrow: 1, display: "flex", flexDirection: "column", minWidth: 0 }}>
        <Paper sx={{ m: 2, p: 2, background: "#2e2e40", borderRadius: 3, flexShrink: 0 }}>
          <Box sx={{ display: 'flex', gap: 2, mb: 2 }}>
            <TextField label="Project Name" variant="outlined" size="small" value={projectName} onChange={(e) => setProjectName(e.target.value)} sx={{flexGrow: 1}} />
            <input type="file" accept="audio/*" onChange={handleFileChange} className="file-input" style={{flexBasis: '50%', margin: 0}} />
          </Box>
          <Box sx={{ display: "flex", alignItems: "center", gap: 2, mt: 1 }}>
            <IconButton onClick={() => wavesurfer.current?.togglePlay()} sx={{ color: "#90caf9" }}>{isPlaying ? <Pause /> : <PlayArrow />}</IconButton>
            <IconButton onClick={() => wavesurfer.current.zoom(wavesurfer.current.options.minPxPerSec + 50)} sx={{ color: "#90caf9" }}><ZoomIn /></IconButton>
            <IconButton onClick={() => wavesurfer.current.zoom(Math.max(20, wavesurfer.current.options.minPxPerSec - 50))} sx={{ color: "#90caf9" }}><ZoomOut /></IconButton>
          </Box>
        </Paper>
        
        {/* DAW Area */}
        <Box sx={{ flexGrow: 1, overflow: 'auto', m: 2, mt: 0 }}>
          <Box sx={{ display: 'flex', position: 'relative' }}>
              <Box sx={{ position: 'sticky', left: 0, zIndex: 10, background: '#2a2a3d' }}>
                  <Box sx={{ height: '30px', boxSizing: 'border-box' }} />
                  <Box sx={{ height: '128px', width: 150, display:'flex', alignItems: 'center', p: 2, borderBottom: '1px solid #444', boxSizing: 'border-box' }}>
                      <Typography variant="subtitle2">Waveform</Typography>
                  </Box>
                  <Box sx={{ height: '128px', width: 150, display:'flex', alignItems: 'center', p: 2, borderBottom: '1px solid #444', boxSizing: 'border-box' }}>
                      <Typography variant="subtitle2">Spectrogram</Typography>
                  </Box>
                  {Object.keys(annotationTypes).map(key => (
                      <Box key={key} sx={{ height: '60px', width: 150, p: 2, display:'flex', alignItems: 'center', borderBottom: '1px solid #444', background: activeLayer === key ? '#3e3e52' : 'inherit', boxSizing: 'border-box' }}>
                          <Typography variant="subtitle2">{annotationTypes[key].label}</Typography>
                      </Box>
                  ))}
              </Box>
              <Box ref={dawContentRef} sx={{ flexGrow: 1, background: '#1e1e2f' }}>
                  <div ref={timelineRef} style={{ height: '30px', boxSizing: 'border-box' }} />
                  <div ref={waveformRef} style={{boxSizing: 'border-box'}} />
                  <div ref={spectrogramRef} style={{borderBottom: '1px solid #444', boxSizing: 'border-box'}} />
                  {Object.keys(annotationTypes).map((layerKey) => (
                      <Box key={layerKey} sx={{ position: 'relative', height: '60px', borderBottom: '1px solid #444', background: '#252535', boxSizing: 'border-box' }}>
                          {(annotations[layerKey] || []).map((ann) => {
                            const isEditing = editingAnnotation?.regionId === ann.regionId;
                            return (
                              <Paper key={ann.regionId}
                                  sx={{ position: 'absolute', top: '10px', height: '40px',
                                      left: `${ann.start * pxPerSec}px`, width: `${(ann.end - ann.start) * pxPerSec}px`,
                                      minWidth: '2px', background: 'transparent', color: '#fff',
                                      border: `1px solid ${annotationTypes[layerKey].color}`,
                                      display: 'flex', alignItems: 'center', px: 1, boxSizing: 'border-box' }}
                              >
                                {isEditing ? (
                                    <Box sx={{width: '100%', display:'flex', alignItems: 'center', gap: 1}}>
                                      <Box sx={{ flexGrow: 1, minWidth: 0, display: 'flex', gap: 1 }}>
                                        {layerKey === "transcription" ? (
                                          <TextField size="small" fullWidth autoFocus value={editingAnnotation.tempValue}
                                            onChange={(e) => setEditingAnnotation(p => ({...p, tempValue: e.target.value}))}
                                            onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); handleUpdateAnnotation(); }}}
                                          />
                                        ) : (
                                          <>
                                          <Select size="small" fullWidth autoFocus value={editingAnnotation.tempValue}
                                            onChange={(e) => setEditingAnnotation(p => ({...p, tempValue: e.target.value}))}
                                          >
                                            {(annotationOptions[layerKey] || []).map(opt => <MenuItem key={opt} value={opt}>{opt}</MenuItem>)}
                                          </Select>
                                          {editingAnnotation.tempValue === 'Other' && (
                                              <TextField size="small" fullWidth placeholder="Custom value..." value={editingAnnotation.tempCustomValue}
                                                onChange={(e) => setEditingAnnotation(p => ({...p, tempCustomValue: e.target.value}))}
                                                onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); handleUpdateAnnotation(); }}}
                                              />
                                          )}
                                          </>
                                        )}
                                      </Box>
                                      <Box sx={{ display: 'flex', flexShrink: 0 }}>
                                        <IconButton size="small" onClick={handleUpdateAnnotation} sx={{color:'#fff'}}><Save fontSize="small"/></IconButton>
                                        <IconButton size="small" onClick={handleCancelEdit} sx={{color:'#fff'}}><Cancel fontSize="small"/></IconButton>
                                      </Box>
                                    </Box>
                                ) : (
                                    <Box sx={{ width: '100%', display: 'flex', alignItems: 'center', cursor: 'pointer' }}
                                      onClick={() => handleStartEdit(layerKey, ann)}
                                    >
                                        <Typography noWrap variant="caption" sx={{ flexGrow: 1, minWidth: 0, mr: 1, color: '#fff' }}>
                                            {ann.label || <i>Click to edit</i>}
                                        </Typography>
                                        <IconButton size="small" onClick={(e) => { e.stopPropagation(); handleDelete(layerKey, ann.regionId); }} sx={{color:'#fff', flexShrink: 0}}><Delete fontSize="small"/></IconButton>
                                    </Box>
                                )}
                              </Paper>
                            )
                          })}
                      </Box>
                  ))}
              </Box>
            </Box>
        </Box>
      </Box>
    </Box>
  );
}
export default App;