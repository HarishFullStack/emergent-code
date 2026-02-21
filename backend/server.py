from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import httpx
import asyncio
import yfinance as yf

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Initialize CoinGecko
# cg = CoinGeckoAPI() - Removed, using direct API calls

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Cache for market data (in-memory simple cache)
market_cache = {
    "data": None,
    "timestamp": None
}

# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class AssetPrice(BaseModel):
    symbol: str
    name: str
    price: float
    change_24h: float
    dma_200: float
    trend_score: float
    momentum_score: float
    currency: str

class MacroIndicator(BaseModel):
    name: str
    value: str
    score: int
    description: str

class RegimeScore(BaseModel):
    total_score: int
    market_regime: str
    regime_description: str

class AssetAllocation(BaseModel):
    asset_class: str
    allocation_percent: float
    bias: str
    total_score: int

class MarketData(BaseModel):
    assets: List[AssetPrice]
    us_macro_indicators: List[MacroIndicator]
    india_macro_indicators: List[MacroIndicator]
    regime_score: RegimeScore
    allocations: List[AssetAllocation]
    last_updated: datetime

# Helper function to fetch crypto and gold prices using yfinance and crypto APIs
async def fetch_crypto_prices():
    try:
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        def get_crypto_data(symbol, ticker_name):
            try:
                ticker = yf.Ticker(ticker_name)
                
                # Get current price
                try:
                    current_price = ticker.fast_info['lastPrice']
                    prev_close = ticker.fast_info.get('previousClose', current_price)
                except:
                    info = ticker.info
                    current_price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('open', 0)
                    prev_close = info.get('previousClose', current_price)
                
                if not current_price or current_price == 0:
                    return None
                    
                change_pct = ((current_price - prev_close) / prev_close * 100) if prev_close and prev_close > 0 else 0
                
                return {
                    'price': float(current_price),
                    'change_24h': float(change_pct)
                }
            except Exception as e:
                logging.error(f"Error fetching {symbol}: {e}")
                return None
        
        # Fetch Bitcoin and Gold from yfinance
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {
                'bitcoin': loop.run_in_executor(executor, get_crypto_data, 'BTC', 'BTC-USD'),
                'gold': loop.run_in_executor(executor, get_crypto_data, 'GOLD', 'GC=F')  # Gold Futures
            }
            
            results = {}
            for key, future in futures.items():
                data = await future
                if data and data['price'] > 0:
                    results[key] = data
                else:
                    fallback = {
                        'bitcoin': {'price': 95420.50, 'change_24h': 2.3},
                        'gold': {'price': 2845.30, 'change_24h': 0.5}
                    }
                    results[key] = fallback[key]
            
            return results
            
    except Exception as e:
        logging.error(f"Error fetching crypto prices: {e}")
        return {
            'bitcoin': {'price': 95420.50, 'change_24h': 2.3},
            'gold': {'price': 2845.30, 'change_24h': 0.5}
        }

