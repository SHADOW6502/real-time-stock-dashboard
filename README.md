# 📈 Real-Time Stock Market Dashboard

A full-stack web application designed to visualize real-time stock price fluctuations with low-latency updates. This project demonstrates handling high-throughput data streams, caching strategies, and interactive data visualization.



## 🚀 Features

* **Real-Time Data Streaming:** Built a low-latency backend using FastAPI to stream live market data to the client via WebSockets.
* **Optimized API Performance:** Implemented Redis for caching frequent historical data requests, drastically reducing external API latency and rate-limiting issues.
* **Interactive Visualizations:** Utilized Plotly.js to create dynamic, interactive candlestick charts for technical analysis.
* **Asynchronous Backend:** Fully async Python backend ensuring high concurrency and performance.

## 🛠️ Tech Stack

* **Frontend:** React.js, Plotly.js, Axios, React-Use-WebSocket
* **Backend:** Python, FastAPI, Uvicorn, WebSockets, yfinance
* **Infrastructure / Data:** Redis, Docker

## 📂 Project Structure


stock-dashboard/
├── backend/
│   ├── main.py            # FastAPI application & WebSocket streams
│   └── requirements.txt   # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/    # React components (StockChart)
│   │   └── App.js         # Main application logic
│   └── package.json       # Node dependencies
└── docker-compose.yml     # Redis container configuration

## Output


https://github.com/user-attachments/assets/c2afaa31-4ac2-4078-98a4-545240696dc3

