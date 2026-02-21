import { useEffect, useState } from 'react';
import '@/App.css';
import axios from 'axios';
import { RefreshCw } from 'lucide-react';
import { Toaster, toast } from 'sonner';
import RegimeCard from './components/dashboard/RegimeCard';
import AssetCard from './components/dashboard/AssetCard';
import MacroPanel from './components/dashboard/MacroPanel';
import AllocationChart from './components/dashboard/AllocationChart';
import ScoringMatrix from './components/dashboard/ScoringMatrix';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [marketData, setMarketData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [lastUpdate, setLastUpdate] = useState(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  const fetchMarketData = async (showToast = false) => {
    try {
      setIsRefreshing(true);
      const response = await axios.get(`${API}/market/data`);
      setMarketData(response.data);
      setLastUpdate(new Date());
      if (showToast) {
        toast.success('Market data updated');
      }
    } catch (error) {
      console.error('Error fetching market data:', error);
      toast.error('Failed to fetch market data');
    } finally {
      setLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchMarketData();
    
    // Auto-refresh every 60 seconds
    const interval = setInterval(() => {
      fetchMarketData();
    }, 60000);

    return () => clearInterval(interval);
  }, []);

  const handleManualRefresh = () => {
    fetchMarketData(true);
  };

  if (loading) {
    return (
      <div className="App min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-[#3B82F6] mb-4" />
          <div className="text-white text-lg">Loading Market Data...</div>
        </div>
      </div>
    );
  }

  return (
    <div className="App min-h-screen">
      <Toaster position="top-right" theme="dark" />
      
      {/* Header */}
      <header className="border-b border-[#27272A] bg-[#0A0A0A]/80 backdrop-blur-xl sticky top-0 z-50">
        <div className="max-w-[1600px] mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-white text-2xl font-bold tracking-tight" data-testid="dashboard-title">
                Macro Regime Engine
              </h1>
              <p className="text-[#A1A1AA] text-sm mt-1">Asset Scoring & Allocation Dashboard</p>
            </div>
            
            <div className="flex items-center gap-4">
              {lastUpdate && (
                <div className="text-[#A1A1AA] text-sm">
                  Last updated: <span className="font-mono text-white">{lastUpdate.toLocaleTimeString()}</span>
                </div>
              )}
              <button
                onClick={handleManualRefresh}
                disabled={isRefreshing}
                className="flex items-center gap-2 px-4 py-2 bg-[#3B82F6] hover:bg-[#2563EB] text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                data-testid="refresh-button"
              >
                <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
                Refresh
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Dashboard */}
      <main className="max-w-[1600px] mx-auto px-6 py-8">
        {/* Bento Grid Layout */}
        <div className="grid grid-cols-1 md:grid-cols-4 lg:grid-cols-12 gap-4">
          
          {/* Regime Score Card - Large */}
          <div className="col-span-full md:col-span-4 lg:col-span-3 row-span-2">
            <RegimeCard regimeScore={marketData?.regime_score} />
          </div>
          
          {/* Asset Overview Cards */}
          <div className="col-span-full lg:col-span-9">
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
              {marketData?.assets?.map((asset, idx) => (
                <AssetCard key={asset.symbol} asset={asset} index={idx} />
              ))}
            </div>
          </div>
          
          {/* Allocation Chart */}
          <div className="col-span-full md:col-span-4 lg:col-span-4">
            <AllocationChart allocations={marketData?.allocations} />
          </div>
          
          {/* US Macro Indicators */}
          <div className="col-span-full md:col-span-6 lg:col-span-4">
            <MacroPanel 
              title="US Macro Indicators" 
              indicators={marketData?.us_macro_indicators}
              region="us"
            />
          </div>
          
          {/* India Macro Indicators */}
          <div className="col-span-full md:col-span-6 lg:col-span-4">
            <MacroPanel 
              title="India Macro Indicators" 
              indicators={marketData?.india_macro_indicators}
              region="india"
            />
          </div>
          
          {/* Scoring Matrix - Full Width */}
          <div className="col-span-full">
            <ScoringMatrix 
              assets={marketData?.assets}
              allocations={marketData?.allocations}
            />
          </div>
        </div>
      </main>
      
      {/* Footer */}
      <footer className="border-t border-[#27272A] mt-12">
        <div className="max-w-[1600px] mx-auto px-6 py-6">
          <div className="text-[#52525B] text-sm text-center">
            Data sources: CoinGecko (Crypto & Gold) • Market data updates every 60 seconds
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;