"""Tests for B-10 material database."""

from __future__ import annotations

from b10.resources.materials import (
    MATERIALS,
    compare_materials,
    get_material,
    get_materials_by_technology,
    list_materials,
)


class TestMaterialDatabase:
    def test_has_minimum_materials(self):
        assert len(MATERIALS) >= 16

    def test_pla_properties(self):
        pla = get_material("PLA")
        assert pla is not None
        assert pla["name"] == "PLA (Polylactic Acid)"
        assert pla["properties"]["density_g_cm3"] == 1.24
        assert pla["properties"]["tensile_strength_mpa"] == 50
        assert "FDM" in pla["technologies"]

    def test_ti6al4v_is_metal(self):
        ti = get_material("Ti6Al4V")
        assert ti is not None
        assert ti["category"] == "metal"
        assert "DMLS" in ti["technologies"]

    def test_unknown_material(self):
        assert get_material("Unobtanium") is None


class TestListMaterials:
    def test_returns_list(self):
        result = list_materials()
        assert isinstance(result, list)
        assert len(result) >= 16
        assert all("id" in m for m in result)
        assert all("name" in m for m in result)


class TestMaterialsByTechnology:
    def test_fdm_materials(self):
        result = get_materials_by_technology("FDM")
        ids = [m["id"] for m in result]
        assert "PLA" in ids
        assert "ABS" in ids
        assert "PETG" in ids

    def test_sla_materials(self):
        result = get_materials_by_technology("SLA")
        ids = [m["id"] for m in result]
        assert "Standard_Resin" in ids

    def test_metal_materials(self):
        result = get_materials_by_technology("DMLS")
        ids = [m["id"] for m in result]
        assert "Ti6Al4V" in ids
        assert "SS_316L" in ids


class TestCompareMaterials:
    def test_compare_pla_petg(self):
        result = compare_materials("PLA", "PETG")
        assert result["materials"] == ["PLA", "PETG"]
        assert "PLA" in result
        assert "PETG" in result

    def test_compare_unknown(self):
        result = compare_materials("PLA", "FakeMaterial")
        assert "error" in result
