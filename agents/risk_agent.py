import os
import logging
import math
import statistics
import requests
import time

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime


logger = logging.getLogger(__name__)


class RiskAgent:
    # Retry configuration
    MAX_429_RETRIES = 3
    MAX_RETRY_WAIT_SECONDS = 60

    US_SYMBOLS = {
        "TESLA": "TSLA",
        "TSLA": "TSLA",
        "APPLE": "AAPL",
        "AAPL": "AAPL",
        "NVIDIA": "NVDA",
        "NVDA": "NVDA",
        "GOOGLE": "GOOGL",
        "GOOGL": "GOOGL",
        "ALPHABET": "GOOGL",
        "MICROSOFT": "MSFT",
        "MSFT": "MSFT",
        "AMAZON": "AMZN",
        "AMZN": "AMZN",
        "META": "META",
        "FACEBOOK": "META",
        "NETFLIX": "NFLX",
        "NFLX": "NFLX",
        "BITCOIN": "BTC",
        "BTC": "BTC",
    }

    INDIA_SYMBOLS = {
        "TCS": "TCS.NS",
        "TATA CONSULTANCY": "TCS.NS",
        "INFOSYS": "INFY.NS",
        "INFY": "INFY.NS",
        "WIPRO": "WIPRO.NS",
        "RELIANCE": "RELIANCE.NS",
        "HDFC": "HDFCBANK.NS",
        "HDFCBANK": "HDFCBANK.NS",
        "ICICI": "ICICIBANK.NS",
        "ICICIBANK": "ICICIBANK.NS",
        "HCL": "HCLTECH.NS",
        "HCLTECH": "HCLTECH.NS",
        "ZOMATO": "ZOMATO.NS",
        "PAYTM": "PAYTM.NS",
        "BAJAJ": "BAJAJFINSV.NS",
        "ADANI": "ADANIENT.NS",
        "TATA MOTORS": "TATAMOTORS.NS",
        "TATAMOTORS": "TATAMOTORS.NS",
        "TATA STEEL": "TATASTEEL.NS",
        "SBI": "SBIN.NS",
        "STATE BANK": "SBIN.NS",
        "AXIS BANK": "AXISBANK.NS",
        "AXISBANK": "AXISBANK.NS",
        "KOTAK": "KOTAKBANK.NS",
        "ONGC": "ONGC.NS",
        "MARUTI": "MARUTI.NS",
        "SUNPHARMA": "SUNPHARMA.NS",
        "SUN PHARMA": "SUNPHARMA.NS",
        "TECH MAHINDRA": "TECHM.NS",
        "TECHM": "TECHM.NS",
        "NIFTY": "^NSEI",
        "SENSEX": "^BSESN",
    }

    def __init__(self):
        self.api_key = os.getenv("ALPHAVANTAGE_API_KEY")
        self.alpha_url = "https://www.alphavantage.co/query"
        self.name = "RiskAgent"

    # ---------------------------------------------------------
    # HTTP RETRY HANDLING
    # ---------------------------------------------------------

    def _retry_after_seconds(self, value: str | None) -> float | None:
        """Parse Retry-After as seconds or an HTTP date."""
        if not value:
            return None

        try:
            return max(0.0, float(value))
        except ValueError:
            pass

        try:
            retry_date = parsedate_to_datetime(value)

            if retry_date.tzinfo is None:
                retry_date = retry_date.replace(tzinfo=timezone.utc)

            now = datetime.now(timezone.utc)

            return max(0.0, (retry_date - now).total_seconds())

        except (TypeError, ValueError, OverflowError):
            return None

    def _request_with_retry(self, url: str, **kwargs):
        """
        Retry HTTP 429 responses up to three times.
        Honors Retry-After when present; otherwise uses
        exponential backoff of 1, 2, and 4 seconds.
        """
        for attempt in range(self.MAX_429_RETRIES + 1):
            response = requests.get(url, **kwargs)

            if response.status_code != 429:
                response.raise_for_status()
                return response

            if attempt == self.MAX_429_RETRIES:
                logger.error(
                    "Provider returned HTTP 429 after %d retries. URL: %s",
                    self.MAX_429_RETRIES,
                    url,
                )
                response.raise_for_status()

            retry_after = self._retry_after_seconds(
                response.headers.get("Retry-After")
            )

            if retry_after is not None:
                if retry_after > self.MAX_RETRY_WAIT_SECONDS:
                    logger.warning(
                        "Provider requested %.1f seconds before retry, "
                        "exceeding the configured maximum. Stopping retries.",
                        retry_after,
                    )
                    response.raise_for_status()

                delay = retry_after
            else:
                delay = min(2 ** attempt, self.MAX_RETRY_WAIT_SECONDS)

            logger.warning(
                "HTTP 429 received. Retry %d/%d after %.1f seconds.",
                attempt + 1,
                self.MAX_429_RETRIES,
                delay,
            )

            response.close()
            time.sleep(delay)

        raise RuntimeError("HTTP retry loop ended unexpectedly")

    # ---------------------------------------------------------
    # SYMBOL EXTRACTION
    # ---------------------------------------------------------

    def extract_symbol(self, query: str):
        """Identify a supported company or ticker."""
        q = query.upper().strip()

        for key in sorted(self.US_SYMBOLS, key=len, reverse=True):
            if key in q:
                return self.US_SYMBOLS[key], "US"

        for key in sorted(self.INDIA_SYMBOLS, key=len, reverse=True):
            if key in q:
                return self.INDIA_SYMBOLS[key], "IN"

        return None, None

    # ---------------------------------------------------------
    # US MARKET DATA
    # ---------------------------------------------------------

    def get_us_data(self, symbol: str) -> dict | None:
        """Fetch US market data using Alpha Vantage, then Yahoo fallback."""

        if symbol == "BTC":
            data = self._alpha_data(symbol)

            if data:
                data = dict(data)
                data["data_source"] = "Yahoo Finance"
                return data

            return None

        data = self._alpha_data(symbol)

        if data:
            data = dict(data)
            data["data_source"] = "AlphaVantage"
            return data

        data = self.get_india_data(symbol)

        if data:
            logger.info("RiskAgent used Yahoo fallback for %s", symbol)

            data = dict(data)
            data["fallback"] = True
            data["data_source"] = "Yahoo Finance"

            return data

        return None

    def _alpha_data(self, symbol: str) -> dict | None:
        """Fetch the latest quote from Alpha Vantage."""

        try:
            if symbol == "BTC":
                data = self.get_india_data("BTC-USD")

                if data:
                    data = dict(data)
                    data["data_source"] = "Yahoo Finance"

                return data

            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": symbol,
                "apikey": self.api_key,
            }

            response = self._request_with_retry(
                self.alpha_url,
                params=params,
                timeout=10,
            )

            payload = response.json()

            # Alpha Vantage can return HTTP 200 with a rate-limit message.
            message = str(
                payload.get("Note")
                or payload.get("Information")
                or ""
            )

            if (
                "rate limit" in message.lower()
                or "call frequency" in message.lower()
            ):
                logger.warning(
                    "Alpha Vantage rate limit message for %s: %s",
                    symbol,
                    message,
                )
                return None

            quote = payload.get("Global Quote", {})

            if not quote or "05. price" not in quote:
                logger.warning(
                    "Alpha Vantage returned an empty quote for %s",
                    symbol,
                )
                return None

            price = float(quote["05. price"])
            change_text = quote.get("10. change percent", "0%")
            change_percent = float(change_text.replace("%", ""))

            if not math.isfinite(price) or price <= 0:
                return None

            if not math.isfinite(change_percent):
                return None

            return {
                "price": round(price, 2),
                "change_percent": round(change_percent, 2),
                "data_source": "AlphaVantage",
            }

        except Exception as exc:
            logger.error(
                "RiskAgent Alpha Vantage fetch failed for %s: %s",
                symbol,
                exc,
            )
            return None

    # ---------------------------------------------------------
    # YAHOO FINANCE QUOTE DATA
    # ---------------------------------------------------------

    def get_india_data(self, symbol: str) -> dict | None:
        """
        Fetch the latest quote from Yahoo Finance.
        The original method name is retained for compatibility.
        """

        try:
            url = (
                "https://query1.finance.yahoo.com/v8/finance/chart/"
                f"{symbol}?interval=1d&range=1d"
            )

            headers = {"User-Agent": "Mozilla/5.0"}

            response = self._request_with_retry(
                url,
                headers=headers,
                timeout=10,
            )

            chart = response.json().get("chart", {})
            results = chart.get("result")

            if not results:
                logger.warning(
                    "Yahoo Finance returned no quote for %s",
                    symbol,
                )
                return None

            meta = results[0].get("meta", {})
            price = meta.get("regularMarketPrice")

            previous_close = (
                meta.get("previousClose")
                or meta.get("chartPreviousClose")
            )

            if price is None or previous_close is None:
                return None

            price = float(price)
            previous_close = float(previous_close)

            if (
                not math.isfinite(price)
                or not math.isfinite(previous_close)
                or price <= 0
                or previous_close <= 0
            ):
                return None

            change_percent = (
                (price - previous_close) / previous_close * 100
            )

            return {
                "price": round(price, 2),
                "change_percent": round(change_percent, 2),
                "data_source": "Yahoo Finance",
            }

        except Exception as exc:
            logger.error(
                "RiskAgent Yahoo Finance quote fetch failed for %s: %s",
                symbol,
                exc,
            )
            return None

    # ---------------------------------------------------------
    # HISTORICAL VOLATILITY
    # ---------------------------------------------------------

    def get_historical_volatility(self, symbol: str) -> dict | None:
        """
        Calculate annualized historical volatility using daily
        closing prices from approximately the last 3 months.
        Requires at least 21 valid closing prices.
        """

        try:
            yahoo_symbol = "BTC-USD" if symbol == "BTC" else symbol

            url = (
                "https://query1.finance.yahoo.com/v8/finance/chart/"
                f"{yahoo_symbol}?interval=1d&range=3mo"
            )

            headers = {"User-Agent": "Mozilla/5.0"}

            response = self._request_with_retry(
                url,
                headers=headers,
                timeout=15,
            )

            chart = response.json().get("chart", {})
            results = chart.get("result")

            if not results:
                logger.warning(
                    "Yahoo Finance returned no history for %s",
                    yahoo_symbol,
                )
                return None

            indicators = results[0].get("indicators", {})
            quote_data = indicators.get("quote", [])

            if not quote_data:
                return None

            closes = quote_data[0].get("close", [])
            prices = []

            for price in closes:
                if price is None:
                    continue

                try:
                    price = float(price)
                except (TypeError, ValueError):
                    continue

                if math.isfinite(price) and price > 0:
                    prices.append(price)

            if len(prices) < 21:
                logger.warning(
                    "Insufficient historical prices for %s: %d",
                    yahoo_symbol,
                    len(prices),
                )
                return None

            daily_returns = []

            for index in range(1, len(prices)):
                previous_price = prices[index - 1]
                current_price = prices[index]

                daily_return = (
                    current_price - previous_price
                ) / previous_price

                daily_returns.append(daily_return)

            if len(daily_returns) < 2:
                return None

            daily_volatility = statistics.stdev(daily_returns)
            annualized_volatility = (
                daily_volatility * math.sqrt(252)
            )

            if not math.isfinite(annualized_volatility):
                return None

            return {
                "historical_volatility": round(
                    annualized_volatility,
                    6,
                ),
                "historical_volatility_percent": round(
                    annualized_volatility * 100,
                    2,
                ),
                "historical_volatility_source": "Yahoo Finance",
            }

        except Exception as exc:
            logger.error(
                "RiskAgent historical volatility fetch failed "
                "for %s: %s",
                symbol,
                exc,
            )
            return None

    # ---------------------------------------------------------
    # RISK SCORING
    # ---------------------------------------------------------

    def calculate_risk(self, change_percent: float) -> float:
        """Calculate a rule-based score from absolute daily change."""

        abs_change = abs(change_percent)

        if abs_change < 1:
            return 0.20
        elif abs_change < 2:
            return 0.35
        elif abs_change < 4:
            return 0.55
        elif abs_change < 6:
            return 0.72
        else:
            return 0.88

    def interpret_risk(self, score: float) -> str:
        """Describe the daily price-movement risk score."""

        if score < 0.3:
            return "Low daily price movement"
        elif score < 0.7:
            return "Moderate daily price movement"
        else:
            return "High daily price movement"

    # ---------------------------------------------------------
    # MAIN AGENT EXECUTION
    # ---------------------------------------------------------

    def run(self, query: str) -> dict:
        """Run the market quote and risk analysis."""

        symbol, market = self.extract_symbol(query)

        if not symbol:
            return {
                "status": "skipped",
                "reason": "No valid stock symbol identified",
            }

        if market == "IN":
            data = self.get_india_data(symbol)
        else:
            data = self.get_us_data(symbol)

        if not data:
            return {
                "status": "skipped",
                "reason": f"Could not fetch market data for {symbol}",
            }

        change = data.get("change_percent", 0)
        risk_score = self.calculate_risk(change)

        # Historical volatility is calculated independently
        # from the daily price-movement risk score.
        historical = (
            self.get_historical_volatility(symbol) or {}
        )

        return {
            "instrument": symbol,
            "market": (
                "NSE/BSE (India)"
                if market == "IN"
                else "NASDAQ/NYSE (US)"
            ),
            "price": data["price"],
            "currency": "INR" if market == "IN" else "USD $",
            "change_percent": round(change, 2),
            "risk_score": risk_score,
            "volatility": (
                "High"
                if risk_score > 0.65
                else "Medium"
                if risk_score >= 0.35
                else "Low"
            ),
            "assessment": self.interpret_risk(risk_score),
            "risk_score_basis": "absolute_daily_price_change",
            "historical_volatility": historical.get(
                "historical_volatility"
            ),
            "historical_volatility_percent": historical.get(
                "historical_volatility_percent"
            ),
            "historical_volatility_source": historical.get(
                "historical_volatility_source"
            ),
            "data_source": data.get("data_source", "Unknown"),
        }
