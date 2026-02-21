import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function RegimeCard({ regimeScore, className = '' }) {
  const getRegimeColor = (score) => {
    if (score >= 3) return 'text-green-500';
    if (score >= 0) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getRegimeIcon = (score) => {
    if (score >= 3) return <TrendingUp className="w-8 h-8" />;
    if (score >= 0) return <Minus className="w-8 h-8" />;
    return <TrendingDown className="w-8 h-8" />;
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className={`bg-[#0A0A0A] border border-[#27272A] rounded-lg p-5 h-full relative overflow-hidden ${className}`}
      data-testid="regime-score-card"
    >
      <div className="tracing-beam" />
      
      {/* Radial gradient background */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,_var(--tw-gradient-stops))] from-blue-500/5 via-transparent to-transparent" />
      
      <div className="relative z-10">
        <div className="text-[#A1A1AA] text-xs font-medium mb-4 uppercase tracking-wider">
          Market Regime
        </div>
        
        <div className={`flex items-center gap-3 mb-4 ${getRegimeColor(regimeScore?.total_score || 0)}`}>
          {getRegimeIcon(regimeScore?.total_score || 0)}
          <div className="font-mono text-5xl font-bold" data-testid="regime-score-display">
            {regimeScore?.total_score || 0}
          </div>
        </div>
        
        <div className="text-white text-xl font-semibold mb-2">
          {regimeScore?.market_regime || 'Loading...'}
        </div>
        
        <div className="text-[#A1A1AA] text-sm leading-relaxed">
          {regimeScore?.regime_description || 'Calculating market conditions...'}
        </div>
        
        <div className="mt-6 pt-4 border-t border-[#27272A]/50">
          <div className="text-[#52525B] text-xs">
            Based on macro indicators
          </div>
        </div>
      </div>
    </motion.div>
  );
}