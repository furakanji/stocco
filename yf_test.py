import yfinance as yf
t = yf.Ticker("AAPL")
print("Info keys:", list(t.info.keys())[:20])
print("revenueGrowth:", t.info.get("revenueGrowth"))
print("targetMeanPrice:", t.info.get("targetMeanPrice"))
