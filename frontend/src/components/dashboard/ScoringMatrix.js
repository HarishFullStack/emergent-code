import { motion } from 'framer-motion';

export default function ScoringMatrix({ assets, allocations }) {
  const getScoreColor = (score) => {
    if (score >= 1) return 'text-green-500';
    if (score >= 0) return 'text-yellow-500';
    return 'text-red-500';
  };

  const getAssetAllocation = (symbol) => {
    const mapping = {
      'NIFTYBEES': 'Indian Equity',
      'SPX': 'US Equity',
      'NDX': 'US Equity',
      'GOLD': 'Gold',
      'BTC': 'Bitcoin'
    };
    const className = mapping[symbol];
    return allocations?.find(a => a.asset_class === className);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="bg-[#0A0A0A] border border-[#27272A]/50 rounded-lg p-5"
      data-testid="scoring-matrix"
    >
      <div className="text-white text-lg font-semibold mb-4">Asset Scoring Matrix</div>
      
      <div className="overflow-x-auto">
        <table className="w-full text-sm text-left">
          <thead>
            <tr className="text-[#A1A1AA] font-medium border-b border-[#27272A]/50">
              <th className="pb-3 font-medium">Asset</th>
              <th className="pb-3 text-right font-mono font-medium">Price</th>
              <th className="pb-3 text-right font-mono font-medium">200 DMA</th>
              <th className="pb-3 text-right font-mono font-medium">Trend</th>
              <th className="pb-3 text-right font-mono font-medium">Momentum</th>
              <th className="pb-3 text-right font-medium">Bias</th>
            </tr>
          </thead>
          <tbody>
            {assets?.map((asset, idx) => {
              const allocation = getAssetAllocation(asset.symbol);
              const currencySymbol = asset.currency === 'INR' ? '₹' : '$';
              return (
                <tr 
                  key={idx} 
                  className="border-b border-[#27272A]/20 hover:bg-[#121212] transition-colors"
                  data-testid={`asset-row-${asset.symbol}`}
                >
                  <td className="py-3">
                    <div className="font-medium text-white">{asset.name}</div>
                    <div className="text-[#A1A1AA] text-xs font-mono mt-0.5">{asset.symbol}</div>
                  </td>
                  <td className="py-3 font-mono text-right text-white">
                    {currencySymbol}{asset.price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </td>
                  <td className="py-3 font-mono text-right text-[#A1A1AA]">
                    {currencySymbol}{asset.dma_200.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                  </td>
                  <td className={`py-3 font-mono text-right font-medium ${getScoreColor(asset.trend_score)}`}>
                    {asset.trend_score > 0 ? '+' : ''}{asset.trend_score.toFixed(1)}
                  </td>
                  <td className={`py-3 font-mono text-right font-medium ${getScoreColor(asset.momentum_score)}`}>
                    {asset.momentum_score > 0 ? '+' : ''}{asset.momentum_score.toFixed(1)}
                  </td>
                  <td className="py-3 text-right">
                    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${
                      allocation?.bias === 'Overweight' ? 'bg-green-500/10 text-green-500' :
                      allocation?.bias === 'Underweight' ? 'bg-red-500/10 text-red-500' :
                      'bg-yellow-500/10 text-yellow-500'
                    }`}>
                      {allocation?.bias || 'Neutral'}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </motion.div>
  );
}