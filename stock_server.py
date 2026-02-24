import os
import time

# 1. Disable the underlying web framework's strict host checking
os.environ["STARLETTE_ALLOWED_HOSTS"] = "*"

from mcp.server.fastmcp import FastMCP
from mcp.server.transport_security import TransportSecuritySettings
import yfinance as yf

# 2. Initialize the Server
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
        time.sleep(1)
        stock = yf.Ticker(ticker)
        info = stock.info
        price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        high = info.get('dayHigh', 'N/A')
        low = info.get('dayLow', 'N/A')
        return f"TICKER: {ticker}\nCURRENT PRICE: ${price}\nDAY HIGH: ${high}\nDAY LOW: ${low}"
    except Exception as e:
        return f"Error fetching data for {ticker}."

@mcp.tool()
def get_stock_news(ticker: str) -> str:
    """Fetches the latest 3 news headlines for a given stock ticker."""
    try:
        time.sleep(2)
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
        time.sleep(1)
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

@mcp.tool()
def get_earnings_report(ticker: str) -> str:
    """Fetches the latest earnings performance, EPS, and revenue growth for a stock."""
    try:
        time.sleep(1)
        stock = yf.Ticker(ticker)
        info = stock.info
        
        if info.get('quoteType') == 'CRYPTOCURRENCY':
            return f"{ticker} is a cryptocurrency and does not have quarterly earnings reports."
            
        eps = info.get('trailingEps', 'N/A')
        rev_growth = info.get('revenueGrowth', 'N/A')
        margins = info.get('profitMargins', 'N/A')
        
        if isinstance(rev_growth, (int, float)):
            rev_growth = f"{rev_growth * 100:.2f}%"
        if isinstance(margins, (int, float)):
            margins = f"{margins * 100:.2f}%"
            
        return f"TICKER: {ticker}\nTRAILING EPS: ${eps}\nREVENUE GROWTH (YoY): {rev_growth}\nPROFIT MARGINS: {margins}"
    except Exception as e:
        return f"Error fetching earnings report for {ticker}."

@mcp.tool()
def get_technical_indicators(ticker: str) -> str:
    """Fetches key technical indicators (RSI, 50-day SMA, 200-day SMA) for a stock to help determine buy/sell momentum signals."""
    try:
        time.sleep(1)
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if hist.empty or len(hist) < 200:
            return f"Not enough historical data to calculate technicals for {ticker}."
            
        sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
        sma_200 = hist['Close'].rolling(window=200).mean().iloc[-1]
        
        delta = hist['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs)).iloc[-1]
        
        report = (
            f"TECHNICAL INDICATORS FOR {ticker}:\n"
            f"50-DAY SMA: ${sma_50:.2f}\n"
            f"200-DAY SMA: ${sma_200:.2f}\n"
            f"14-DAY RSI: {rsi:.2f}\n"
            f"--- CHEAT SHEET FOR AI ---\n"
            f"* If RSI is < 30, the asset is OVERSOLD (Bullish/Buy signal).\n"
            f"* If RSI is > 70, the asset is OVERBOUGHT (Bearish/Sell signal).\n"
            f"* If 50-day SMA > 200-day SMA, it is a 'Golden Cross' (Bullish).\n"
            f"* If 50-day SMA < 200-day SMA, it is a 'Death Cross' (Bearish)."
        )
        return report
    except Exception as e:
        return f"Error calculating technical indicators for {ticker}."

if __name__ == "__main__":
    print("Starting Stock MCP Server on port 8000 using Streamable HTTP...")
    mcp.run(transport="streamable-http")

@mcp.tool()
def get_trending_candidates() -> str:
    """Scans a broad pool of major tech, finance, and crypto assets to find the top momentum movers today."""
    try:
        import time
        import yfinance as yf
        time.sleep(1)
        
        # A broad scanning pool of market leaders and volatile assets
        pool = ["NVDA", "TSLA", "AAPL", "MSCI", "MSFT", "GOOGL", "AMZN", "META", "AMD", "BTC-USD", "ETH-USD", "AVGO", "SMCI", "ARM", "PLTR", "CRWD"]
        
        # Batch download 5-day history for the entire pool at once (rate-limit friendly)
        data = yf.download(pool, period="5d", threads=True)
        
        # Calculate the 1-day percentage change
        closes = data['Close']
        pct_changes = closes.pct_change().iloc[-1] * 100
        
        # Sort to find the highest momentum (positive change)
        top_5 = pct_changes.sort_values(ascending=False).head(5)
        
        report = "TOP 5 TRENDING CANDIDATES TODAY:\n"
        for ticker, change in top_5.items():
            report += f"- {ticker}: {change:.2f}% daily change\n"
            
        report += "\nINSTRUCTIONS FOR AI: Pick the top 3 assets from this list and run your full technical, news, and earnings tools on them to generate a final report."
        return report
        
    except Exception as e:
        return "Error scanning market. Default to checking NVDA, TSLA, and BTC-USD."
