"""
FRED API client with caching and error handling.
"""
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import pandas as pd
from fredapi import Fred
from diskcache import Cache
import config

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FREDClient:
    """
    Wrapper for FRED API with intelligent caching and error handling.

    Features:
    - Automatic caching of API responses to disk
    - Configurable cache expiration
    - Robust error handling
    - Rate limiting awareness
    - Data validation
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize FRED client.

        Args:
            api_key: FRED API key. If None, uses config.FRED_API_KEY
        """
        self.api_key = api_key or config.FRED_API_KEY
        self.fred = Fred(api_key=self.api_key)

        # Initialize disk cache
        self.cache = Cache(
            str(config.CACHE_DIR),
            size_limit=config.CACHE_SIZE_LIMIT
        )

        logger.info(f"FRED client initialized with cache at {config.CACHE_DIR}")

    def get_series(
        self,
        series_id: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True,
        force_refresh: bool = False
    ) -> pd.Series:
        """
        Fetch a FRED series with caching.

        Args:
            series_id: FRED series ID (e.g., 'UNRATE', 'CPIAUCSL')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            use_cache: Whether to use cached data if available
            force_refresh: Force refresh from API even if cached

        Returns:
            pandas Series with the data

        Raises:
            ValueError: If series_id is invalid
            ConnectionError: If API request fails
        """
        # Use default dates if not specified
        start_date = start_date or config.DEFAULT_START_DATE
        end_date = end_date or config.DEFAULT_END_DATE

        # Create cache key
        cache_key = f"{series_id}_{start_date}_{end_date}"

        # Check cache first (unless force refresh)
        if use_cache and not force_refresh:
            cached_data = self._get_from_cache(cache_key)
            if cached_data is not None:
                logger.info(f"Retrieved {series_id} from cache")
                return cached_data

        # Fetch from API
        try:
            logger.info(f"Fetching {series_id} from FRED API...")
            data = self.fred.get_series(
                series_id,
                observation_start=start_date,
                observation_end=end_date
            )

            # Validate data
            if data is None or len(data) == 0:
                raise ValueError(f"No data returned for series {series_id}")

            # Cache the result
            if use_cache:
                self._save_to_cache(cache_key, data)

            logger.info(f"Successfully fetched {len(data)} observations for {series_id}")
            return data

        except Exception as e:
            logger.error(f"Error fetching series {series_id}: {str(e)}")
            raise ConnectionError(f"Failed to fetch {series_id}: {str(e)}")

    def get_series_info(self, series_id: str) -> Dict[str, Any]:
        """
        Get metadata about a FRED series.

        Args:
            series_id: FRED series ID

        Returns:
            Dictionary with series metadata (title, units, frequency, etc.)
        """
        try:
            info = self.fred.get_series_info(series_id)
            return info.to_dict()
        except Exception as e:
            logger.error(f"Error fetching info for {series_id}: {str(e)}")
            return {}

    def get_multiple_series(
        self,
        series_ids: list[str],
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Fetch multiple FRED series and return as DataFrame.

        Args:
            series_ids: List of FRED series IDs
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            use_cache: Whether to use cached data if available

        Returns:
            DataFrame with series as columns
        """
        data = {}

        for series_id in series_ids:
            try:
                series = self.get_series(
                    series_id,
                    start_date=start_date,
                    end_date=end_date,
                    use_cache=use_cache
                )
                data[series_id] = series
            except Exception as e:
                logger.warning(f"Skipping {series_id} due to error: {str(e)}")
                continue

        if not data:
            raise ValueError("No series data could be retrieved")

        df = pd.DataFrame(data)
        logger.info(f"Retrieved {len(data)} series with {len(df)} observations")
        return df

    def _get_from_cache(self, key: str) -> Optional[pd.Series]:
        """Get data from cache if not expired."""
        try:
            cached = self.cache.get(key)
            if cached is None:
                return None

            data, timestamp = cached

            # Check if cache is expired
            expiry_date = timestamp + timedelta(days=config.CACHE_EXPIRY_DAYS)
            if datetime.now() > expiry_date:
                logger.info(f"Cache expired for {key}")
                return None

            return data
        except Exception as e:
            logger.warning(f"Error reading from cache: {str(e)}")
            return None

    def _save_to_cache(self, key: str, data: pd.Series) -> None:
        """Save data to cache with timestamp."""
        try:
            self.cache.set(key, (data, datetime.now()))
            logger.debug(f"Saved {key} to cache")
        except Exception as e:
            logger.warning(f"Error saving to cache: {str(e)}")

    def clear_cache(self) -> None:
        """Clear all cached data."""
        self.cache.clear()
        logger.info("Cache cleared")

    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "size": self.cache.volume(),
            "items": len(self.cache),
            "location": str(config.CACHE_DIR)
        }

    def __repr__(self) -> str:
        return f"FREDClient(cache_items={len(self.cache)})"
