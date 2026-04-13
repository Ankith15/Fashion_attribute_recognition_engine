import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Download, FolderOpen, Search, Code } from 'lucide-react';
import { api } from '../services/api';
import toast from 'react-hot-toast';

export default function CollectionsPage() {
  const [collectionName, setCollectionName] = useState('');

  const handleDownload = () => {
    if (!collectionName.trim()) {
      toast.error('Please enter a collection name');
      return;
    }
    
    // The browser will handle downloading the stream
    toast.success(`Exporting collection: ${collectionName}`);
    api.downloadCollectionCSV(collectionName);
    setCollectionName(''); // Clear after trigger
  };

  return (
    <div className="max-w-4xl mx-auto py-8">
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-green-500/10 border border-green-500/20 text-green-400 text-sm font-medium mb-6">
          <FolderOpen className="w-4 h-4" />
          Data Export
        </div>
        
        <h1 className="text-4xl font-bold text-white mb-4">Export Collections</h1>
        <p className="text-gray-400 text-lg mb-10">
          Download dynamically generated CSV reports containing AI extracted features for all images processed in a specific collection.
        </p>

        <div className="bg-black/40 backdrop-blur-xl border border-white/10 rounded-3xl p-8 shadow-2xl relative overflow-hidden">
          {/* Abstract BG effect */}
          <div className="absolute top-0 right-0 w-64 h-64 bg-green-500/5 blur-[100px] rounded-full pointer-events-none"></div>

          <div className="flex flex-col md:flex-row gap-4 max-w-2xl relative z-10">
            <div className="flex-1 relative">
              <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <Search className="text-gray-500 w-5 h-5" />
              </div>
              <input
                type="text"
                placeholder="Enter Collection Name (e.g., nike_summer_24)"
                value={collectionName}
                onChange={(e) => setCollectionName(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleDownload()}
                className="w-full bg-black/50 border border-white/10 rounded-2xl py-4 pl-12 pr-4 text-white placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-green-500/50 focus:border-transparent transition-all"
              />
            </div>
            
            <button
              onClick={handleDownload}
              className="px-8 py-4 bg-gradient-to-r from-green-500 to-emerald-600 hover:from-green-400 hover:to-emerald-500 text-white font-bold rounded-2xl flex items-center justify-center gap-3 transition-transform active:scale-95 shadow-lg shadow-green-500/20 whitespace-nowrap"
            >
              <Download className="w-5 h-5" />
              Download CSV
            </button>
          </div>

          <div className="mt-12 pt-8 border-t border-white/5">
            <h3 className="text-white font-medium mb-4 flex items-center gap-2">
              <Code className="w-5 h-5 text-gray-400" />
              How Dynamic Export Works
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                <div className="text-green-400 font-bold mb-2">1. Flattened JSON</div>
                <p className="text-sm text-gray-400">Nested JSON attributes from the database are flattened into top-level columns automatically.</p>
              </div>
              <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                <div className="text-cyan-400 font-bold mb-2">2. Dynamic Headers</div>
                <p className="text-sm text-gray-400">If 100 images have "sleeve_length" and 1 image has "pattern," both columns will be included entirely.</p>
              </div>
              <div className="p-4 bg-white/5 rounded-xl border border-white/5">
                <div className="text-purple-400 font-bold mb-2">3. Streamed Response</div>
                <p className="text-sm text-gray-400">The backend streams rows directly to the browser. Massive collections will not crash the server RAM.</p>
              </div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
