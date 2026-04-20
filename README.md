# NASDAQ Buy-The-Dip Screener

Un'applicazione Streamlit robusta pronta per il deploy serverless (Vercel) che analizza i titoli NASDAQ identificando azioni con recenti "Buy-The-Dip" e parametri di bilancio solidi.

## Deploy su Vercel tramite GitHub

1. **Inizializza la Repository Locale**:
   ```bash
   git init
   git add .
   git commit -m "Initial commit - NASDAQ Screener"
   ```

2. **Push su GitHub**:
   - Crea un nuovo repository vuoto sul tuo account GitHub.
   - Collega e fai il push del codice:
   ```bash
   git remote add origin https://github.com/TUO_USERNAME/TUO_REPO.git
   git branch -M main
   git push -u origin main
   ```

3. **Deploy su Vercel**:
   - Accedi a [Vercel](https://vercel.com).
   - Clicca su **Add New** -> **Project**.
   - Importa la repository GitHub appena creata.
   - Il runtime identificherà automaticamente il `vercel.json` configurato per il worker Python (`@vercel/python`) .
   - Clicca **Deploy**.

## Architettura e Filtri
- **Selezione Dati**: NASDAQ-100 (fallback automatico sulle tech megacap in caso di timeout della chiamata parser).
- **The Dip**: Calcolo automatizzato del drawdown sull'ultimo mese.
- **Fundamental Health**: Scarto delle azioni spazzatura valutando `revenueGrowth` e indicatori di fatturato futuri se disponibili.
- **Segmentazione**: Mainboard (>$300M Cap) e Penny Stocks (<$300M Cap).

## Esecuzione in Locale
Assicurati di aver installato Python 3.9+.

```bash
pip install -r requirements.txt
streamlit run app.py
```

*Disclaimer: L'app è a scopo dimostrativo e informativo.*
