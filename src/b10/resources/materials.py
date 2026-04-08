"""Material property database for B-10.

Comprehensive material data for 3D printing technologies.
"""

from __future__ import annotations

from typing import Any

MATERIALS: dict[str, dict[str, Any]] = {
    "PLA": {
        "name": "PLA (Polylactic Acid)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.24,
            "tensile_strength_mpa": 50,
            "flexural_strength_mpa": 80,
            "elongation_at_break_pct": 6,
            "heat_deflection_c": 55,
            "shore_hardness": "80D",
            "water_resistant": False,
            "uv_resistant": False,
            "food_safe": True,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 190, "max": 220},
            "bed_temp_c": {"min": 50, "max": 70},
            "print_speed_mm_s": {"min": 30, "max": 80},
            "min_wall_thickness_mm": 1.2,
            "layer_adhesion": "moderate",
        },
        "best_for": "Prototyping, decorative parts, low-stress components",
        "avoid_for": "Outdoor use, high-temperature environments, structural loads",
    },
    "ABS": {
        "name": "ABS (Acrylonitrile Butadiene Styrene)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.04,
            "tensile_strength_mpa": 40,
            "flexural_strength_mpa": 70,
            "elongation_at_break_pct": 25,
            "heat_deflection_c": 98,
            "shore_hardness": "75D",
            "water_resistant": True,
            "uv_resistant": False,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 230, "max": 260},
            "bed_temp_c": {"min": 95, "max": 110},
            "print_speed_mm_s": {"min": 30, "max": 60},
            "min_wall_thickness_mm": 1.2,
            "layer_adhesion": "strong",
            "enclosure_required": True,
        },
        "best_for": "Functional parts, heat-resistant enclosures, automotive",
        "avoid_for": "Open printers without enclosure, food contact",
    },
    "PETG": {
        "name": "PETG (Polyethylene Terephthalate Glycol)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.27,
            "tensile_strength_mpa": 50,
            "flexural_strength_mpa": 70,
            "elongation_at_break_pct": 23,
            "heat_deflection_c": 70,
            "shore_hardness": "75D",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": True,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 220, "max": 250},
            "bed_temp_c": {"min": 70, "max": 90},
            "print_speed_mm_s": {"min": 30, "max": 60},
            "min_wall_thickness_mm": 1.2,
            "layer_adhesion": "strong",
        },
        "best_for": "Production parts, outdoor use, water bottles, protective covers",
        "avoid_for": "Tight tolerances (slight stringing), snap-fits (too stiff)",
    },
    "ASA": {
        "name": "ASA (Acrylonitrile Styrene Acrylate)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.07,
            "tensile_strength_mpa": 45,
            "flexural_strength_mpa": 72,
            "elongation_at_break_pct": 30,
            "heat_deflection_c": 98,
            "shore_hardness": "76D",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 240, "max": 260},
            "bed_temp_c": {"min": 90, "max": 110},
            "print_speed_mm_s": {"min": 30, "max": 60},
            "min_wall_thickness_mm": 1.2,
            "layer_adhesion": "strong",
            "enclosure_required": True,
        },
        "best_for": "Outdoor parts, automotive, UV-exposed enclosures",
        "avoid_for": "Open printers, food contact",
    },
    "Nylon_PA12": {
        "name": "Nylon PA12 (Polyamide 12)",
        "category": "thermoplastic",
        "technologies": ["FDM", "SLS"],
        "properties": {
            "density_g_cm3": 1.01,
            "tensile_strength_mpa": 48,
            "flexural_strength_mpa": 55,
            "elongation_at_break_pct": 300,
            "heat_deflection_c": 80,
            "shore_hardness": "75D",
            "water_resistant": False,
            "uv_resistant": False,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 240, "max": 270},
            "bed_temp_c": {"min": 60, "max": 80},
            "print_speed_mm_s": {"min": 30, "max": 50},
            "min_wall_thickness_mm": 1.0,
            "layer_adhesion": "very strong",
            "dry_filament": True,
        },
        "best_for": "Living hinges, gears, snap-fits, functional parts",
        "avoid_for": "Humidity-sensitive applications without drying",
    },
    "TPU_95A": {
        "name": "TPU 95A (Thermoplastic Polyurethane)",
        "category": "thermoplastic_elastomer",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.21,
            "tensile_strength_mpa": 30,
            "flexural_strength_mpa": None,
            "elongation_at_break_pct": 580,
            "heat_deflection_c": 60,
            "shore_hardness": "95A",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 215, "max": 235},
            "bed_temp_c": {"min": 40, "max": 60},
            "print_speed_mm_s": {"min": 15, "max": 30},
            "min_wall_thickness_mm": 1.5,
            "layer_adhesion": "very strong",
            "direct_drive_recommended": True,
        },
        "best_for": "Flexible parts, gaskets, phone cases, vibration dampeners",
        "avoid_for": "Rigid structures, precise dimensions, bowden extruders",
    },
    "CF_Nylon": {
        "name": "Carbon Fiber Nylon",
        "category": "composite",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.10,
            "tensile_strength_mpa": 80,
            "flexural_strength_mpa": 110,
            "elongation_at_break_pct": 10,
            "heat_deflection_c": 150,
            "shore_hardness": "80D",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 250, "max": 275},
            "bed_temp_c": {"min": 60, "max": 80},
            "print_speed_mm_s": {"min": 30, "max": 50},
            "min_wall_thickness_mm": 1.0,
            "layer_adhesion": "very strong",
            "hardened_nozzle_required": True,
        },
        "best_for": "High-strength structural parts, tools, jigs, drones",
        "avoid_for": "Flexible parts, standard brass nozzles",
    },
    "PC": {
        "name": "PC (Polycarbonate)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.20,
            "tensile_strength_mpa": 65,
            "flexural_strength_mpa": 93,
            "elongation_at_break_pct": 110,
            "heat_deflection_c": 140,
            "shore_hardness": "85D",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 260, "max": 310},
            "bed_temp_c": {"min": 100, "max": 120},
            "print_speed_mm_s": {"min": 25, "max": 50},
            "min_wall_thickness_mm": 1.2,
            "layer_adhesion": "very strong",
            "enclosure_required": True,
        },
        "best_for": "Transparent parts, high-impact, high-temperature",
        "avoid_for": "Beginner printers, unenclosed printers",
    },
    "PP": {
        "name": "PP (Polypropylene)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 0.90,
            "tensile_strength_mpa": 32,
            "flexural_strength_mpa": 40,
            "elongation_at_break_pct": 150,
            "heat_deflection_c": 100,
            "shore_hardness": "70D",
            "water_resistant": True,
            "uv_resistant": False,
            "food_safe": True,
            "biocompatible": False,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 220, "max": 250},
            "bed_temp_c": {"min": 80, "max": 100},
            "print_speed_mm_s": {"min": 20, "max": 40},
            "min_wall_thickness_mm": 1.5,
            "layer_adhesion": "weak",
            "adhesion_difficult": True,
        },
        "best_for": "Chemical-resistant containers, living hinges, lightweight parts",
        "avoid_for": "First prints, parts needing adhesion, detailed features",
    },
    "PEEK": {
        "name": "PEEK (Polyether Ether Ketone)",
        "category": "thermoplastic",
        "technologies": ["FDM"],
        "properties": {
            "density_g_cm3": 1.30,
            "tensile_strength_mpa": 100,
            "flexural_strength_mpa": 170,
            "elongation_at_break_pct": 50,
            "heat_deflection_c": 250,
            "shore_hardness": "85D",
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": True,
            "biocompatible": True,
        },
        "print_settings": {
            "nozzle_temp_c": {"min": 370, "max": 420},
            "bed_temp_c": {"min": 120, "max": 160},
            "print_speed_mm_s": {"min": 15, "max": 30},
            "min_wall_thickness_mm": 1.0,
            "layer_adhesion": "very strong",
            "high_temp_printer_required": True,
        },
        "best_for": "Medical, aerospace, high-temp, chemical-resistant",
        "avoid_for": "Consumer printers, cost-sensitive projects",
    },
    "Standard_Resin": {
        "name": "Standard Photopolymer Resin",
        "category": "photopolymer",
        "technologies": ["SLA"],
        "properties": {
            "density_g_cm3": 1.12,
            "tensile_strength_mpa": 45,
            "flexural_strength_mpa": 60,
            "elongation_at_break_pct": 10,
            "heat_deflection_c": 60,
            "shore_hardness": "80D",
            "water_resistant": True,
            "uv_resistant": False,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.025, "max": 0.1},
            "exposure_time_s": {"min": 1.5, "max": 3.0},
            "min_wall_thickness_mm": 0.5,
        },
        "best_for": "Detailed prototypes, miniatures, jewelry masters",
        "avoid_for": "Functional parts under stress, outdoor use",
    },
    "Tough_Resin": {
        "name": "Tough / ABS-Like Resin",
        "category": "photopolymer",
        "technologies": ["SLA"],
        "properties": {
            "density_g_cm3": 1.15,
            "tensile_strength_mpa": 55,
            "flexural_strength_mpa": 70,
            "elongation_at_break_pct": 30,
            "heat_deflection_c": 65,
            "shore_hardness": "82D",
            "water_resistant": True,
            "uv_resistant": False,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.025, "max": 0.1},
            "exposure_time_s": {"min": 2.0, "max": 4.0},
            "min_wall_thickness_mm": 0.5,
        },
        "best_for": "Functional prototypes, snap-fits, assemblies",
        "avoid_for": "Large flat parts (warping), outdoor use",
    },
    "Dental_Resin": {
        "name": "Dental / Biocompatible Resin",
        "category": "photopolymer",
        "technologies": ["SLA"],
        "properties": {
            "density_g_cm3": 1.10,
            "tensile_strength_mpa": 50,
            "flexural_strength_mpa": 65,
            "elongation_at_break_pct": 15,
            "heat_deflection_c": 80,
            "shore_hardness": "80D",
            "water_resistant": True,
            "uv_resistant": False,
            "food_safe": True,
            "biocompatible": True,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.025, "max": 0.05},
            "exposure_time_s": {"min": 2.0, "max": 3.5},
            "min_wall_thickness_mm": 0.4,
        },
        "best_for": "Dental models, surgical guides, medical devices",
        "avoid_for": "Non-medical applications (expensive)",
    },
    "Nylon_PA12_SLS": {
        "name": "Nylon PA12 (SLS Powder)",
        "category": "thermoplastic",
        "technologies": ["SLS"],
        "properties": {
            "density_g_cm3": 1.01,
            "tensile_strength_mpa": 48,
            "flexural_strength_mpa": 58,
            "elongation_at_break_pct": 20,
            "heat_deflection_c": 175,
            "shore_hardness": "75D",
            "water_resistant": False,
            "uv_resistant": False,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.06, "max": 0.15},
            "min_wall_thickness_mm": 0.7,
            "self_supporting": True,
        },
        "best_for": "Complex geometry, interlocking parts, batch production",
        "avoid_for": "Smooth surface finish, water-tight without post-processing",
    },
    "Ti6Al4V": {
        "name": "Titanium Ti-6Al-4V",
        "category": "metal",
        "technologies": ["DMLS", "SLM"],
        "properties": {
            "density_g_cm3": 4.43,
            "tensile_strength_mpa": 1050,
            "flexural_strength_mpa": None,
            "elongation_at_break_pct": 14,
            "heat_deflection_c": 600,
            "shore_hardness": None,
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": True,
            "biocompatible": True,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.02, "max": 0.06},
            "min_wall_thickness_mm": 0.4,
            "support_required": True,
            "stress_relief_required": True,
        },
        "best_for": "Aerospace, medical implants, high-performance structural",
        "avoid_for": "Cost-sensitive projects, simple geometries",
    },
    "SS_316L": {
        "name": "Stainless Steel 316L",
        "category": "metal",
        "technologies": ["DMLS", "SLM"],
        "properties": {
            "density_g_cm3": 7.99,
            "tensile_strength_mpa": 630,
            "flexural_strength_mpa": None,
            "elongation_at_break_pct": 40,
            "heat_deflection_c": 800,
            "shore_hardness": None,
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": True,
            "biocompatible": True,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.02, "max": 0.05},
            "min_wall_thickness_mm": 0.4,
            "support_required": True,
        },
        "best_for": "Corrosion-resistant parts, tooling, food/medical",
        "avoid_for": "Cost-sensitive, lightweight applications",
    },
    "AlSi10Mg": {
        "name": "Aluminum AlSi10Mg",
        "category": "metal",
        "technologies": ["DMLS", "SLM"],
        "properties": {
            "density_g_cm3": 2.68,
            "tensile_strength_mpa": 440,
            "flexural_strength_mpa": None,
            "elongation_at_break_pct": 9,
            "heat_deflection_c": 300,
            "shore_hardness": None,
            "water_resistant": True,
            "uv_resistant": True,
            "food_safe": False,
            "biocompatible": False,
        },
        "print_settings": {
            "layer_height_mm": {"min": 0.02, "max": 0.06},
            "min_wall_thickness_mm": 0.5,
            "support_required": True,
        },
        "best_for": "Lightweight structural, automotive, heat exchangers",
        "avoid_for": "Corrosive environments, biocompatible needs",
    },
}


