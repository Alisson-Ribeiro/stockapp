"""
Wrapper do yfinance para ações B3, stocks americanos e criptomoedas.
Símbolos:
  B3:     PETR4.SA, VALE3.SA
  USA:    AAPL, TSLA, MSFT
  Crypto: BTC-USD, ETH-USD
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timezone
from decimal import Decimal


PERIOD_MAP = {
    '1D': ('1d',  '5m'),
    '1S': ('5d',  '15m'),
    '1M': ('1mo', '1h'),
    '6M': ('6mo', '1d'),
    '1A': ('1y',  '1d'),
}


def _display(symbol: str) -> str:
    """Remove sufixos de mercado: PETR4.SA→PETR4, BTC-USD→BTC, AAPL→AAPL."""
    if symbol.endswith('.SA'):
        return symbol[:-3]
    if symbol.endswith('-USD'):
        return symbol[:-4]
    return symbol


def get_quote(symbol: str) -> dict | None:
    """
    Retorna cotação atual de qualquer ativo suportado pelo Yahoo Finance.

    Args:
        symbol: símbolo completo (ex: 'PETR4.SA', 'AAPL', 'BTC-USD')

    Returns:
        dict com price, change_pct, change_abs, volume, high, low, timestamp
        ou None em caso de erro.
    """
    symbol = symbol.upper().strip()
    try:
        ticker = yf.Ticker(symbol)
        info   = ticker.fast_info

        price      = info.last_price
        prev_close = info.previous_close

        if not price or not prev_close:
            return None

        change_abs = price - prev_close
        change_pct = (change_abs / prev_close) * 100

        return {
            'symbol':         symbol,
            'display_symbol': _display(symbol),
            'price':          Decimal(str(round(price, 2))),
            'change_pct':     Decimal(str(round(change_pct, 2))),
            'change_abs':     Decimal(str(round(change_abs, 2))),
            'volume':         int(info.three_month_average_volume or 0),
            'high':           Decimal(str(round(info.day_high or price, 2))),
            'low':            Decimal(str(round(info.day_low  or price, 2))),
            'week_52_high':   Decimal(str(round(info.year_high or price, 2))),
            'week_52_low':    Decimal(str(round(info.year_low  or price, 2))),
            'timestamp':      datetime.now(timezone.utc),
        }
    except Exception:
        return None


def get_ohlcv(symbol: str, period: str = '1M') -> list[dict]:
    """
    Retorna dados OHLCV para o gráfico de candlestick.

    Args:
        symbol: símbolo completo (ex: 'PETR4.SA', 'AAPL', 'BTC-USD')
        period: '1D', '1S', '1M', '6M', '1A'

    Returns:
        Lista de dicts com time (unix timestamp), open, high, low, close, volume.
    """
    symbol = symbol.upper().strip()
    yf_period, interval = PERIOD_MAP.get(period, ('1mo', '1d'))

    try:
        df = yf.download(symbol, period=yf_period, interval=interval,
                         auto_adjust=True, progress=False)

        if df.empty:
            return []

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)

        df = df.dropna()
        result = []

        for idx, row in df.iterrows():
            ts = idx
            if hasattr(ts, 'timestamp'):
                time_val = int(ts.timestamp())
            else:
                time_val = int(pd.Timestamp(ts).timestamp())

            result.append({
                'time':   time_val,
                'open':   round(float(row['Open']),  2),
                'high':   round(float(row['High']),  2),
                'low':    round(float(row['Low']),   2),
                'close':  round(float(row['Close']), 2),
                'volume': int(row['Volume']),
            })

        return result
    except Exception:
        return []


def search_stocks(query: str, all_stocks: list[dict]) -> list[dict]:
    """
    Filtra lista de ações pelo símbolo ou nome (busca case-insensitive).

    Args:
        query: texto digitado pelo usuário
        all_stocks: lista de dicts com 'symbol' e 'name'

    Returns:
        Lista filtrada, máximo 10 resultados.
    """
    query = query.upper().strip()
    if not query:
        return []

    results = [
        s for s in all_stocks
        if query in s['symbol'].upper() or query in s['name'].upper()
    ]
    return results[:10]
