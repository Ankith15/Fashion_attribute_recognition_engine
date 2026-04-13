import { BrowserRouter, Routes, Route, Link, useLocation } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import { Camera, UploadCloud, FolderOpen, Activity, Download } from 'lucide-react';
import React from 'react';

import DashboardPage from './pages/DashboardPage';
import AnalyzePage from './pages/AnalyzePage';
import BulkUploadPage from './pages/BulkUploadPage';
import CollectionsPage from './pages/CollectionsPage';

const Sidebar = () => {
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Dashboard', icon: Activity },
    { path: '/analyze', label: 'Single Analyze', icon: Camera },
    { path: '/bulk-upload', label: 'Bulk Engine', icon: UploadCloud },
    { path: '/collections', label: 'Export Data', icon: Download },
  ];

  return (
    <div className="w-64 h-screen bg-black/40 backdrop-blur-xl border-r border-white/10 flex flex-col p-6 absolute lg:relative z-20">
      <div className="flex items-center gap-3 mb-12">
        <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-400 to-purple-500 flex items-center justify-center">
          <Camera className="text-white w-5 h-5" />
        </div>
        <div>
          <h1 className="text-white font-bold text-lg leading-tight">FARE</h1>
          <p className="text-cyan-400 text-xs font-medium tracking-wider">ENTERPRISE</p>
        </div>
      </div>

      <nav className="flex-1 flex flex-col gap-2">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.path;
          return (
            <Link
              key={item.path}
              to={item.path}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-300 ${
                isActive
                  ? 'bg-gradient-to-r from-purple-500/20 to-cyan-500/20 text-white border border-white/20 shadow-lg shadow-purple-500/10'
                  : 'text-gray-400 hover:text-white hover:bg-white/5 border border-transparent'
              }`}
            >
              <Icon className={`w-5 h-5 ${isActive ? 'text-cyan-400' : ''}`} />
              <span className="font-medium">{item.label}</span>
            </Link>
          );
        })}
      </nav>

      <div className="mt-auto">
        <div className="p-4 bg-gradient-to-br from-purple-500/10 to-cyan-500/10 rounded-xl border border-white/5">
          <div className="flex items-center gap-3 mb-2">
            <div className="w-2 h-2 rounded-full bg-green-400 animate-pulse"></div>
            <span className="text-sm font-medium text-white">System Online</span>
          </div>
          <p className="text-xs text-gray-400">AI Engine is ready to process images.</p>
        </div>
      </div>
    </div>
  );
};

const Layout = ({ children }) => {
  return (
    <div className="flex h-screen bg-[#06060c] overflow-hidden selection:bg-purple-500/30">
      <Sidebar />
      <main className="flex-1 relative overflow-y-auto">
        {/* Abstract Background Elements */}
        <div className="absolute top-[-20%] left-[-10%] w-[50%] h-[50%] bg-purple-600/20 blur-[120px] rounded-full pointer-events-none"></div>
        <div className="absolute top-[40%] right-[-10%] w-[40%] h-[40%] bg-cyan-600/10 blur-[120px] rounded-full pointer-events-none"></div>
        
        <div className="relative z-10 p-8 min-h-full text-white">
          {children}
        </div>
      </main>
    </div>
  );
};

export default function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Toaster 
          position="top-right"
          toastOptions={{
            style: {
              background: 'rgba(20, 20, 30, 0.8)',
              backdropFilter: 'blur(10px)',
              border: '1px solid rgba(255, 255, 255, 0.1)',
              color: '#fff',
            },
          }} 
        />
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/analyze" element={<AnalyzePage />} />
          <Route path="/bulk-upload" element={<BulkUploadPage />} />
          <Route path="/collections" element={<CollectionsPage />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
