import random
import hashlib
import hmac
import base58
import requests
import time
from mnemonic import Mnemonic
from bip32 import BIP32
import ecdsa
from ecdsa.curves import SECP256k1
from ecdsa.keys import SigningKey
import asyncio
import aiohttp
from typing import Dict, List, Optional, Tuple
import multiprocessing
from concurrent.futures import ThreadPoolExecutor
import json

class CryptoScanner:
    def __init__(self):
        self.mnemo = Mnemonic("english")
        self.is_running = False
        self.supported_networks = {
            "bitcoin": {
                "name": "Bitcoin",
                "symbol": "BTC",
                "endpoints": [
                    "https://blockstream.info/api/address/{address}",
                    "https://api.blockcypher.com/v1/btc/main/addrs/{address}/balance"
                ]
            },
            "ethereum": {
                "name": "Ethereum", 
                "symbol": "ETH",
                "endpoints": [
                    "https://api.etherscan.io/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken"
                ]
            },
            "bsc": {
                "name": "Binance Smart Chain",
                "symbol": "BNB", 
                "endpoints": [
                    "https://api.bscscan.com/api?module=account&action=balance&address={address}&tag=latest&apikey=YourApiKeyToken"
                ]
            },
            "solana": {
                "name": "Solana",
                "symbol": "SOL",
                "endpoints": [
                    "https://api.mainnet-beta.solana.com"
                ]
            },
            "litecoin": {
                "name": "Litecoin",
                "symbol": "LTC", 
                "endpoints": [
                    "https://api.blockcypher.com/v1/ltc/main/addrs/{address}/balance"
                ]
            },
            "tron": {
                "name": "Tron",
                "symbol": "TRX",
                "endpoints": [
                    "https://api.trongrid.io/v1/accounts/{address}"
                ]
            }
        }
        
    def generate_mnemonic(self, word_count: int = None) -> str:
        """توليد عبارة استرداد عشوائية"""
        if word_count is None:
            word_count = random.choice([12, 24])  # عشوائي بين 12 و 24 كلمة
        
        strength = 128 if word_count == 12 else 256
        return self.mnemo.generate(strength=strength)
    
    def mnemonic_to_seed(self, mnemonic: str, passphrase: str = "") -> bytes:
        """تحويل عبارة الاسترداد إلى seed"""
        return self.mnemo.to_seed(mnemonic, passphrase)
    
    def derive_bitcoin_address(self, seed: bytes) -> Tuple[str, str]:
        """اشتقاق عنوان البيتكوين والمفتاح الخاص"""
        try:
            bip32 = BIP32.from_seed(seed)
            # مسار البيتكوين القياسي: m/44'/0'/0'/0/0
            private_key = bip32.get_privkey_from_path("m/44'/0'/0'/0/0")
            public_key = bip32.get_pubkey_from_path("m/44'/0'/0'/0/0")
            
            # تحويل المفتاح العام إلى عنوان Bitcoin
            sha256_hash = hashlib.sha256(public_key).digest()
            ripemd160_hash = hashlib.new('ripemd160', sha256_hash).digest()
            
            # إضافة بادئة الشبكة (0x00 للشبكة الرئيسية)
            versioned_payload = b'\x00' + ripemd160_hash
            
            # حساب checksum
            checksum = hashlib.sha256(hashlib.sha256(versioned_payload).digest()).digest()[:4]
            
            # تكوين العنوان النهائي
            address_bytes = versioned_payload + checksum
            address = base58.b58encode(address_bytes).decode('utf-8')
            
            private_key_hex = private_key.hex()
            
            return address, private_key_hex
        except Exception as e:
            print(f"خطأ في اشتقاق عنوان البيتكوين: {e}")
            return None, None
    
    def derive_ethereum_address(self, seed: bytes) -> Tuple[str, str]:
        """اشتقاق عنوان الإيثيريوم والمفتاح الخاص"""
        try:
            bip32 = BIP32.from_seed(seed)
            # مسار الإيثيريوم القياسي: m/44'/60'/0'/0/0
            private_key = bip32.get_privkey_from_path("m/44'/60'/0'/0/0")
            
            # إنشاء المفتاح العام من المفتاح الخاص
            signing_key = SigningKey.from_string(private_key, curve=SECP256k1)
            verifying_key = signing_key.get_verifying_key()
            public_key = verifying_key.to_string()
            
            # حساب عنوان الإيثيريوم (آخر 20 بايت من Keccak-256 hash)
            from Crypto.Hash import keccak
            keccak_hash = keccak.new(digest_bits=256)
            keccak_hash.update(public_key)
            address = "0x" + keccak_hash.hexdigest()[-40:]
            
            private_key_hex = private_key.hex()
            
            return address, private_key_hex
        except Exception as e:
            print(f"خطأ في اشتقاق عنوان الإيثيريوم: {e}")
            return None, None
    
    def derive_solana_address(self, seed: bytes) -> Tuple[str, str]:
        """اشتقاق عنوان سولانا والمفتاح الخاص"""
        try:
            # سولانا تستخدم Ed25519
            import nacl.signing
            import nacl.encoding
            
            # استخدام أول 32 بايت من seed كمفتاح خاص
            private_key = seed[:32]
            signing_key = nacl.signing.SigningKey(private_key)
            verify_key = signing_key.verify_key
            
            # عنوان سولانا هو المفتاح العام مُرمز بـ base58
            address = base58.b58encode(verify_key.encode()).decode('utf-8')
            private_key_hex = private_key.hex()
            
            return address, private_key_hex
        except Exception as e:
            print(f"خطأ في اشتقاق عنوان سولانا: {e}")
            return None, None
    
    async def check_balance_async(self, address: str, network: str) -> float:
        """فحص الرصيد بشكل غير متزامن"""
        network_info = self.supported_networks.get(network)
        if not network_info:
            return 0.0
        
        async with aiohttp.ClientSession() as session:
            for endpoint in network_info["endpoints"]:
                try:
                    url = endpoint.format(address=address)
                    
                    if network == "bitcoin":
                        if "blockstream" in url:
                            async with session.get(url, timeout=5) as response:
                                if response.status == 200:
                                    data = await response.json()
                                    # الرصيد بالساتوشي، تحويل إلى BTC
                                    balance_satoshi = data.get('chain_stats', {}).get('funded_txo_sum', 0)
                                    return balance_satoshi / 100000000  # تحويل إلى BTC
                        elif "blockcypher" in url:
                            async with session.get(url, timeout=5) as response:
                                if response.status == 200:
                                    data = await response.json()
                                    balance_satoshi = data.get('balance', 0)
                                    return balance_satoshi / 100000000
                    
                    elif network == "ethereum":
                        # ملاحظة: يحتاج API key حقيقي للعمل
                        async with session.get(url, timeout=5) as response:
                            if response.status == 200:
                                data = await response.json()
                                if data.get('status') == '1':
                                    balance_wei = int(data.get('result', '0'))
                                    return balance_wei / 1000000000000000000  # تحويل إلى ETH
                    
                    elif network == "solana":
                        payload = {
                            "jsonrpc": "2.0",
                            "id": 1,
                            "method": "getBalance",
                            "params": [address]
                        }
                        async with session.post(url, json=payload, timeout=5) as response:
                            if response.status == 200:
                                data = await response.json()
                                balance_lamports = data.get('result', {}).get('value', 0)
                                return balance_lamports / 1000000000  # تحويل إلى SOL
                    
                    # إضافة المزيد من الشبكات حسب الحاجة
                    
                except Exception as e:
                    print(f"خطأ في فحص {network} على {url}: {e}")
                    continue
        
        return 0.0
    
    def check_balance_sync(self, address: str, network: str) -> float:
        """فحص الرصيد بشكل متزامن (للاستخدام في multiprocessing)"""
        network_info = self.supported_networks.get(network)
        if not network_info:
            return 0.0
        
        for endpoint in network_info["endpoints"]:
            try:
                url = endpoint.format(address=address)
                
                if network == "bitcoin":
                    if "blockstream" in url:
                        response = requests.get(url, timeout=5)
                        if response.status_code == 200:
                            data = response.json()
                            balance_satoshi = data.get('chain_stats', {}).get('funded_txo_sum', 0)
                            return balance_satoshi / 100000000
                    elif "blockcypher" in url:
                        response = requests.get(url, timeout=5)
                        if response.status_code == 200:
                            data = response.json()
                            balance_satoshi = data.get('balance', 0)
                            return balance_satoshi / 100000000
                
                elif network == "ethereum":
                    response = requests.get(url, timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        if data.get('status') == '1':
                            balance_wei = int(data.get('result', '0'))
                            return balance_wei / 1000000000000000000
                
                elif network == "solana":
                    payload = {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "getBalance",
                        "params": [address]
                    }
                    response = requests.post(url, json=payload, timeout=5)
                    if response.status_code == 200:
                        data = response.json()
                        balance_lamports = data.get('result', {}).get('value', 0)
                        return balance_lamports / 1000000000
                
            except Exception as e:
                print(f"خطأ في فحص {network}: {e}")
                continue
        
        return 0.0
    
    def scan_single_wallet(self) -> Optional[Dict]:
        """فحص محفظة واحدة عبر جميع الشبكات"""
        try:
            # توليد عبارة استرداد عشوائية
            mnemonic = self.generate_mnemonic()
            seed = self.mnemonic_to_seed(mnemonic)
            
            # فحص كل شبكة
            for network_key, network_info in self.supported_networks.items():
                try:
                    address = None
                    private_key = None
                    
                    if network_key == "bitcoin":
                        address, private_key = self.derive_bitcoin_address(seed)
                    elif network_key in ["ethereum", "bsc"]:
                        address, private_key = self.derive_ethereum_address(seed)
                    elif network_key == "solana":
                        address, private_key = self.derive_solana_address(seed)
                    # يمكن إضافة المزيد من الشبكات
                    
                    if address and private_key:
                        # فحص الرصيد
                        balance = self.check_balance_sync(address, network_key)
                        
                        if balance > 0:
                            return {
                                "mnemonic": mnemonic,
                                "private_key": private_key,
                                "address": address,
                                "network": network_info["name"],
                                "symbol": network_info["symbol"],
                                "balance": balance,
                                "timestamp": time.time()
                            }
                
                except Exception as e:
                    print(f"خطأ في فحص الشبكة {network_key}: {e}")
                    continue
            
            # إرجاع معلومات المحاولة حتى لو لم تكن إيجابية
            return {
                "mnemonic": mnemonic,
                "checked": True,
                "timestamp": time.time()
            }
            
        except Exception as e:
            print(f"خطأ في فحص المحفظة: {e}")
            return None
    
    def start_scanning(self):
        """بدء عملية المسح"""
        self.is_running = True
    
    def stop_scanning(self):
        """إيقاف عملية المسح"""
        self.is_running = False
    
    def parallel_scan(self, num_processes: int = None) -> List[Dict]:
        """فحص متوازي باستخدام multiprocessing"""
        if num_processes is None:
            num_processes = multiprocessing.cpu_count()
        
        results = []
        
        with ThreadPoolExecutor(max_workers=num_processes) as executor:
            futures = []
            
            # إنشاء مهام الفحص
            for _ in range(num_processes * 10):  # فحص 10 محافظ لكل معالج
                if not self.is_running:
                    break
                future = executor.submit(self.scan_single_wallet)
                futures.append(future)
            
            # جمع النتائج
            for future in futures:
                try:
                    result = future.result(timeout=30)
                    if result and result.get("balance", 0) > 0:
                        results.append(result)
                except Exception as e:
                    print(f"خطأ في المعالجة المتوازية: {e}")
        
        return results