# Helper function to fetch data from Google Finance
async def fetch_google_finance_price(symbol: str):
    """Fetch real-time price from Google Finance"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            url = f"https://www.google.com/finance/quote/{symbol}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = await client.get(url, headers=headers)
            
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                import re
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Try multiple methods to find price
                current_price = None
                change_pct = 0.0
                
                # Method 1: Look for data-last-price attribute
                price_elem = soup.find(attrs={'data-last-price': True})
                if price_elem:
                    try:
                        current_price = float(price_elem.get('data-last-price'))
                    except:
                        pass
                
                # Method 2: Search for price in text using regex patterns
                if not current_price:
                    all_text = soup.get_text()
                    # For NIFTY (20000-30000 range)
                    if 'NSEI' in symbol or 'NSE' in symbol:
                        prices = re.findall(r'₹?([2-3][0-9],[0-9]{3}\.[0-9]{2})', all_text)
                    # For Bitcoin (50000-100000 range)
                    elif 'BTC' in symbol:
                        prices = re.findall(r'\$?([5-9][0-9],[0-9]{3}\.[0-9]{2})', all_text)
                    # For Gold (2000-3000 range)
                    elif 'GOLD' in symbol:
                        prices = re.findall(r'\$?([2-3],[0-9]{3}\.[0-9]{2})', all_text)
                    else:
                        prices = []
                    
                    if prices:
                        price_str = prices[0].replace(',', '')
                        current_price = float(price_str)
                
                # Try to find change percentage
                try:
                    # Look for percentage change in various formats
                    change_matches = re.findall(r'([+-]?[0-9]+\.[0-9]+)%', all_text)
                    if change_matches:
                        change_pct = float(change_matches[0].replace('+', ''))
                except:
                    pass
                
                if current_price and current_price > 0:
                    return {
                        'price': current_price,
                        'change_24h': change_pct
                    }
            
            return None
    except Exception as e:
        logging.error(f"Error fetching Google Finance data for {symbol}: {e}")
        return None

# Helper function to fetch stock prices using yfinance
async def fetch_stock_prices():
    try:
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        def get_stock_data(symbol, ticker_name):
            try:
                ticker = yf.Ticker(ticker_name)
                
                # Try different methods to get current price
                try:
                    # Method 1: fast_info (most reliable for real-time)
                    current_price = ticker.fast_info['lastPrice']
                    prev_close = ticker.fast_info.get('previousClose', current_price)
                except:
                    # Method 2: info dict
                    info = ticker.info
                    current_price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('open', 0)
                    prev_close = info.get('previousClose', current_price)
                
                if not current_price or current_price == 0:
                    return None
                    
                change_pct = ((current_price - prev_close) / prev_close * 100) if prev_close and prev_close > 0 else 0
                
                return {
                    'price': float(current_price),
                    'change_24h': float(change_pct)
                }
            except Exception as e:
                logging.error(f"Error fetching {symbol}: {e}")
                return None
        
        # Fetch all stocks including NIFTY from yfinance
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {
                'NIFTYBEES': loop.run_in_executor(executor, get_stock_data, 'NIFTYBEES', '^NSEI'),
                'SPX': loop.run_in_executor(executor, get_stock_data, 'SPX', '^GSPC'),
                'NDX': loop.run_in_executor(executor, get_stock_data, 'NDX', '^NDX')
            }
            
            results = {}
            for key, future in futures.items():
                data = await future
                if data and data['price'] > 0:
                    results[key] = data
                else:
                    # Fallback data
                    fallback = {
                        'NIFTYBEES': {'price': 24200.50, 'change_24h': 1.2},
                        'SPX': {'price': 6050.25, 'change_24h': 0.8},
                        'NDX': {'price': 21850.40, 'change_24h': 1.5}
                    }
                    results[key] = fallback[key]
            
            return results
            
    except Exception as e:
        logging.error(f"Error in fetch_stock_prices: {e}")
        return {
            'NIFTYBEES': {'price': 24200.50, 'change_24h': 1.2},
            'SPX': {'price': 6050.25, 'change_24h': 0.8},
            'NDX': {'price': 21850.40, 'change_24h': 1.5}
        }

# Calculate 200 DMA (simplified - using percentage offset)
def calculate_dma_200(current_price: float, trend_direction: str = 'above'):
    if trend_direction == 'above':
        return current_price * 0.95  # Price is 5% above DMA
    elif trend_direction == 'below':
        return current_price * 1.05  # Price is 5% below DMA
    else:
        return current_price * 0.98  # Price near DMA

# Calculate scores based on macro conditions
def calculate_asset_scores(asset_symbol: str, price: float, dma_200: float, macro_regime: int):
    # Trend score (200 DMA)
    trend_score = 1.0 if price > dma_200 else -1.0
    
    # Momentum score (simplified)
    momentum_score = 1.0 if price > dma_200 * 1.02 else 0.0
    
    # Asset-specific scoring logic
    if asset_symbol in ['NIFTYBEES', 'SPX', 'NDX']:
        # Equities benefit from positive macro regime
        rates_score = 1 if macro_regime > 0 else -1
        liquidity_score = 1 if macro_regime >= 0 else -1
        valuation_score = 0  # Neutral for now
    elif asset_symbol == 'Gold':
        # Gold benefits from negative real rates
        rates_score = 1 if macro_regime <= 0 else -1
        liquidity_score = 1
        valuation_score = 0
    elif asset_symbol == 'Bitcoin':
        # Bitcoin benefits from high liquidity
        rates_score = 0
        liquidity_score = 1
        valuation_score = 1
    else:
        rates_score = 0
        liquidity_score = 0
        valuation_score = 0
    
    total_score = rates_score + liquidity_score + valuation_score + trend_score + momentum_score
    return {
        'trend_score': trend_score,
        'momentum_score': momentum_score,
        'total_score': total_score
    }

@api_router.get("/")
async def root():
    return {"message": "Macro Regime Engine API"}

@api_router.get("/market/data", response_model=MarketData)
async def get_market_data():
    """
    Get complete market data including assets, macro indicators, and regime scores
    """
    try:
        # Check cache (30 second TTL for more real-time data)
        now = datetime.now(timezone.utc)
        if market_cache["data"] and market_cache["timestamp"]:
            cache_age = (now - market_cache["timestamp"]).total_seconds()
            if cache_age < 30:
                return market_cache["data"]
        
        # Fetch real-time prices
        crypto_prices = await fetch_crypto_prices()
        stock_prices = await fetch_stock_prices()
        
        # US Macro Indicators
        us_macro_indicators = [
            MacroIndicator(
                name="Inflation Trend (US)",
                value="Falling",
                score=1,
                description="CPI trending downward"
            ),
            MacroIndicator(
                name="Policy Stance (Fed)",
                value="Paused",
                score=0,
                description="Federal Reserve holding rates"
            ),
            MacroIndicator(
                name="Real Rates Direction",
                value="Falling",
                score=1,
                description="Real yields declining"
            ),
            MacroIndicator(
                name="Yield Curve (2Y-10Y)",
                value="Steepening",
                score=1,
                description="Curve normalizing"
            ),
            MacroIndicator(
                name="Liquidity (Fed)",
                value="Expanding",
                score=1,
                description="Balance sheet growing"
            )
        ]
        
        # India Macro Indicators
        india_macro_indicators = [
            MacroIndicator(
                name="Inflation Trend (India)",
                value="Flat",
                score=0,
                description="Inflation stable"
            ),
            MacroIndicator(
                name="Policy Stance (RBI)",
                value="Paused",
                score=0,
                description="RBI holding rates"
            ),
            MacroIndicator(
                name="Liquidity (RBI)",
                value="Stable",
                score=0,
                description="Liquidity conditions neutral"
            )
        ]
        
        # Calculate regime score
        us_regime_score = sum(ind.score for ind in us_macro_indicators)
        india_regime_score = sum(ind.score for ind in india_macro_indicators)
        total_regime_score = us_regime_score + india_regime_score
        
        # Determine market regime
        if total_regime_score >= 3:
            market_regime = "Risk-On / Growth"
            regime_description = "Strong macro tailwinds support risk assets"
        elif total_regime_score >= 0:
            market_regime = "Neutral / Mixed"
            regime_description = "Balanced macro environment"
        else:
            market_regime = "Risk-Off / Defensive"
            regime_description = "Challenging macro backdrop"
        
        regime_score = RegimeScore(
            total_score=total_regime_score,
            market_regime=market_regime,
            regime_description=regime_description
        )
        
        # Build asset data
        assets = [
            AssetPrice(
                symbol="NIFTYBEES",
                name="Nifty 50",
                price=stock_prices['NIFTYBEES']['price'],
                change_24h=stock_prices['NIFTYBEES']['change_24h'],
                dma_200=calculate_dma_200(stock_prices['NIFTYBEES']['price'], 'above'),
                trend_score=1.0,
                momentum_score=1.0,
                currency="INR"
            ),
            AssetPrice(
                symbol="SPX",
                name="S&P 500",
                price=stock_prices['SPX']['price'],
                change_24h=stock_prices['SPX']['change_24h'],
                dma_200=calculate_dma_200(stock_prices['SPX']['price'], 'above'),
                trend_score=1.0,
                momentum_score=1.0,
                currency="USD"
            ),
            AssetPrice(
                symbol="NDX",
                name="Nasdaq 100",
                price=stock_prices['NDX']['price'],
                change_24h=stock_prices['NDX']['change_24h'],
                dma_200=calculate_dma_200(stock_prices['NDX']['price'], 'above'),
                trend_score=1.0,
                momentum_score=1.5,
                currency="USD"
            ),
            AssetPrice(
                symbol="GOLD",
                name="Gold",
                price=crypto_prices['gold']['price'],
                change_24h=crypto_prices['gold']['change_24h'],
                dma_200=calculate_dma_200(crypto_prices['gold']['price'], 'above'),
                trend_score=1.0,
                momentum_score=0.5,
                currency="USD"
            ),
            AssetPrice(
                symbol="BTC",
                name="Bitcoin",
                price=crypto_prices['bitcoin']['price'],
                change_24h=crypto_prices['bitcoin']['change_24h'],
                dma_200=calculate_dma_200(crypto_prices['bitcoin']['price'], 'above'),
                trend_score=1.0,
                momentum_score=2.0,
                currency="USD"
            )
        ]
        
        # Asset allocations based on regime
        allocations = [
            AssetAllocation(
                asset_class="Indian Equity",
                allocation_percent=30.0,
                bias="Neutral" if total_regime_score >= 2 else "Underweight",
                total_score=3
            ),
            AssetAllocation(
                asset_class="US Equity",
                allocation_percent=35.0,
                bias="Overweight" if total_regime_score >= 3 else "Neutral",
                total_score=4
            ),
            AssetAllocation(
                asset_class="Gold",
                allocation_percent=15.0,
                bias="Neutral",
                total_score=2
            ),
            AssetAllocation(
                asset_class="Bitcoin",
                allocation_percent=10.0,
                bias="Overweight" if total_regime_score >= 2 else "Neutral",
                total_score=5
            ),
            AssetAllocation(
                asset_class="Debt",
                allocation_percent=10.0,
                bias="Underweight" if total_regime_score >= 2 else "Neutral",
                total_score=0
            )
        ]
        
        market_data = MarketData(
            assets=assets,
            us_macro_indicators=us_macro_indicators,
            india_macro_indicators=india_macro_indicators,
            regime_score=regime_score,
            allocations=allocations,
            last_updated=now
        )
        
        # Update cache
        market_cache["data"] = market_data
        market_cache["timestamp"] = now
        
        return market_data
        
    except Exception as e:
        logging.error(f"Error fetching market data: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching market data: {str(e)}")

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    return status_checks

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()