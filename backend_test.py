#!/usr/bin/env python3
"""
Backend API Testing for Macro Regime Engine Dashboard
Tests the /api/market/data endpoint and data structure validation
"""

import requests
import sys
from datetime import datetime
import json

class MacroRegimeAPITester:
    def __init__(self, base_url="https://data-viz-studio-2.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0

    def log_test(self, test_name, success, details=""):
        """Log test results"""
        self.tests_run += 1
        status = "✅ PASSED" if success else "❌ FAILED"
        print(f"{status} - {test_name}")
        if details:
            print(f"  Details: {details}")
        if success:
            self.tests_passed += 1

    def test_api_health(self):
        """Test basic API health"""
        try:
            response = requests.get(f"{self.base_url}/api/", timeout=10)
            success = response.status_code == 200
            details = f"Status: {response.status_code}, Response: {response.json()}"
            self.log_test("API Health Check", success, details)
            return success
        except Exception as e:
            self.log_test("API Health Check", False, str(e))
            return False

    def test_market_data_endpoint(self):
        """Test main market data endpoint"""
        try:
            response = requests.get(f"{self.base_url}/api/market/data", timeout=15)
            success = response.status_code == 200
            
            if success:
                data = response.json()
                self.log_test("Market Data Endpoint", True, f"Status: {response.status_code}")
                return data
            else:
                self.log_test("Market Data Endpoint", False, f"Status: {response.status_code}, Response: {response.text}")
                return None
        except Exception as e:
            self.log_test("Market Data Endpoint", False, str(e))
            return None

    def test_market_data_structure(self, data):
        """Test market data structure and required fields"""
        if not data:
            self.log_test("Market Data Structure", False, "No data to validate")
            return False

        try:
            # Test top-level structure
            required_fields = ['assets', 'us_macro_indicators', 'india_macro_indicators', 'regime_score', 'allocations', 'last_updated']
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                self.log_test("Market Data Structure", False, f"Missing fields: {missing_fields}")
                return False

            # Test assets structure
            assets = data.get('assets', [])
            if len(assets) != 5:
                self.log_test("Assets Count", False, f"Expected 5 assets, got {len(assets)}")
            else:
                self.log_test("Assets Count", True, f"Found {len(assets)} assets")

            # Test expected asset symbols
            expected_symbols = ['NIFTYBEES', 'SPX', 'NDX', 'GOLD', 'BTC']
            actual_symbols = [asset.get('symbol') for asset in assets]
            missing_symbols = [sym for sym in expected_symbols if sym not in actual_symbols]
            
            if missing_symbols:
                self.log_test("Asset Symbols", False, f"Missing symbols: {missing_symbols}")
            else:
                self.log_test("Asset Symbols", True, f"All expected symbols found: {actual_symbols}")

            # Test asset data structure
            for asset in assets:
                asset_fields = ['symbol', 'name', 'price', 'change_24h', 'dma_200', 'trend_score', 'momentum_score']
                missing_asset_fields = [field for field in asset_fields if field not in asset]
                if missing_asset_fields:
                    self.log_test(f"Asset {asset.get('symbol', 'Unknown')} Structure", False, f"Missing fields: {missing_asset_fields}")
                else:
                    self.log_test(f"Asset {asset.get('symbol')} Structure", True, "All fields present")

            # Test regime score structure
            regime_score = data.get('regime_score', {})
            regime_fields = ['total_score', 'market_regime', 'regime_description']
            missing_regime_fields = [field for field in regime_fields if field not in regime_score]
            if missing_regime_fields:
                self.log_test("Regime Score Structure", False, f"Missing fields: {missing_regime_fields}")
            else:
                self.log_test("Regime Score Structure", True, f"Score: {regime_score.get('total_score')}, Regime: {regime_score.get('market_regime')}")

            # Test macro indicators
            us_indicators = data.get('us_macro_indicators', [])
            india_indicators = data.get('india_macro_indicators', [])
            self.log_test("US Macro Indicators", len(us_indicators) > 0, f"Found {len(us_indicators)} indicators")
            self.log_test("India Macro Indicators", len(india_indicators) > 0, f"Found {len(india_indicators)} indicators")

            # Test allocations
            allocations = data.get('allocations', [])
            self.log_test("Asset Allocations", len(allocations) > 0, f"Found {len(allocations)} allocations")

            return True

        except Exception as e:
            self.log_test("Market Data Structure", False, str(e))
            return False

    def test_data_values(self, data):
        """Test data values are reasonable and not null"""
        if not data:
            return False

        try:
            # Test asset prices are positive
            assets = data.get('assets', [])
            for asset in assets:
                price = asset.get('price', 0)
                if price <= 0:
                    self.log_test(f"{asset.get('symbol')} Price Validation", False, f"Price {price} is not positive")
                else:
                    self.log_test(f"{asset.get('symbol')} Price Validation", True, f"Price: ${price:,.2f}")

            # Test regime score is within reasonable range
            regime_score = data.get('regime_score', {}).get('total_score', 0)
            if -10 <= regime_score <= 10:
                self.log_test("Regime Score Range", True, f"Score: {regime_score}")
            else:
                self.log_test("Regime Score Range", False, f"Score {regime_score} outside expected range")

            # Test allocation percentages sum to 100
            allocations = data.get('allocations', [])
            total_allocation = sum(alloc.get('allocation_percent', 0) for alloc in allocations)
            if abs(total_allocation - 100.0) < 0.1:  # Allow small rounding errors
                self.log_test("Allocation Total", True, f"Total: {total_allocation}%")
            else:
                self.log_test("Allocation Total", False, f"Total allocation {total_allocation}% != 100%")

            return True

        except Exception as e:
            self.log_test("Data Values Validation", False, str(e))
            return False

    def test_crypto_api_integration(self, data):
        """Test that crypto prices are being fetched (not just mock data)"""
        if not data:
            return False

        try:
            assets = data.get('assets', [])
            btc_asset = next((a for a in assets if a.get('symbol') == 'BTC'), None)
            gold_asset = next((a for a in assets if a.get('symbol') == 'GOLD'), None)

            if btc_asset:
                btc_price = btc_asset.get('price', 0)
                # BTC price should be in reasonable range (not the exact fallback value)
                if 20000 <= btc_price <= 200000:
                    self.log_test("Bitcoin Price Integration", True, f"BTC: ${btc_price:,.2f}")
                else:
                    self.log_test("Bitcoin Price Integration", False, f"BTC price {btc_price} seems unrealistic")

            if gold_asset:
                gold_price = gold_asset.get('price', 0)
                # Gold price should be in reasonable range
                if 1500 <= gold_price <= 5000:
                    self.log_test("Gold Price Integration", True, f"Gold: ${gold_price:,.2f}")
                else:
                    self.log_test("Gold Price Integration", False, f"Gold price {gold_price} seems unrealistic")

            return True

        except Exception as e:
            self.log_test("Crypto API Integration", False, str(e))
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🚀 Starting Macro Regime Engine Backend Tests")
        print("=" * 60)

        # Test API health first
        if not self.test_api_health():
            print("\n❌ API is not accessible. Stopping tests.")
            return False

        # Test main endpoint
        market_data = self.test_market_data_endpoint()
        
        if market_data:
            # Validate data structure
            self.test_market_data_structure(market_data)
            
            # Validate data values
            self.test_data_values(market_data)
            
            # Test crypto integration
            self.test_crypto_api_integration(market_data)

        # Print summary
        print("\n" + "=" * 60)
        print(f"📊 Test Summary: {self.tests_passed}/{self.tests_run} tests passed")
        success_rate = (self.tests_passed / self.tests_run * 100) if self.tests_run > 0 else 0
        print(f"✨ Success Rate: {success_rate:.1f}%")
        
        return self.tests_passed == self.tests_run

def main():
    tester = MacroRegimeAPITester()
    success = tester.run_all_tests()
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())