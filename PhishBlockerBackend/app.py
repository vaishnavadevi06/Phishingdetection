from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from hashlib import sha256
from fastapi.middleware.cors import CORSMiddleware
from web3 import Web3
import json
import os
from dotenv import load_dotenv

# ---------------------------
# Load environment variables
# ---------------------------
load_dotenv()

GANACHE_URL = os.getenv("GANACHE_URL")          # e.g. http://127.0.0.1:7545
PRIVATE_KEY = os.getenv("PRIVATE_KEY")          # 64 hex chars
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")

if not all([GANACHE_URL, PRIVATE_KEY, CONTRACT_ADDRESS]):
    raise RuntimeError("❌ Missing values in .env file")

# ---------------------------
# FastAPI App
# ---------------------------
app = FastAPI(title="PhishBlocker Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows Chrome extension to access
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# Request Model
# ---------------------------
class URLItem(BaseModel):
    url: str

# ---------------------------
# Phishing keywords
# ---------------------------
PHISHING_KEYWORDS = ["phish", "fake", "login", "bank", "secure"]

# ---------------------------
# Web3 Setup
# ---------------------------
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
if not w3.is_connected():
    raise RuntimeError("❌ Ganache not running on the specified port")

account = w3.eth.account.from_key(PRIVATE_KEY)

# Load ABI
with open("contract_abi.json", "r") as f:
    ABI = json.load(f)

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=ABI
)

# ---------------------------
# Routes
# ---------------------------
@app.get("/")
def root():
    return {"message": "PhishBlocker backend is running!"}

@app.post("/check")
def check_url(item: URLItem):
    try:
        url = item.url.lower()

        # Simple phishing detection
        threat_score = 0.9 if any(k in url for k in PHISHING_KEYWORDS) else 0.1
        url_hash = sha256(url.encode()).hexdigest()

        tx_hash = None

        # Store hash on blockchain ONLY if phishing
        if threat_score >= 0.7:
            nonce = w3.eth.get_transaction_count(account.address)

            txn = contract.functions.storeHash(url_hash).build_transaction({
                "from": account.address,
                "nonce": nonce,
                "gas": 200000,
                "gasPrice": w3.to_wei("20", "gwei")
            })

            signed_txn = w3.eth.account.sign_transaction(txn, PRIVATE_KEY)
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction).hex()

        return {
            "url": url,
            "threatScore": threat_score,
            "hash": url_hash,
            "blockchainTx": tx_hash
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
