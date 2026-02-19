from mcp.server.fastmcp import FastMCP
import yfinance as yf

# Initialize the Server
mcp = FastMCP("Stock Server")

@mcp.tool()
def get_stock_data(ticker: str) -> str:
    """Fetches the current stock price and basic info for a given ticker symbol (e.g., AAPL, TSLA)."""
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        
        price = info.get('currentPrice', info.get('regularMarketPrice', 'N/A'))
        high = info.get('dayHigh', 'N/A')
        low = info.get('dayLow', 'N/A')
        
        # Strict formatting to ensure AI consistency
        return f"TICKER: {ticker}\nCURRENT PRICE: ${price}\nDAY HIGH: ${high}\nDAY LOW: ${low}"
    except Exception as e:
        return f"Error fetching data for {ticker}. Check if the ticker is correct."

@mcp.tool()
def get_stock_news(ticker: str) -> str:
    """Fetches the latest 3 news headlines for a given stock ticker."""
    try:
        stock = yf.Ticker(ticker)
        news_items = stock.news[:3] # Get top 3 news
        
        if not news_items:
            return f"No recent news found for {ticker}."
            
        formatted_news = f"LATEST NEWS FOR {ticker}:\n"
        for i, item in enumerate(news_items, 1):
            formatted_news += f"{i}. {item.get('title', 'No Title')} (Link: {item.get('link', '#')})\n"
            
        return formatted_news
    except Exception as e:
        return f"Error fetching news for {ticker}."

if __name__ == "__main__":
    print("Starting Stock MCP Server on port 8000...")
    mcp.run(transport="sse", port=8000)