def get_material(name: str) -> dict[str, Any] | None:
    """Get full properties for a material by name."""
    return MATERIALS.get(name)


def list_materials() -> list[dict[str, Any]]:
    """List all materials with basic info."""
    return [
        {
            "id": k,
            "name": v["name"],
            "category": v["category"],
            "technologies": v["technologies"],
            "best_for": v["best_for"],
        }
        for k, v in MATERIALS.items()
    ]


def get_materials_by_technology(technology: str) -> list[dict[str, Any]]:
    """Get materials compatible with a technology."""
    tech = technology.upper()
    return [
        {
            "id": k,
            "name": v["name"],
            "properties": v["properties"],
            "print_settings": v.get("print_settings", {}),
            "best_for": v["best_for"],
        }
        for k, v in MATERIALS.items()
        if tech in v["technologies"]
    ]


def compare_materials(mat1: str, mat2: str) -> dict[str, Any]:
    """Side-by-side comparison of two materials."""
    m1 = MATERIALS.get(mat1)
    m2 = MATERIALS.get(mat2)
    if not m1:
        return {"error": f"Material '{mat1}' not found"}
    if not m2:
        return {"error": f"Material '{mat2}' not found"}
    return {
        "materials": [mat1, mat2],
        mat1: {
            "name": m1["name"],
            "properties": m1["properties"],
            "best_for": m1["best_for"],
        },
        mat2: {
            "name": m2["name"],
            "properties": m2["properties"],
            "best_for": m2["best_for"],
        },
    }
