"""Parquet timestamps consumed by offline backtests."""

import pandas as pd
import pytest

from data_pipeline.parquet_manager import ParquetDataManager, inspect_parquet_file


@pytest.mark.parametrize(
    ("unit", "timezone"),
    [("ns", "UTC"), ("us", "Asia/Shanghai"), ("ms", None), (None, None)],
)
def test_parquet_loads_time_as_unix_seconds(tmp_path, unit, timezone):
    start = 1_704_067_200
    expected = list(range(start, start + 1_000 * 900, 900))
    times = expected
    if unit is not None:
        datetimes = pd.to_datetime(expected, unit="s", utc=True)
        times = datetimes.tz_convert(timezone).as_unit(unit)

    path = tmp_path / "TEST_15m.parquet"
    df = pd.DataFrame(
        {"time": times, "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0, "volume": 1.0}
    )
    df.iloc[::-1].to_parquet(path, index=False)

    manager = ParquetDataManager(path)
    manager.load()

    assert manager.raw_dict["time"].tolist() == [expected]
    assert manager.bar_time.tolist() == [expected[-1]]
    assert inspect_parquet_file(path)["years_h1"] == 0.03
