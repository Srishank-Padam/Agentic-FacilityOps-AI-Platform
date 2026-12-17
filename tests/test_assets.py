"""Unit tests for Asset Management CRUD operations and filters."""
import pytest
from modules.asset_management import (
    get_all_assets, get_asset_by_id, create_asset,
    update_asset, delete_asset, get_asset_stats,
    get_unique_buildings, get_unique_categories
)


def test_get_all_assets():
    df = get_all_assets()
    assert not df.empty
    assert "asset_id" in df.columns
    assert "name" in df.columns
    assert "category" in df.columns
    assert len(df) >= 10


def test_get_asset_by_id():
    asset = get_asset_by_id("HVAC-001")
    assert asset is not None
    assert asset["asset_id"] == "HVAC-001"
    assert asset["category"] == "HVAC"
    assert "Infosys" in asset["building"]


def test_asset_filtering():
    bldg_df = get_all_assets(building="Infosys Tower A")
    assert not bldg_df.empty
    assert (bldg_df["building"] == "Infosys Tower A").all()

    cat_df = get_all_assets(category="HVAC")
    assert not cat_df.empty
    assert (cat_df["category"] == "HVAC").all()


def test_asset_crud_lifecycle():
    test_id = "TEST-ASSET-999"
    # Ensure cleanup first
    delete_asset(test_id)

    # 1. Create
    created = create_asset({
        "asset_id": test_id,
        "name": "Test Centrifugal Chiller",
        "category": "HVAC",
        "building": "Infosys Tower B",
        "floor": "Floor 5",
        "installation_date": "2023-01-01",
        "manufacturer": "TestCorp",
        "operating_status": "Operational",
        "criticality": "High",
        "expected_lifespan_years": 10
    })
    assert created is True

    # 2. Verify
    asset = get_asset_by_id(test_id)
    assert asset is not None
    assert asset["name"] == "Test Centrifugal Chiller"

    # 3. Update
    updated = update_asset(test_id, {
        "name": "Updated Chiller 999",
        "category": "HVAC",
        "building": "Infosys Tower B",
        "floor": "Floor 5",
        "operating_status": "Degraded",
        "criticality": "Critical"
    })
    assert updated is True

    asset_updated = get_asset_by_id(test_id)
    assert asset_updated["name"] == "Updated Chiller 999"
    assert asset_updated["operating_status"] == "Degraded"

    # 4. Delete
    deleted = delete_asset(test_id)
    assert deleted is True
    assert get_asset_by_id(test_id) is None


def test_asset_stats():
    stats = get_asset_stats()
    assert stats["total_assets"] >= 10
    assert stats["operational"] >= 1
    assert "status_distribution" in stats
    assert "category_distribution" in stats
