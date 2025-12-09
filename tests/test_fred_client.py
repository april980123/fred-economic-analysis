"""
Unit tests for FREDClient.
"""
import pytest
from unittest.mock import Mock, patch
import pandas as pd
from datetime import datetime
from src.data.fred_client import FREDClient


class TestFREDClient:
    """Test cases for FREDClient class."""

    @pytest.fixture
    def mock_fred_api(self):
        """Create a mock FRED API."""
        with patch('src.data.fred_client.Fred') as mock:
            yield mock

    @pytest.fixture
    def client(self, mock_fred_api):
        """Create a FREDClient instance with mocked API."""
        return FREDClient(api_key="test_key")

    def test_client_initialization(self, client):
        """Test that client initializes properly."""
        assert client is not None
        assert client.api_key == "test_key"
        assert client.cache is not None

    def test_get_series_success(self, client, mock_fred_api):
        """Test successful series retrieval."""
        # Mock data
        mock_data = pd.Series(
            [5.0, 5.1, 5.2],
            index=pd.date_range("2023-01-01", periods=3, freq="M")
        )
        client.fred.get_series = Mock(return_value=mock_data)

        # Call method
        result = client.get_series("UNRATE", use_cache=False)

        # Assertions
        assert len(result) == 3
        assert result.iloc[0] == 5.0
        client.fred.get_series.assert_called_once()

    def test_get_series_with_cache(self, client):
        """Test that caching works properly."""
        # First call - should hit API
        mock_data = pd.Series([5.0, 5.1], index=pd.date_range("2023-01-01", periods=2, freq="M"))
        client.fred.get_series = Mock(return_value=mock_data)

        result1 = client.get_series("UNRATE", start_date="2023-01-01", use_cache=True)

        # Second call - should use cache
        result2 = client.get_series("UNRATE", start_date="2023-01-01", use_cache=True)

        # API should only be called once
        assert client.fred.get_series.call_count == 1
        pd.testing.assert_series_equal(result1, result2)

    def test_get_series_invalid_series(self, client):
        """Test handling of invalid series ID."""
        client.fred.get_series = Mock(side_effect=Exception("Invalid series"))

        with pytest.raises(ConnectionError):
            client.get_series("INVALID_SERIES")

    def test_clear_cache(self, client):
        """Test cache clearing."""
        # Add something to cache
        mock_data = pd.Series([5.0], index=pd.date_range("2023-01-01", periods=1))
        client.fred.get_series = Mock(return_value=mock_data)
        client.get_series("UNRATE", use_cache=True)

        # Clear cache
        client.clear_cache()

        # Check cache is empty
        assert len(client.cache) == 0

    def test_get_cache_stats(self, client):
        """Test cache statistics retrieval."""
        stats = client.get_cache_stats()

        assert "size" in stats
        assert "items" in stats
        assert "location" in stats
