"""
Hassan-Core Smart Hunter - الصياد الذكي المتقدم
نظام فحص متقدم مع التبديل التلقائي بين نقاط الاتصال والتحسين الذكي
"""

import asyncio
import aiohttp
import random
import time
import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from enum import Enum
import logging
from datetime import datetime, timedelta
import hashlib
import hmac

# إعداد نظام السجلات
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NetworkStatus(Enum):
    ACTIVE = "active"
    SLOW = "slow"
    FAILED = "failed"
    RATE_LIMITED = "rate_limited"

@dataclass
class EndpointStats:
    url: str
    success_count: int = 0
    failure_count: int = 0
    avg_response_time: float = 0.0
    last_used: datetime = None
    status: NetworkStatus = NetworkStatus.ACTIVE
    rate_limit_reset: datetime = None

@dataclass
class ScanResult:
    mnemonic: str
    private_key: str
    address: str
    network: str
    symbol: str
    balance: float
    timestamp: float
    endpoint_used: str

class SmartHunter:
    def __init__(self):
        self.is_running = False
        self.scan_stats = {
            "total_checked": 0,
            "positive_results": 0,
            "start_time": None,
            "current_speed": 0,
            "networks_status": {}
        }
        
        # نقاط الاتصال المتقدمة مع النسخ الاحتياطية
        self.network_endpoints = {
            "bitcoin": {
                "name": "Bitcoin",
                "symbol": "BTC",
                "endpoints": [
                    {
                        "url": "https://blockstream.info/api/address/{address}",
                        "type": "blockstream",
                        "rate_limit": 10,  # طلبات في الثانية
                        "priority": 1
                    },
                    {
                        "url": "https://api.blockcypher.com/v1/btc/main/addrs/{address}/balance",
                        "type": "blockcypher",
                        "rate_limit": 5,
                        "priority": 2
                    },
                    {
                        "url": "https://chain.api.btc.com/v3/address/{address}",
                        "type": "btc_com",
                        "rate_limit": 3,
                        "priority": 3
                    },
                    {
                        "url": "https://api.blockchain.info/haskoin-store/btc/address/{address}/balance",
                        "type": "blockchain_info",
                        "rate_limit": 1,
                        "priority": 4
                    }
                ]
            },
            "ethereum": {
                "name": "Ethereum",
                "symbol": "ETH",
                "endpoints": [
                    {
                        "url": "https://api.etherscan.io/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken",
                        "type": "etherscan",
                        "rate_limit": 5,
                        "priority": 1
                    },
                    {
                        "url": "https://eth-mainnet.alchemyapi.io/v2/demo/getBalance?address={address}",
                        "type": "alchemy",
                        "rate_limit": 3,
                        "priority": 2
                    },
                    {
                        "url": "https://api.ethplorer.io/getAddressInfo/{address}?apiKey=freekey",
                        "type": "ethplorer",
                        "rate_limit": 2,
                        "priority": 3
                    }
                ]
            },
            "bsc": {
                "name": "Binance Smart Chain",
                "symbol": "BNB",
                "endpoints": [
                    {
                        "url": "https://api.bscscan.com/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken",
                        "type": "bscscan",
                        "rate_limit": 5,
                        "priority": 1
                    },
                    {
                        "url": "https://bsc-dataseed.binance.org/",
                        "type": "binance_rpc",
                        "rate_limit": 3,
                        "priority": 2
                    }
                ]
            },
            "polygon": {
                "name": "Polygon",
                "symbol": "MATIC",
                "endpoints": [
                    {
                        "url": "https://api.polygonscan.com/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken",
                        "type": "polygonscan",
                        "rate_limit": 5,
                        "priority": 1
                    }
                ]
            },
            "solana": {
                "name": "Solana",
                "symbol": "SOL",
                "endpoints": [
                    {
                        "url": "https://api.mainnet-beta.solana.com",
                        "type": "solana_rpc",
                        "rate_limit": 10,
                        "priority": 1
                    },
                    {
                        "url": "https://solana-api.projectserum.com",
                        "type": "serum",
                        "rate_limit": 5,
                        "priority": 2
                    }
                ]
            },
            "litecoin": {
                "name": "Litecoin",
                "symbol": "LTC",
                "endpoints": [
                    {
                        "url": "https://api.blockcypher.com/v1/ltc/main/addrs/{address}/balance",
                        "type": "blockcypher",
                        "rate_limit": 5,
                        "priority": 1
                    }
                ]
            },
            "dogecoin": {
                "name": "Dogecoin",
                "symbol": "DOGE",
                "endpoints": [
                    {
                        "url": "https://api.blockcypher.com/v1/doge/main/addrs/{address}/balance",
                        "type": "blockcypher",
                        "rate_limit": 5,
                        "priority": 1
                    }
                ]
            },
            "tron": {
                "name": "Tron",
                "symbol": "TRX",
                "endpoints": [
                    {
                        "url": "https://api.trongrid.io/v1/accounts/{address}",
                        "type": "trongrid",
                        "rate_limit": 10,
                        "priority": 1
                    },
                    {
                        "url": "https://apilist.tronscan.org/api/account?address={address}",
                        "type": "tronscan",
                        "rate_limit": 5,
                        "priority": 2
                    }
                ]
            }
        }
        
        # إحصائيات نقاط الاتصال
        self.endpoint_stats = {}
        self._initialize_endpoint_stats()
        
        # إعدادات التحسين الذكي
        self.adaptive_settings = {
            "min_delay": 0.1,
            "max_delay": 2.0,
            "current_delay": 0.5,
            "success_threshold": 0.8,
            "failure_threshold": 0.3
        }
        
    def _initialize_endpoint_stats(self):
        """تهيئة إحصائيات نقاط الاتصال"""
        for network, config in self.network_endpoints.items():
            for endpoint in config["endpoints"]:
                key = f"{network}_{endpoint['type']}"
                self.endpoint_stats[key] = EndpointStats(
                    url=endpoint["url"],
                    last_used=datetime.now() - timedelta(hours=1)
                )
    
    def _get_best_endpoint(self, network: str) -> Optional[Dict]:
        """اختيار أفضل نقطة اتصال للشبكة المحددة"""
        if network not in self.network_endpoints:
            return None
        
        endpoints = self.network_endpoints[network]["endpoints"]
        available_endpoints = []
        
        for endpoint in endpoints:
            key = f"{network}_{endpoint['type']}"
            stats = self.endpoint_stats[key]
            
            # تحقق من حالة نقطة الاتصال
            if stats.status == NetworkStatus.RATE_LIMITED:
                if stats.rate_limit_reset and datetime.now() < stats.rate_limit_reset:
                    continue
                else:
                    stats.status = NetworkStatus.ACTIVE
            
            if stats.status == NetworkStatus.FAILED:
                # إعادة تجربة النقاط الفاشلة بعد 5 دقائق
                if datetime.now() - stats.last_used > timedelta(minutes=5):
                    stats.status = NetworkStatus.ACTIVE
                else:
                    continue
            
            # حساب نقاط الجودة
            success_rate = stats.success_count / max(1, stats.success_count + stats.failure_count)
            response_score = 1.0 / max(0.1, stats.avg_response_time)
            priority_score = 1.0 / endpoint["priority"]
            
            quality_score = (success_rate * 0.5) + (response_score * 0.3) + (priority_score * 0.2)
            
            available_endpoints.append({
                "endpoint": endpoint,
                "stats": stats,
                "quality_score": quality_score
            })
        
        if not available_endpoints:
            return None
        
        # ترتيب حسب الجودة
        available_endpoints.sort(key=lambda x: x["quality_score"], reverse=True)
        return available_endpoints[0]["endpoint"]
    
    def _update_endpoint_stats(self, network: str, endpoint_type: str, 
                             success: bool, response_time: float):
        """تحديث إحصائيات نقطة الاتصال"""
        key = f"{network}_{endpoint_type}"
        if key not in self.endpoint_stats:
            return
        
        stats = self.endpoint_stats[key]
        stats.last_used = datetime.now()
        
        if success:
            stats.success_count += 1
            stats.status = NetworkStatus.ACTIVE
        else:
            stats.failure_count += 1
            if stats.failure_count > 5:
                stats.status = NetworkStatus.FAILED
        
        # تحديث متوسط وقت الاستجابة
        total_requests = stats.success_count + stats.failure_count
        if total_requests > 1:
            stats.avg_response_time = (
                (stats.avg_response_time * (total_requests - 1) + response_time) / total_requests
            )
        else:
            stats.avg_response_time = response_time
    
    async def _check_balance_smart(self, address: str, network: str) -> Tuple[float, str]:
        """فحص الرصيد مع التبديل الذكي بين نقاط الاتصال"""
        endpoint = self._get_best_endpoint(network)
        if not endpoint:
            return 0.0, "no_endpoint"
        
        start_time = time.time()
        
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                url = endpoint["url"].format(address=address)
                
                async with session.get(url) as response:
                    response_time = time.time() - start_time
                    
                    if response.status == 200:
                        data = await response.json()
                        balance = await self._parse_balance_response(data, network, endpoint["type"])
                        
                        self._update_endpoint_stats(network, endpoint["type"], True, response_time)
                        return balance, endpoint["type"]
                    
                    elif response.status == 429:  # Rate limited
                        key = f"{network}_{endpoint['type']}"
                        self.endpoint_stats[key].status = NetworkStatus.RATE_LIMITED
                        self.endpoint_stats[key].rate_limit_reset = datetime.now() + timedelta(minutes=1)
                        
                        # جرب نقطة اتصال أخرى
                        return await self._check_balance_smart(address, network)
                    
                    else:
                        self._update_endpoint_stats(network, endpoint["type"], False, response_time)
                        return 0.0, f"error_{response.status}"
        
        except Exception as e:
            response_time = time.time() - start_time
            self._update_endpoint_stats(network, endpoint["type"], False, response_time)
            logger.error(f"خطأ في فحص {network} على {endpoint['type']}: {e}")
            return 0.0, "exception"
    
    async def _parse_balance_response(self, data: Dict, network: str, endpoint_type: str) -> float:
        """تحليل استجابة الرصيد حسب نوع نقطة الاتصال"""
        try:
            if network == "bitcoin":
                if endpoint_type == "blockstream":
                    balance_satoshi = data.get('chain_stats', {}).get('funded_txo_sum', 0)
                    return balance_satoshi / 100000000
                elif endpoint_type == "blockcypher":
                    balance_satoshi = data.get('balance', 0)
                    return balance_satoshi / 100000000
                elif endpoint_type == "btc_com":
                    balance_satoshi = data.get('data', {}).get('balance', 0)
                    return balance_satoshi / 100000000
                elif endpoint_type == "blockchain_info":
                    balance_satoshi = data.get('confirmed', 0)
                    return balance_satoshi / 100000000
            
            elif network == "ethereum":
                if endpoint_type == "etherscan":
                    if data.get('status') == '1':
                        balance_wei = int(data.get('result', '0'))
                        return balance_wei / 1000000000000000000
                elif endpoint_type == "ethplorer":
                    balance_wei = data.get('ETH', {}).get('balance', 0)
                    return balance_wei
            
            elif network == "solana":
                if endpoint_type in ["solana_rpc", "serum"]:
                    balance_lamports = data.get('result', {}).get('value', 0)
                    return balance_lamports / 1000000000
            
            elif network == "tron":
                if endpoint_type == "trongrid":
                    balance_sun = data.get('data', [{}])[0].get('balance', 0)
                    return balance_sun / 1000000
                elif endpoint_type == "tronscan":
                    balance_sun = data.get('balance', 0)
                    return balance_sun / 1000000
            
            # إضافة المزيد من الشبكات...
            
        except Exception as e:
            logger.error(f"خطأ في تحليل استجابة {network}/{endpoint_type}: {e}")
        
        return 0.0
    
    def _adapt_scanning_speed(self):
        """تكييف سرعة المسح حسب الأداء"""
        total_requests = sum(
            stats.success_count + stats.failure_count 
            for stats in self.endpoint_stats.values()
        )
        
        if total_requests < 10:
            return
        
        success_rate = sum(
            stats.success_count for stats in self.endpoint_stats.values()
        ) / total_requests
        
        if success_rate > self.adaptive_settings["success_threshold"]:
            # تسريع المسح
            self.adaptive_settings["current_delay"] = max(
                self.adaptive_settings["min_delay"],
                self.adaptive_settings["current_delay"] * 0.9
            )
        elif success_rate < self.adaptive_settings["failure_threshold"]:
            # تبطيء المسح
            self.adaptive_settings["current_delay"] = min(
                self.adaptive_settings["max_delay"],
                self.adaptive_settings["current_delay"] * 1.2
            )
    
    async def scan_wallet_smart(self, mnemonic: str, seed: bytes) -> Optional[ScanResult]:
        """فحص محفظة واحدة بذكاء عبر جميع الشبكات"""
        from crypto_scanner import CryptoScanner
        
        scanner = CryptoScanner()
        
        # فحص كل شبكة بالتوازي
        tasks = []
        for network_key, network_info in self.network_endpoints.items():
            task = self._scan_network_smart(scanner, mnemonic, seed, network_key, network_info)
            tasks.append(task)
        
        # انتظار جميع النتائج
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # البحث عن النتائج الإيجابية
        for result in results:
            if isinstance(result, ScanResult) and result.balance > 0:
                return result
        
        return None
    
    async def _scan_network_smart(self, scanner, mnemonic: str, seed: bytes, 
                                network_key: str, network_info: Dict) -> Optional[ScanResult]:
        """فحص شبكة واحدة بذكاء"""
        try:
            address = None
            private_key = None
            
            # اشتقاق العنوان حسب نوع الشبكة
            if network_key == "bitcoin":
                address, private_key = scanner.derive_bitcoin_address(seed)
            elif network_key in ["ethereum", "bsc", "polygon"]:
                address, private_key = scanner.derive_ethereum_address(seed)
            elif network_key == "solana":
                address, private_key = scanner.derive_solana_address(seed)
            # يمكن إضافة المزيد من الشبكات
            
            if not address or not private_key:
                return None
            
            # فحص الرصيد بذكاء
            balance, endpoint_used = await self._check_balance_smart(address, network_key)
            
            if balance > 0:
                return ScanResult(
                    mnemonic=mnemonic,
                    private_key=private_key,
                    address=address,
                    network=network_info["name"],
                    symbol=network_info["symbol"],
                    balance=balance,
                    timestamp=time.time(),
                    endpoint_used=endpoint_used
                )
        
        except Exception as e:
            logger.error(f"خطأ في فحص الشبكة {network_key}: {e}")
        
        return None
    
    def get_network_status(self) -> Dict:
        """الحصول على حالة جميع الشبكات"""
        status = {}
        
        for network in self.network_endpoints.keys():
            network_stats = []
            for endpoint in self.network_endpoints[network]["endpoints"]:
                key = f"{network}_{endpoint['type']}"
                if key in self.endpoint_stats:
                    stats = self.endpoint_stats[key]
                    network_stats.append({
                        "type": endpoint["type"],
                        "status": stats.status.value,
                        "success_rate": stats.success_count / max(1, stats.success_count + stats.failure_count),
                        "avg_response_time": stats.avg_response_time,
                        "last_used": stats.last_used.isoformat() if stats.last_used else None
                    })
            
            status[network] = network_stats
        
        return status
    
    def start_hunting(self):
        """بدء عملية الصيد الذكي"""
        self.is_running = True
        self.scan_stats["start_time"] = time.time()
        logger.info("🎯 بدء الصياد الذكي Hassan-Core")
    
    def stop_hunting(self):
        """إيقاف عملية الصيد الذكي"""
        self.is_running = False
        logger.info("⏹️ تم إيقاف الصياد الذكي")
    
    async def hunt_continuously(self, callback=None):
        """الصيد المستمر مع التحسين التلقائي"""
        from crypto_scanner import CryptoScanner
        
        scanner = CryptoScanner()
        
        while self.is_running:
            try:
                # توليد محفظة عشوائية
                mnemonic = scanner.generate_mnemonic()
                seed = scanner.mnemonic_to_seed(mnemonic)
                
                # فحص المحفظة بذكاء
                result = await self.scan_wallet_smart(mnemonic, seed)
                
                # تحديث الإحصائيات
                self.scan_stats["total_checked"] += 1
                
                if result and result.balance > 0:
                    self.scan_stats["positive_results"] += 1
                    logger.info(f"🎉 نتيجة إيجابية! {result.symbol}: {result.balance}")
                    
                    if callback:
                        await callback(result)
                
                # تحديث السرعة
                if self.scan_stats["start_time"]:
                    elapsed = time.time() - self.scan_stats["start_time"]
                    self.scan_stats["current_speed"] = self.scan_stats["total_checked"] / elapsed if elapsed > 0 else 0
                
                # تكييف السرعة
                self._adapt_scanning_speed()
                
                # توقف تكيفي
                await asyncio.sleep(self.adaptive_settings["current_delay"])
                
            except Exception as e:
                logger.error(f"خطأ في دورة الصيد: {e}")
                await asyncio.sleep(1)

