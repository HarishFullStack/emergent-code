import { motion } from 'framer-motion';
import { ChevronUp, ChevronDown, Minus } from 'lucide-react';

export default function MacroPanel({ title, indicators, region }) {
  const getScoreIcon = (score) => {
    if (score === 1) return <ChevronUp className="w-4 h-4 text-green-500" />;
    if (score === -1) return <ChevronDown className="w-4 h-4 text-red-500" />;
    return <Minus className="w-4 h-4 text-yellow-500" />;
  };

  const getScoreBadge = (score) => {
    if (score === 1) return 'bg-green-500/10 text-green-500';
    if (score === -1) return 'bg-red-500/10 text-red-500';
    return 'bg-yellow-500/10 text-yellow-500';
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="bg-[#0A0A0A] border border-[#27272A]/50 rounded-lg p-5"
      data-testid={`macro-panel-${region}`}
    >
      <div className="text-white text-lg font-semibold mb-4">{title}</div>
      
      <div className="space-y-3">
        {indicators?.map((indicator, idx) => (
          <div 
            key={idx} 
            className="flex items-center justify-between py-2 border-b border-[#27272A]/20 last:border-0"
            data-testid={`indicator-${indicator.name.toLowerCase().replace(/\s+/g, '-')}`}
          >
            <div className="flex-1">
              <div className="text-white text-sm font-medium">{indicator.name}</div>
              <div className="text-[#A1A1AA] text-xs mt-0.5">{indicator.description}</div>
            </div>
            
            <div className="flex items-center gap-2 ml-4">
              <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${getScoreBadge(indicator.score)}`}>
                {indicator.value}
              </span>
              {getScoreIcon(indicator.score)}
            </div>
          </div>
        ))}
      </div>
      
      <div className="mt-4 pt-4 border-t border-[#27272A]/50">
        <div className="flex items-center justify-between">
          <span className="text-[#A1A1AA] text-sm">Total Score</span>
          <span className="font-mono text-lg font-bold text-white">
            {indicators?.reduce((sum, ind) => sum + ind.score, 0) || 0}
          </span>
        </div>
      </div>
    </motion.div>
  );
}