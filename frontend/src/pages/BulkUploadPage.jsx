import React, { useState, useCallback, useEffect } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion } from 'framer-motion';
import { UploadCloud, Archive, CheckCircle, Database, Loader2, Download } from 'lucide-react';
import { api } from '../services/api';
import toast from 'react-hot-toast';

export default function BulkUploadPage() {
  const [zipFile, setZipFile] = useState(null);
  const [txtFile, setTxtFile] = useState(null);
  const [collectionName, setCollectionName] = useState('');
  const [customFeaturesText, setCustomFeaturesText] = useState('');
  
  const [loading, setLoading] = useState(false);
  const [jobId, setJobId] = useState(null);
  const [progress, setProgress] = useState(null); // { current, total, percentage, status }
  const [activeCollectionName, setActiveCollectionName] = useState('');

  const onDropZip = useCallback((acceptedFiles) => {
    if (acceptedFiles?.length > 0) setZipFile(acceptedFiles[0]);
  }, []);

  const onDropTxt = useCallback((acceptedFiles) => {
    if (acceptedFiles?.length > 0) setTxtFile(acceptedFiles[0]);
  }, []);

  const zipDropzone = useDropzone({
    onDrop: onDropZip,
    accept: { 'application/zip': ['.zip', '.x-zip-compressed'] },
    maxFiles: 1,
  });

  const txtDropzone = useDropzone({
    onDrop: onDropTxt,
    accept: { 'text/plain': ['.txt'] },
    maxFiles: 1,
  });

  const handleUpload = async () => {
    if (!zipFile) {
      toast.error('A ZIP file is required');
      return;
    }
    if (!collectionName.trim()) {
      toast.error('A collection name is required');
      return;
    }

    try {
      setLoading(true);
      const res = await api.bulkAnalyze(zipFile, collectionName, customFeaturesText, txtFile);
      toast.success(res.message);
      setJobId(res.job_id); // This triggers the polling
      setActiveCollectionName(collectionName);
      
      // Reset form but keep tracking
      setZipFile(null);
      setTxtFile(null);
      setCollectionName('');
      setCustomFeaturesText('');
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Upload Failed');
      setLoading(false);
    }
  };

  const handleDownloadCompletedCSV = () => {
    if (!activeCollectionName) return;
    toast.success(`Exporting collection: ${activeCollectionName}`);
    api.downloadCollectionCSV(activeCollectionName);
  };

  // Poll job status every 2 seconds if a job is active
  useEffect(() => {
    let intervalId;
    if (jobId && (!progress || progress.status !== 'completed')) {
      intervalId = setInterval(async () => {
        try {
          // Changed API call payload access since we updated backend route return shape:
          const data = await api.switchJobStatus(jobId);
          setProgress(data.progress || { current: data.processed_count, total: data.total_count, percentage: data.progress_percentage });
          
          if (data.status === 'completed' || data.progress?.percentage === 100) {
            toast.success(`Collection ${data.collection || data.collection_name} finished processing!`);
            clearInterval(intervalId);
            setLoading(false);
          }
        } catch (err) {
          console.error("Polling error:", err);
          // don't kill the interval on one network blip
        }
      }, 2000);
    }
    return () => clearInterval(intervalId);
  }, [jobId, progress]);

  // SVG Circular Progress Math (Circumference calculation)
  const circleRadius = 120;
  const strokeWidth = 20;
  const normalizedRadius = circleRadius - strokeWidth * 2;
  const circumference = normalizedRadius * 2 * Math.PI;
  const strokeDashoffset = circumference - ((progress?.percentage || 0) / 100) * circumference;

  return (
    <div className="max-w-screen-2xl mx-auto h-[calc(100vh-4rem)] flex flex-col">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 lg:gap-12 flex-1 min-h-[0]">
        
        {/* Left Col: Setup */}
        <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="flex flex-col h-full overflow-hidden">
          <div>
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-purple-500/10 border border-purple-500/20 text-purple-400 text-sm font-medium mb-6">
              <Database className="w-4 h-4" />
              Bulk Workspace
            </div>
            <h1 className="text-4xl font-bold text-white mb-4">Processing & Export</h1>
            <p className="text-gray-400 mb-6">Ingest image archives and export extracted features dynamically.</p>
          </div>

          <div className="flex-1 flex flex-col justify-center gap-4 bg-black/40 backdrop-blur-xl border border-white/10 p-8 lg:p-10 rounded-3xl overflow-y-auto">
            
            {/* Required: Collection Name */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Collection Name <span className="text-red-400">*</span>
              </label>
              <input
                type="text"
                placeholder="Unique identifier (e.g. spring_catalog_v2)"
                value={collectionName}
                onChange={(e) => setCollectionName(e.target.value)}
                className="w-full bg-black/50 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-purple-500 transition-colors"
                disabled={loading}
              />
            </div>

            {/* Required: ZIP File */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Image Archive (.zip) <span className="text-red-400">*</span>
              </label>
              <div
                {...zipDropzone.getRootProps()}
                className={`border-2 border-dashed rounded-xl p-8 flex flex-col items-center justify-center min-h-[140px] text-center cursor-pointer transition-all ${
                  zipDropzone.isDragActive ? 'border-purple-400 bg-purple-400/10' : 'border-white/20 hover:border-white/40 bg-black/50'
                } ${loading ? 'opacity-50 pointer-events-none' : ''}`}
              >
                <input {...zipDropzone.getInputProps()} />
                {zipFile ? (
                  <div className="flex items-center justify-center gap-3 text-purple-400 font-medium">
                    <Archive className="w-6 h-6" /> {zipFile.name}
                  </div>
                ) : (
                  <div className="text-gray-500 text-sm">
                    Drag & Drop ZIP file here or <span className="text-purple-400 font-medium">Browse</span>
                  </div>
                )}
              </div>
            </div>

            <div className="h-px w-full bg-gradient-to-r from-transparent via-white/10 to-transparent my-4"></div>

            {/* Optional: Custom Features */}
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Custom Target Features <span className="text-gray-500 text-xs font-normal">(Optional)</span>
              </label>
              <input
                type="text"
                placeholder="Comma separated (e.g., logo_placement, distress_level)"
                value={customFeaturesText}
                onChange={(e) => setCustomFeaturesText(e.target.value)}
                className="w-full bg-black/50 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-purple-500 transition-colors mb-4"
                disabled={loading}
              />
              
              <div
                {...txtDropzone.getRootProps()}
                className={`border-2 border-dashed rounded-xl p-4 text-center cursor-pointer transition-all ${
                  txtDropzone.isDragActive ? 'border-cyan-400 bg-cyan-400/10' : 'border-white/10 hover:border-white/30 bg-black/50'
                } ${loading ? 'opacity-50 pointer-events-none' : ''}`}
              >
                <input {...txtDropzone.getInputProps()} />
                {txtFile ? (
                  <div className="text-cyan-400 text-sm">{txtFile.name} loaded</div>
                ) : (
                  <div className="text-gray-500 text-sm">Or upload a .txt file with features</div>
                )}
              </div>
            </div>

            <div className="grid grid-cols-1 gap-4 mt-2">
              <button
                onClick={handleUpload}
                disabled={loading || !zipFile || !collectionName}
                className={`w-full py-4 rounded-xl flex items-center justify-center gap-2 font-bold transition-all ${ 
                  loading || !zipFile || !collectionName
                  ? 'bg-purple-600/30 text-white/50 cursor-not-allowed'
                  : 'bg-gradient-to-r from-purple-600 to-pink-500 hover:from-purple-500 hover:to-pink-400 text-white shadow-lg shadow-purple-500/25 active:scale-[0.98]'
                }`}
              >
                {loading && !jobId ? <Loader2 className="w-5 h-5 animate-spin" /> : <UploadCloud className="w-5 h-5" />}
                {loading && !jobId ? 'Initializing Job...' : 'Start Background Bulk Processing'}
              </button>
            </div>
          </div>
        </motion.div>

        {/* Right Col: Progress Tracking */}
        <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="flex flex-col h-full min-h-[500px] lg:min-h-[0]">
          <div className="bg-gradient-to-br from-gray-900 to-black border border-white/10 rounded-3xl p-12 flex-1 relative overflow-hidden flex flex-col items-center justify-center">
            {/* Ambient Background */}
            <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[120%] h-[120%] bg-[radial-gradient(circle_at_center,rgba(168,85,247,0.15),transparent_50%)] pointer-events-none"></div>

            {jobId && progress ? (
              <div className="relative z-10 flex flex-col items-center">
                <h3 className="text-2xl font-bold text-white mb-2">Processing Job #{jobId}</h3>
                <p className="text-purple-400 font-medium mb-12 capitalize">{progress.status || 'running'}</p>
                
                {/* SVG Circular Progress Ring */}
                <div className="relative flex items-center justify-center w-64 h-64 mb-10">
                  {/* Background Track */}
                  <svg height={circleRadius * 2} width={circleRadius * 2} className="absolute rotate-[-90deg]">
                    <circle
                      stroke="rgba(255,255,255,0.05)"
                      fill="transparent"
                      strokeWidth={strokeWidth}
                      r={normalizedRadius}
                      cx={circleRadius}
                      cy={circleRadius}
                    />
                    {/* Progress Fill */}
                    <circle
                      stroke="url(#purpleGradient)"
                      fill="transparent"
                      strokeWidth={strokeWidth}
                      strokeLinecap="round"
                      strokeDasharray={circumference + ' ' + circumference}
                      style={{ strokeDashoffset }}
                      className="transition-all duration-1000 ease-in-out"
                      r={normalizedRadius}
                      cx={circleRadius}
                      cy={circleRadius}
                    />
                    <defs>
                      <linearGradient id="purpleGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                        <stop offset="0%" stopColor="#a855f7" /> {/* purple-500 */}
                        <stop offset="100%" stopColor="#ec4899" /> {/* pink-500 */}
                      </linearGradient>
                    </defs>
                  </svg>
                  
                  {/* Center Text */}
                  <div className="absolute flex flex-col items-center justify-center">
                    <span className="text-5xl font-black text-white">{Math.round(progress.percentage || 0)}<span className="text-2xl text-purple-400">%</span></span>
                  </div>
                </div>

                <div className="flex gap-12 text-center">
                  <div>
                    <p className="text-gray-500 text-sm uppercase tracking-wider mb-1">Processed</p>
                    <p className="text-3xl font-bold text-white">{progress.current || 0}</p>
                  </div>
                  <div className="w-px bg-white/10"></div>
                  <div>
                    <p className="text-gray-500 text-sm uppercase tracking-wider mb-1">Total Found</p>
                    <p className="text-3xl font-bold text-white">{progress.total || 0}</p>
                  </div>
                </div>
                
                {progress.percentage === 100 && (
                  <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="mt-8 flex flex-col items-center gap-4">
                    <div className="text-green-400 flex items-center gap-2 font-bold bg-green-500/10 px-4 py-2 rounded-xl">
                      <CheckCircle className="w-5 h-5" /> Processing Complete
                    </div>
                    {activeCollectionName && (
                      <button
                        onClick={handleDownloadCompletedCSV}
                        className="px-6 py-3 rounded-xl flex items-center justify-center gap-2 font-bold bg-black/50 border border-cyan-500/50 hover:bg-cyan-500/10 text-cyan-400 hover:text-cyan-300 shadow-lg shadow-cyan-500/10 active:scale-[0.98] transition-all"
                      >
                        <Download className="w-5 h-5" />
                        Download {activeCollectionName} CSV
                      </button>
                    )}
                  </motion.div>
                )}
              </div>
            ) : (
              <div className="text-center z-10 opacity-40">
                <Loader2 className="w-20 h-20 text-white/50 mb-6 mx-auto animate-[spin_3s_linear_infinite]" />
                <h3 className="text-2xl font-bold text-white mb-2">Awaiting Job</h3>
                <p className="text-gray-300">Submit a collection to monitor real-time progress here.</p>
              </div>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
