import React from 'react';
import { motion } from 'framer-motion';
import { Camera, UploadCloud, Download, TrendingUp, ShieldCheck, Zap } from 'lucide-react';
import { Link } from 'react-router-dom';

const stats = [
  { label: 'Accuracy', value: '99.8%', icon: ShieldCheck, color: 'text-green-400' },
  { label: 'Processing Time', value: '< 2s', icon: Zap, color: 'text-amber-400' },
  { label: 'Attributes Tracked', value: '15+', icon: TrendingUp, color: 'text-purple-400' },
];

const actionCards = [
  {
    title: 'Single Image Analysis',
    description: 'Instantly extract fashion attributes from a single image using the Groq AI Vision model.',
    icon: Camera,
    path: '/analyze',
    color: 'from-cyan-500/20 to-blue-500/20',
    borderColor: 'border-cyan-500/30',
    iconColor: 'text-cyan-400'
  },
  {
    title: 'Bulk Zip Upload',
    description: 'Process hundreds of images at once in the background. Group them into named collections.',
    icon: UploadCloud,
    path: '/bulk-upload',
    color: 'from-purple-500/20 to-pink-500/20',
    borderColor: 'border-purple-500/30',
    iconColor: 'text-purple-400'
  },
  {
    title: 'Export Collections',
    description: 'Download full CSV reports of your processed collections with dynamic headers based on attributes.',
    icon: Download,
    path: '/collections',
    color: 'from-green-500/20 to-emerald-500/20',
    borderColor: 'border-green-500/30',
    iconColor: 'text-green-400'
  }
];

export default function DashboardPage() {
  return (
    <div className="max-w-6xl mx-auto py-8">
      {/* Hero Section */}
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
        className="mb-16"
      >
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 text-sm font-medium mb-6">
          <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
          Engine v1.0 Online
        </div>
        <h1 className="text-5xl lg:text-7xl font-bold tracking-tight text-white mb-6">
          Fashion Attribute
          <br />
          <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 via-purple-500 to-pink-500">
            Recognition Engine
          </span>
        </h1>
        <p className="text-xl text-gray-400 max-w-2xl leading-relaxed">
          Enterprise-scale computer vision platform explicitly built for catalog enrichment.
          Identify categories, colors, patterns, and custom features instantly.
        </p>

        {/* Stats Row */}
        <div className="flex gap-8 mt-10">
          {stats.map((stat, idx) => (
            <div key={idx} className="flex flex-col gap-1">
              <div className="flex items-center gap-2 text-gray-400 mb-1">
                <stat.icon className={`w-4 h-4 ${stat.color}`} />
                <span className="text-sm uppercase tracking-wider font-semibold">{stat.label}</span>
              </div>
              <span className="text-3xl font-bold text-white tracking-tight">{stat.value}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Action Cards */}
      <motion.div 
        initial={{ opacity: 0, y: 30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, delay: 0.2 }}
        className="grid grid-cols-1 md:grid-cols-3 gap-6"
      >
        {actionCards.map((card, idx) => (
          <Link to={card.path} key={idx}>
            <div className={`
              h-full p-8 rounded-3xl bg-gradient-to-br ${card.color} 
              border bg-black/40 backdrop-blur-sm ${card.borderColor}
              hover:scale-[1.02] hover:shadow-xl hover:shadow-black/50 transition-all duration-300
              group cursor-pointer
            `}>
              <div className="w-14 h-14 rounded-2xl bg-black/50 border border-white/5 flex items-center justify-center mb-6 group-hover:scale-110 transition-transform duration-300">
                <card.icon className={`w-7 h-7 ${card.iconColor}`} />
              </div>
              <h3 className="text-2xl font-bold text-white mb-3">{card.title}</h3>
              <p className="text-gray-400 leading-relaxed">{card.description}</p>
            </div>
          </Link>
        ))}
      </motion.div>
    </div>
  );
}
