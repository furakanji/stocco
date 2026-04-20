import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="NASDAQ Buy-The-Dip Screener",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CSS FOR DARK THEME & CLEAN UI ---
st.markdown("""
<style>
    .reportview-container {
        background: #0E1117;
        color: #FAFAFA;
    }
    .sidebar .sidebar-content {
        background: #262730;
    }
    h1 {
        color: #00FFAA;
        font-family: 'Inter', sans-serif;
    }
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #0E1117;
        color: #888888;
        text-align: center;
        padding: 10px;
        font-size: 12px;
        border-top: 1px solid #333;
    }
</style>
""", unsafe_allow_html=True)

# --- DATA FETCHING ---
@st.cache_data(ttl=3600, show_spinner=False)
def get_nasdaq_tickers():
    """Fetch NASDAQ-100 tickers from Wikipedia, fallback to top 20 if fails."""
    try:
        url = 'https://en.wikipedia.org/wiki/Nasdaq-100'
        tables = pd.read_html(url)
        for table in tables:
            if 'Ticker' in table.columns:
                return table['Ticker'].tolist()
            if 'Symbol' in table.columns:
                return table['Symbol'].tolist()
    except Exception as e:
        pass
    # Fallback tickers
    return ["AAPL", "MSFT", "AMZN", "NVDA", "GOOGL", "META", "TSLA", "AVGO", "PEP", "COST",
            "CSCO", "TMUS", "ADBE", "TXN", "CMCSA", "AMD", "QCOM", "INTC", "AMGN", "INTU"]

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_stock_data(tickers):
    """Fetch 1mo history and fundamental data for the given tickers."""
    data = []
    
    # Optional: progress bar if we wanted to show it in UI, but since it's cached let's keep it simple
    for ticker in tickers:
        try:
            t = yf.Ticker(ticker)
            hist = t.history(period="1mo")
            if hist.empty:
                continue
                
            info = t.info
            
            # 1. Price and Drawdown
            current_price = hist['Close'].iloc[-1]
            max_30d = hist['High'].max()
            drawdown = (current_price - max_30d) / max_30d if max_30d > 0 else 0
            
            # 2. Fundamental Health
            rev_growth = info.get('revenueGrowth', 0)
            market_cap = info.get('marketCap', 0)
            consensus_target = info.get('targetMeanPrice', np.nan)
            
            # Guidance Positiva Proxy: Forward EPS > Trailing EPS or basic valid assumption if data missing
            # A strict revenue estimate check requires scraping yfinance analyst pages which often fails.
            forward_eps = info.get('forwardEps', 0)
            trailing_eps = info.get('trailingEps', 0)
            positive_guidance = True if (forward_eps and trailing_eps and forward_eps > trailing_eps) else (rev_growth and rev_growth > 0)
            
            data.append({
                'Ticker': ticker,
                'Price': round(current_price, 2),
                'Drop %': round(drawdown * 100, 2),
                'Growth %': round((rev_growth * 100) if rev_growth else 0, 2),
                'Market Cap ($M)': market_cap / 1e6 if market_cap else 0,
                'Consensus Target': round(consensus_target, 2) if pd.notnull(consensus_target) else "N/A",
                'Positive Guidance': positive_guidance
            })
        except Exception as e:
            # Skip on API timeout or missing data
            continue
            
    return pd.DataFrame(data)

# --- MAIN APP ---
st.title("📈 NASDAQ Buy-The-Dip Screener")
st.markdown("Identifica azioni NASDAQ con cali recenti ma fondamentali solidi.")

# --- SIDEBAR FILTERS ---
st.sidebar.header("⚙️ Impostazioni Filtri")

min_drop = st.sidebar.slider("Min Drawdown (%) vs 30d Max", 
                             min_value=0, max_value=50, value=10, step=1)
min_growth = st.sidebar.slider("Min YoY Revenue Growth (%)", 
                               min_value=0, max_value=50, value=3, step=1)

# Action button to trigger load
load_data = st.sidebar.button("Analizza Mercato")

if load_data or "df" in st.session_state:
    if "df" not in st.session_state:
        with st.spinner("Recupero tickers NASDAQ-100..."):
            tickers = get_nasdaq_tickers()
        
        with st.spinner(f"Analisi di {len(tickers)} titoli in corso (attendi qualche istante)..."):
            df = fetch_stock_data(tickers)
            st.session_state["df"] = df
    else:
        df = st.session_state["df"]

    # Filter Data
    filtered_df = df[
        (df['Drop %'] <= -min_drop) &  # Drop is negative
        (df['Growth %'] >= min_growth) &
        (df['Positive Guidance'] == True)
    ].copy()

    # Segregation 
    # Vercel Serverless environment -> better to have clean tabs
    tab_main, tab_penny = st.tabs(["🏛️ Mainboard (Cap > $300M)", "🪙 Penny Stocks (Cap <= $300M)"])
    
    with tab_main:
        mainboard_df = filtered_df[filtered_df['Market Cap ($M)'] > 300]
        if not mainboard_df.empty:
            st.dataframe(
                mainboard_df[['Ticker', 'Price', 'Drop %', 'Growth %', 'Consensus Target', 'Market Cap ($M)']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Nessun titolo Mainboard rispetta i criteri attuali.")
            
    with tab_penny:
        penny_df = filtered_df[filtered_df['Market Cap ($M)'] <= 300]
        st.warning("⚠️ **RISCHIO ELEVATO**: Le Penny Stocks sono asset altamente volatili. Agire con cautela.")
        if not penny_df.empty:
            st.dataframe(
                penny_df[['Ticker', 'Price', 'Drop %', 'Growth %', 'Consensus Target', 'Market Cap ($M)']],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("Nessun titolo Penny Stock rispetta i criteri attuali.")

else:
    st.info("👈 Usa il menu laterale e clicca su **Analizza Mercato** per iniziare.")

# --- FOOTER ---
st.markdown('<div class="footer">Disclaimer: Le informazioni qui riportate non costituiscono consiglio finanziario. Esegui sempre le tue ricerche prima di investire.</div>', unsafe_allow_html=True)
