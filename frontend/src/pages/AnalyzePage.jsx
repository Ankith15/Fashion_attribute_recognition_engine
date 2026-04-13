import React, { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { motion, AnimatePresence } from 'framer-motion';
import { UploadCloud, Image as ImageIcon, CheckCircle, XCircle, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import toast from 'react-hot-toast';

export default function AnalyzePage() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [customFeatures, setCustomFeatures] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles?.length > 0) {
      const selectedFile = acceptedFiles[0];
      setFile(selectedFile);
      setPreview(URL.createObjectURL(selectedFile));
      setResult(null); // Reset prev results
    }
  }, []);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/jpeg': ['.jpg', '.jpeg'],
      'image/png': ['.png'],
      'image/webp': ['.webp'],
    },
    maxFiles: 1,
  });

  const handleAnalyze = async () => {
    if (!file) return;

    try {
      setLoading(true);
      setResult(null);
      const res = await api.analyzeImage(file, customFeatures);
      setResult(res);
      toast.success(res.status === 'success' ? 'Analysis Complete' : 'Image Rejected');
    } catch (err) {
      toast.error(err.response?.data?.details || err.message || 'Analysis failed');
    } finally {
      setLoading(false);
    }
  };

  const removeImage = () => {
    setFile(null);
    setPreview(null);
    setResult(null);
  };

  return (
    <div className="max-w-6xl mx-auto py-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-12">
        {/* Left Col: Upload UI */}
        <motion.div initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }}>
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-400 text-sm font-medium mb-6">
            <ImageIcon className="w-4 h-4" />
            Single Analyzer
          </div>
          <h1 className="text-4xl font-bold text-white mb-4">Vision Analysis</h1>
          <p className="text-gray-400 mb-6">Upload a single apparel image to extract all visual attributes instantly.</p>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Custom Target Features <span className="text-gray-500 text-xs font-normal">(Optional)</span>
            </label>
            <input
              type="text"
              placeholder="Comma separated (e.g., logo_placement, style_vibe)"
              value={customFeatures}
              onChange={(e) => setCustomFeatures(e.target.value)}
              className="w-full bg-black/40 border border-white/20 rounded-xl px-4 py-3 text-white focus:outline-none focus:border-cyan-500 transition-colors"
              disabled={loading}
            />
          </div>

          {!file ? (
            <div
              {...getRootProps()}
              className={`
                border-2 border-dashed rounded-3xl p-12 text-center cursor-pointer transition-all duration-300
                flex flex-col items-center justify-center min-h-[400px]
                ${isDragActive ? 'border-cyan-400 bg-cyan-400/10' : 'border-white/20 bg-black/40 hover:border-white/40 hover:bg-black/60'}
              `}
            >
              <input {...getInputProps()} />
              <div className="w-20 h-20 rounded-full bg-white/5 flex items-center justify-center mb-6 border border-white/10">
                <UploadCloud className={`w-10 h-10 ${isDragActive ? 'text-cyan-400 scale-110' : 'text-gray-400'} transition-all`} />
              </div>
              <h3 className="text-xl font-bold text-white mb-2">
                {isDragActive ? 'Drop image here...' : 'Drag & Drop Image'}
              </h3>
              <p className="text-gray-500 text-sm">Supports JPG, PNG, WEBP (Max 5MB)</p>
              <button className="mt-8 px-6 py-2 rounded-full bg-white/10 text-white text-sm font-medium hover:bg-white/20 transition-colors">
                Browse Files
              </button>
            </div>
          ) : (
            <div className="relative rounded-3xl overflow-hidden border border-white/10 bg-black/40 group">
              <img src={preview} alt="Preview" className="w-full h-[400px] object-cover" />
              <div className="absolute inset-0 bg-gradient-to-t from-black/80 via-black/20 to-transparent"></div>
              
              <button 
                onClick={removeImage}
                className="absolute top-4 right-4 bg-black/60 hover:bg-red-500 text-white rounded-full p-2 backdrop-blur-md transition-all z-10"
              >
                <XCircle className="w-6 h-6" />
              </button>
              
              <div className="absolute bottom-0 left-0 right-0 p-6 backdrop-blur-md bg-black/40 border-t border-white/10">
                <div className="flex items-center gap-3 mb-4">
                  <span className="text-white font-medium truncate flex-1">{file.name}</span>
                  <span className="text-xs text-gray-400 bg-white/10 px-2 py-1 rounded-md">
                    {(file.size / 1024 / 1024).toFixed(2)} MB
                  </span>
                </div>

                <button
                  onClick={handleAnalyze}
                  disabled={loading}
                  className={`w-full py-4 rounded-xl flex items-center justify-center gap-2 font-bold transition-all ${
                    loading 
                    ? 'bg-blue-600/50 text-white/50 cursor-not-allowed'
                    : 'bg-gradient-to-r from-blue-600 to-cyan-500 hover:from-blue-500 hover:to-cyan-400 text-white shadow-lg shadow-cyan-500/25'
                  }`}
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-5 h-5 animate-spin" />
                      Analyzing by AI Engine...
                    </>
                  ) : (
                    'Run Extractor'
                  )}
                </button>
              </div>
            </div>
          )}
        </motion.div>

        {/* Right Col: Results */}
        <motion.div initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} className="flex flex-col">
          <div className="bg-black/40 backdrop-blur-xl border border-white/10 rounded-3xl p-8 flex-1 relative overflow-hidden flex flex-col min-h-[500px]">
            {/* Background glowing orb */}
            <div className="absolute -top-32 -right-32 w-64 h-64 bg-cyan-500/20 blur-[100px] rounded-full pointer-events-none"></div>

            <h3 className="text-2xl font-bold text-white mb-6 border-b border-white/10 pb-4">Extraction Results</h3>

            {loading ? (
              <div className="flex-1 flex flex-col items-center justify-center text-cyan-400">
                <div className="relative">
                  <div className="w-16 h-16 border-4 border-cyan-500/20 rounded-full"></div>
                  <div className="w-16 h-16 border-4 border-cyan-400 rounded-full border-t-transparent animate-spin absolute top-0 left-0"></div>
                </div>
                <p className="mt-4 font-medium tracking-widest uppercase text-sm animate-pulse">Groq Vision Processing</p>
              </div>
            ) : !result ? (
              <div className="flex-1 flex flex-col items-center justify-center text-gray-500">
                <ImageIcon className="w-16 h-16 mb-4 opacity-20" />
                <p>Upload and analyze an image to view structured JSON attributes.</p>
              </div>
            ) : (
              <AnimatePresence>
                <motion.div 
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="flex-1"
                >
                  {result.status === 'success' ? (
                    <div>
                      <div className="flex items-center gap-3 mb-6 bg-green-500/10 border border-green-500/20 p-4 rounded-2xl">
                        <CheckCircle className="text-green-400 w-8 h-8" />
                        <div>
                          <h4 className="text-green-400 font-bold">Valid Clothing Detected</h4>
                          <p className="text-xs text-gray-400">DB ID: {result.db_id}</p>
                        </div>
                      </div>

                      <div className="space-y-4 max-h-[400px] overflow-y-auto pr-2 custom-scrollbar">
                        {Object.entries(result.features || {}).map(([key, value]) => (
                          <div key={key} className="flex justify-between items-center p-3 bg-white/5 rounded-xl border border-white/5 hover:bg-white/10 transition-colors">
                            <span className="text-gray-400 font-medium capitalize">{key.replace(/_/g, ' ')}</span>
                            <span className="text-white font-bold max-w-[50%] text-right truncate" title={String(value)}>
                              {String(value)}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  ) : (
                    <div className="flex-1 flex flex-col items-center justify-center text-red-400 text-center h-full">
                      <div className="w-20 h-20 rounded-full bg-red-500/10 flex items-center justify-center mb-6">
                        <XCircle className="w-10 h-10 text-red-500" />
                      </div>
                      <h4 className="text-xl font-bold mb-2">Rejected by Gatekeeper</h4>
                      <p className="text-gray-400 max-w-sm">{result.message}</p>
                    </div>
                  )}
                </motion.div>
              </AnimatePresence>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
