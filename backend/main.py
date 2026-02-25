import asyncio
import json
import random
import logging
from datetime import datetime, timedelta
import pandas as pd
import redis.asyncio as redis
import uvicorn
import yfinance as yf
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

# --- Configuration ---
app = FastAPI()
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

# CORS is vital for React to talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("StockAPI")

# --- Helper Functions ---

async def get_historical_data(symbol: str):
    """
    Fetches 1-day historical data (1m interval) from yfinance.
    Checks Redis cache first.
    """
    cache_key = f"stock_history:{symbol}"

    # 1. Check Redis Cache
    cached_data = await redis_client.get(cache_key)
    if cached_data:
        logger.info(f"Serving {symbol} from Cache")
        return json.loads(cached_data)

    # 2. Fetch from API (if not cached)
    logger.info(f"Fetching {symbol} from API")
    try:
        # Fetch last 24h of 1m intervals
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="1d", interval="1m")
        
        # --- THE FIX IS HERE ---
        if df.empty:
            return {"error": "No data found"}
            
        
        df.index = pd.to_datetime(df.index)
        
        # Format for Frontend (Plotly)
        data = {
            "time": [dt.strftime('%Y-%m-%d %H:%M:%S') for dt in df.index],
            "open": df['Open'].tolist(),
            "high": df['High'].tolist(),
            "low": df['Low'].tolist(),
            "close": df['Close'].tolist()
        }
        
        # 3. Cache in Redis (Expire in 60 seconds to keep fresh)
        await redis_client.set(cache_key, json.dumps(data), ex=60)
        return data
    except Exception as e:
        logger.error(f"Error fetching data: {e}")
        return {"error": "Failed to fetch data"}

async def simulate_stock_price(symbol: str, websocket: WebSocket):
    """
    Simulates real-time price updates (Random Walk) based on the last close price.
    In a production app, this would be a consumer of a Kafka topic or external WebSocket.
    """
    # Get initial price reference
    history = await get_historical_data(symbol)
    if "close" in history and history["close"]:
        current_price = float(history["close"][-1])
    else:
        current_price = 150.0 # Default fallback

    while True:
        try:
            # Simulate a small price movement (-0.5% to +0.5%)
            change = current_price * random.uniform(-0.0005, 0.0005)
            current_price += change
            
            payload = {
                "symbol": symbol,
                "price": round(current_price, 2),
                "timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            await websocket.send_json(payload)
            await asyncio.sleep(1) # Send update every second
        except WebSocketDisconnect:
            break
        except Exception as e:
            logger.error(f"Simulation error: {e}")
            break

# --- Endpoints ---

@app.get("/api/history/{symbol}")
async def history_endpoint(symbol: str):
    return await get_historical_data(symbol.upper())

@app.websocket("/ws/{symbol}")
async def websocket_endpoint(websocket: WebSocket, symbol: str):
    await websocket.accept()
    await simulate_stock_price(symbol.upper(), websocket)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)