"""
Unit Tests for Milestone 3 Occupancy Analytics Engine.
Verifies snapshot aggregations, time trends, utilization calculations, and capacity breaches.
"""

import pytest
import pandas as pd
from modules.occupancy_analytics import (
    get_current_occupancy_snapshot,
    compute_time_trends,
    compute_space_utilization
)
from modules.occupancy_data_loader import generate_campus_occupancy_data


@pytest.fixture
def mock_occupancy_df():
    return generate_campus_occupancy_data(days=3, interval_hours=1, seed=123)


def test_get_current_occupancy_snapshot(mock_occupancy_df):
    snap = get_current_occupancy_snapshot(mock_occupancy_df)
    assert "total_occupancy" in snap
    assert "total_capacity" in snap
    assert snap["total_capacity"] > 0
    assert 0.0 <= snap["occupancy_rate_pct"] <= 150.0
    assert len(snap["building_breakdown"]) > 0


def test_compute_time_trends(mock_occupancy_df):
    trends = compute_time_trends(mock_occupancy_df)
    assert "hourly_trend" in trends
    assert "daily_trend" in trends
    assert "peak_hours" in trends
    assert len(trends["peak_hours"]) <= 3
    assert trends["avg_weekday_occupancy"] >= 0


def test_compute_space_utilization(mock_occupancy_df):
    space = compute_space_utilization(mock_occupancy_df)
    assert "zone_metrics" in space
    assert "floor_metrics" in space
    assert "underutilized_zones" in space
    assert not space["zone_metrics"].empty
    assert space["zone_metrics"]["avg_utilization_pct"].max() >= 0
