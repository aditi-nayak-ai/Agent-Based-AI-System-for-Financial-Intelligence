
import math
import statistics
from unittest.mock import MagicMock, patch

import requests

from agents.risk_agent import RiskAgent


def make_yahoo_response(prices):
    """Create a mocked Yahoo Finance response."""
    response = MagicMock()

    response.json.return_value = {
        "chart": {
            "result": [
                {
                    "indicators": {
                        "quote": [
                            {
                                "close": prices,
                            }
                        ]
                    }
                }
            ]
        }
    }

    response.raise_for_status.return_value = None

    return response


def test_historical_volatility_calculates_correctly():
    """Verify annualized volatility using known sample prices."""

    prices = [
        100, 102, 101, 104, 103,
        105, 107, 106, 109, 108,
        110, 112, 111, 114, 113,
        115, 117, 116, 119, 118,
        120, 122, 121, 124, 123,
    ]

    agent = RiskAgent()

    with patch(
        "agents.risk_agent.requests.get",
        return_value=make_yahoo_response(prices),
    ):
        result = agent.get_historical_volatility("AAPL")

    daily_returns = [
        (prices[i] - prices[i - 1]) / prices[i - 1]
        for i in range(1, len(prices))
    ]

    expected_volatility = (
        statistics.stdev(daily_returns) * math.sqrt(252)
    )

    assert result is not None

    assert result["historical_volatility"] == round(
        expected_volatility,
        6,
    )

    assert result["historical_volatility_percent"] == round(
        expected_volatility * 100,
        2,
    )

    assert result["historical_volatility_source"] == "Yahoo Finance"


def test_historical_volatility_returns_none_with_insufficient_data():
    """Less than 21 valid prices should not produce a metric."""

    prices = [
        100, 101, 102, 103, 104,
        105, 106, 107, 108, 109,
    ]

    agent = RiskAgent()

    with patch(
        "agents.risk_agent.requests.get",
        return_value=make_yahoo_response(prices),
    ):
        result = agent.get_historical_volatility("AAPL")

    assert result is None


def test_historical_volatility_handles_request_failure():
    """A Yahoo Finance failure should not crash the agent."""

    agent = RiskAgent()

    with patch(
        "agents.risk_agent.requests.get",
        side_effect=requests.RequestException("Network error"),
    ):
        result = agent.get_historical_volatility("AAPL")

    assert result is None
