import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown } from 'lucide-react';
import { useState, useEffect } from 'react';

export default function AssetCard({ asset, index }) {
  const [prevPrice, setPrevPrice] = useState(asset.price);
  const [flashClass, setFlashClass] = useState('');

  useEffect(() => {
    if (asset.price !== prevPrice) {
      setFlashClass(asset.price > prevPrice ? 'price-flash-green' : 'price-flash-red');
      setTimeout(() => setFlashClass(''), 600);
      setPrevPrice(asset.price);
    }
  }, [asset.price, prevPrice]);

  const isPositive = asset.change_24h >= 0;
  const priceAboveDMA = asset.price > asset.dma_200;
  const currencySymbol = asset.currency === 'INR' ? '₹' : '$';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay: index * 0.1 }}
      className={`bg-[#0A0A0A] border border-[#27272A]/50 hover:border-[#3B82F6]/50 rounded-lg p-4 transition-all ${flashClass}`}
      data-testid={`asset-card-${asset.symbol}`}
    >
      <div className="flex items-start justify-between mb-3">
        <div>
          <div className="text-white font-medium text-sm">{asset.name}</div>
          <div className="text-[#A1A1AA] text-xs font-mono mt-0.5">{asset.symbol}</div>
        </div>
        {isPositive ? (
          <TrendingUp className="w-4 h-4 text-green-500" />
        ) : (
          <TrendingDown className="w-4 h-4 text-red-500" />
        )}
      </div>

      <div className="font-mono text-2xl font-bold text-white mb-2" data-testid={`price-${asset.symbol}`}>
        {currencySymbol}{asset.price.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
      </div>

      <div className="flex items-center gap-2 mb-3">
        <div className={`text-sm font-medium ${isPositive ? 'text-green-500' : 'text-red-500'}`}>
          {isPositive ? '+' : ''}{asset.change_24h.toFixed(2)}%
        </div>
        <div className="text-[#52525B] text-xs">24h</div>
      </div>

      <div className="pt-3 border-t border-[#27272A]/50">
        <div className="flex items-center justify-between text-xs">
          <span className="text-[#A1A1AA]">200 DMA</span>
          <span className={`font-mono font-medium ${
            priceAboveDMA ? 'text-green-500' : 'text-red-500'
          }`}>
            {currencySymbol}{asset.dma_200.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </span>
        </div>
        <div className="flex items-center justify-between text-xs mt-2">
          <span className="text-[#A1A1AA]">Trend</span>
          <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${
            priceAboveDMA 
              ? 'bg-green-500/10 text-green-500' 
              : 'bg-red-500/10 text-red-500'
          }`}>
            {priceAboveDMA ? 'Above' : 'Below'}
          </span>
        </div>
      </div>
    </motion.div>
  );
}