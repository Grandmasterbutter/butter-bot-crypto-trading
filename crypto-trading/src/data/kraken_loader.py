import time
from typing import List, Optional

import requests
import pandas as pd


class KrakenDataLoader:
    """Fetch spot OHLC data from Kraken public API.

    For now this is read-only and used for shadow-mode backtests/simulation.
    """

    def __init__(self, base_url: str = "https://api.kraken.com") -> None:
        self.base_url = base_url.rstrip("/")

    def fetch_ohlc(
        self,
        pair: str,
        interval_minutes: int = 60,
        since: Optional[int] = None,
    ) -> pd.DataFrame:
        """Fetch OHLC candles for a spot pair.

        pair: Kraken pair name, e.g. "XBTUSD", "ETHUSD".
        interval_minutes: Kraken interval in minutes (1, 5, 15, 60, 240, etc.).
        since: Optional UNIX timestamp (seconds) to fetch from.
        """
        url = f"{self.base_url}/0/public/OHLC"
        params = {"pair": pair, "interval": interval_minutes}
        if since is not None:
            params["since"] = since

        resp = requests.get(url, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        if data.get("error"):
            raise RuntimeError(f"Kraken API error: {data['error']}")

        result = next(iter(data["result"].values()))  # first value is the list of candles

        cols = [
            "time",
            "open",
            "high",
            "low",
            "close",
            "vwap",
            "volume",
            "count",
        ]
        df = pd.DataFrame(result, columns=cols)
        df["time"] = pd.to_datetime(df["time"], unit="s")
        numeric_cols = ["open", "high", "low", "close", "vwap", "volume"]
        df[numeric_cols] = df[numeric_cols].astype(float)
        df["count"] = df["count"].astype(int)
        df = df.sort_values("time").reset_index(drop=True)
        return df


def main() -> None:
    loader = KrakenDataLoader()
    df = loader.fetch_ohlc("XBTUSD", interval_minutes=60)
    print(df.tail())


if __name__ == "__main__":
    main()
