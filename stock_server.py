import os
import time

# 1. Disable the underlying web framework's strict host checking
os.environ["STARLETTE_ALLOWED_HOSTS"] = "*"

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
import yfinance as yf

# 2. Initialize the Server and explicitly disable the DNS rebinding blocker
mcp = FastMCP(
    "Stock Server", 
    port=8000,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False
    )
)

@mcp.tool()
def get_stock_data(ticker: str) -> str:
    """Fetches the current stock price and basic info for a given ticker symbol."""
    try:
        time.sleep(1) # Breathe to avoid Yahoo rate limits
        stock = yf.Ticker(ticker)
        info = stock.info
        
        price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        high = info.get('dayHigh', 'N/A')
        low = info.get('dayLow', 'N/A')
        
        return f"TICKER: {ticker}\nCURRENT PRICE: ${price}\nDAY HIGH: ${high}\nDAY LOW: ${low}"
    except Exception as e:
        return f"Error fetching data for {ticker}. Check if the ticker is correct."

@mcp.tool()
def get_stock_news(ticker: str) -> str:
    """Fetches the latest 3 news headlines for a given stock ticker."""
    try:
        time.sleep(2) # Breathe harder for news, Yahoo is stricter here
        stock = yf.Ticker(ticker)
        news_items = stock.news[:3]
        
        if not news_items:
            return f"No recent news found for {ticker}."
            
        formatted_news = f"LATEST NEWS FOR {ticker}:\n"
        for i, item in enumerate(news_items, 1):
            title = item.get('title') or item.get('content', {}).get('title', 'No Title')
            
            link = item.get('link') or item.get('url') 
            if not link and 'content' in item:
                link = item['content'].get('clickThroughUrl', {}).get('url', '#')
            if not link:
                link = '#'
                
            formatted_news += f"{i}. {title} (Link: {link})\n"
            
        return formatted_news
    except Exception as e:
        return f"Error fetching news for {ticker}."

@mcp.tool()
def get_stock_trend(ticker: str) -> str:
    """Fetches the 3-month historical trend and percentage change."""
    try:
        time.sleep(1) # Breathe to avoid Yahoo rate limits
        stock = yf.Ticker(ticker)
        hist = stock.history(period="3mo")
        if hist.empty:
            return f"Could not find historical data for {ticker}."
        
        start_price = hist['Close'].iloc[0]
        end_price = hist['Close'].iloc[-1]
        percent_change = ((end_price - start_price) / start_price) * 100
        
        trend = "UP" if percent_change > 0 else "DOWN"
        
        return f"TICKER: {ticker}\n3-MONTH START PRICE: ${start_price:.2f}\nCURRENT PRICE: ${end_price:.2f}\nTREND: {trend}\nCHANGE: {percent_change:.2f}%"
    except Exception as e:
        return f"Error fetching trend data for {ticker}."

if __name__ == "__main__":
    print("Starting Stock MCP Server on port 8000 using Streamable HTTP...")
    mcp.run(transport="streamable-http")
