"""Comprehensive printability validator for B-10.

Orchestrates all validation checks into a single tool that produces
a structured pass/fail report with recommendations.
"""

from __future__ import annotations

from typing import Any

from b10.core import get_part
from b10.validation.mesh_check import check_watertight, check_manifold, check_normals, get_mesh_stats
from b10.validation.wall_thickness import check_wall_thickness, TECH_MIN_WALL
from b10.validation.overhang import check_overhangs, estimate_support_volume
from b10.validation.build_volume import check_build_volume


# ---------------------------------------------------------------------------
# Technology-specific defaults
# ---------------------------------------------------------------------------

TECH_DEFAULTS: dict[str, dict[str, Any]] = {
    "FDM": {
        "min_wall": 1.2,
        "min_feature": 1.0,
        "max_overhang": 45.0,
        "layer_height_range": (0.08, 0.32),
    },
    "SLA": {
        "min_wall": 0.5,
        "min_feature": 0.3,
        "max_overhang": 30.0,
        "layer_height_range": (0.025, 0.1),
    },
    "SLS": {
        "min_wall": 0.7,
        "min_feature": 0.5,
        "max_overhang": 90.0,  # self-supporting
        "layer_height_range": (0.06, 0.15),
    },
    "DMLS": {
        "min_wall": 0.4,
        "min_feature": 0.2,
        "max_overhang": 45.0,
        "layer_height_range": (0.02, 0.06),
    },
    "SLM": {
        "min_wall": 0.4,
        "min_feature": 0.2,
        "max_overhang": 45.0,
        "layer_height_range": (0.02, 0.06),
    },
    "MJF": {
        "min_wall": 0.5,
        "min_feature": 0.5,
        "max_overhang": 90.0,  # self-supporting
        "layer_height_range": (0.08, 0.08),
    },
}


def validate_printability(
    part_id: str,
    technology: str = "FDM",
    printer: str | None = None,
    min_wall: float | None = None,
) -> dict[str, Any]:
    """Run comprehensive printability validation on a part.

    Checks performed:
    1. Watertight mesh
    2. Manifold geometry
    3. Consistent normals
    4. Wall thickness >= minimum for technology
    5. Overhang analysis
    6. Build volume (if printer specified)

    Args:
        part_id: Part to validate.
        technology: "FDM", "SLA", "SLS", "DMLS", "SLM", "MJF".
        printer: Printer profile name (optional).
        min_wall: Override minimum wall thickness in mm.

    Returns:
        Dict with overall_pass, checks, warnings, errors, recommendations.
    """
    tech = technology.upper()
    defaults = TECH_DEFAULTS.get(tech, TECH_DEFAULTS["FDM"])
    wall_min = min_wall if min_wall is not None else defaults["min_wall"]
    max_overhang = defaults["max_overhang"]

    checks = []
    warnings = []
    errors = []
    recommendations = []

    # 1. Watertight
    wt = check_watertight(part_id)
    wt_pass = wt["is_watertight"]
    checks.append({"name": "watertight", "pass": wt_pass, "detail": wt})
    if not wt_pass:
        errors.append("Mesh is not watertight — will cause slicing errors.")
        recommendations.append("Run repair_mesh() to fix holes.")

    # 2. Manifold
    mf = check_manifold(part_id)
    mf_pass = mf["is_manifold"]
    checks.append({"name": "manifold", "pass": mf_pass, "detail": mf})
    if not mf_pass:
        errors.append("Mesh is not manifold — non-manifold geometry detected.")
        recommendations.append("Run repair_mesh() to fix geometry.")

    # 3. Normals
    nr = check_normals(part_id)
    nr_pass = nr["is_consistent"]
    checks.append({"name": "normals", "pass": nr_pass, "detail": nr})
    if not nr_pass:
        warnings.append("Face normals are inconsistent.")
        recommendations.append("Run fix_normals() to correct winding order.")

    # 4. Wall thickness
    wl = check_wall_thickness(part_id, min_thickness=wall_min, technology=tech, sample_points=200)
    wl_pass = wl["pass"]
    checks.append({"name": "wall_thickness", "pass": wl_pass, "detail": wl})
    if not wl_pass:
        warnings.append(
            f"Wall thickness below {wall_min}mm in {wl['violation_count']} areas "
            f"(minimum found: {wl['min_found_mm']}mm)."
        )
        recommendations.append(f"Increase wall thickness to at least {wall_min}mm for {tech}.")

    # 5. Overhangs
    oh = check_overhangs(part_id, max_angle=max_overhang)
    oh_pass = not oh["needs_supports"]
    checks.append({"name": "overhangs", "pass": oh_pass, "detail": oh})
    if not oh_pass and tech not in ("SLS", "MJF"):
        warnings.append(
            f"{oh['overhang_percentage']}% of surface is overhang (>{max_overhang}°)."
        )
        recommendations.append(
            "Add supports in slicer, or reorient the part to reduce overhangs."
        )

    # 6. Build volume (if printer specified)
    bv_pass = True
    if printer:
        try:
            bv = check_build_volume(part_id, printer_profile=printer)
            bv_pass = bv["fits"]
            checks.append({"name": "build_volume", "pass": bv_pass, "detail": bv})
            if not bv_pass:
                errors.append(f"Part does not fit in {bv['printer']} build volume.")
                recommendations.append(
                    "Scale down the part or split it into multiple pieces."
                )
        except ValueError as e:
            warnings.append(f"Build volume check skipped: {e}")

    overall_pass = all(c["pass"] for c in checks)

    return {
        "part_id": part_id,
        "technology": tech,
        "printer": printer,
        "overall_pass": overall_pass,
        "check_count": len(checks),
        "passed_count": sum(1 for c in checks if c["pass"]),
        "failed_count": sum(1 for c in checks if not c["pass"]),
        "checks": checks,
        "errors": errors,
        "warnings": warnings,
        "recommendations": recommendations,
    }


def get_print_report(
    part_id: str,
    technology: str = "FDM",
) -> dict[str, Any]:
    """Generate a detailed printability report.

    Includes mesh stats, all validation results, and technology info.

    Args:
        part_id: Part to report on.
        technology: Printing technology.

    Returns:
        Comprehensive printability report dict.
    """
    tech = technology.upper()
    defaults = TECH_DEFAULTS.get(tech, TECH_DEFAULTS["FDM"])

    stats = get_mesh_stats(part_id)
    validation = validate_printability(part_id, technology=tech)
    support = estimate_support_volume(part_id)

    return {
        "part_id": part_id,
        "technology": tech,
        "technology_defaults": defaults,
        "mesh_stats": stats,
        "validation": validation,
        "support_estimate": support,
    }
