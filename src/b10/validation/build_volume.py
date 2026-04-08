"""Build volume checks against printer profiles.

Verifies a part fits within a printer's build volume and suggests
scaling or splitting for oversized parts.
"""

from __future__ import annotations

from typing import Any

from b10.core import get_bbox_dict, get_part


# ---------------------------------------------------------------------------
# Built-in printer profiles
# ---------------------------------------------------------------------------

PRINTER_PROFILES: dict[str, dict[str, Any]] = {
    "ender3": {
        "name": "Creality Ender 3",
        "build_x": 220, "build_y": 220, "build_z": 250,
        "technology": "FDM",
    },
    "prusa_mk4": {
        "name": "Prusa MK4",
        "build_x": 250, "build_y": 210, "build_z": 220,
        "technology": "FDM",
    },
    "bambu_x1c": {
        "name": "Bambu Lab X1C",
        "build_x": 256, "build_y": 256, "build_z": 256,
        "technology": "FDM",
    },
    "bambu_a1": {
        "name": "Bambu Lab A1",
        "build_x": 256, "build_y": 256, "build_z": 256,
        "technology": "FDM",
    },
    "bambu_p1s": {
        "name": "Bambu Lab P1S",
        "build_x": 256, "build_y": 256, "build_z": 256,
        "technology": "FDM",
    },
    "voron_2_350": {
        "name": "Voron 2.4 350mm",
        "build_x": 350, "build_y": 350, "build_z": 340,
        "technology": "FDM",
    },
    "formlabs_form4": {
        "name": "Formlabs Form 4",
        "build_x": 200, "build_y": 125, "build_z": 210,
        "technology": "SLA",
    },
    "elegoo_mars4": {
        "name": "Elegoo Mars 4",
        "build_x": 153, "build_y": 77, "build_z": 165,
        "technology": "SLA",
    },
    "sls_generic": {
        "name": "Generic SLS",
        "build_x": 300, "build_y": 300, "build_z": 300,
        "technology": "SLS",
    },
    "dmls_generic": {
        "name": "Generic DMLS",
        "build_x": 250, "build_y": 250, "build_z": 300,
        "technology": "DMLS",
    },
}


def _get_profile(printer_profile: str | None, x: float | None, y: float | None, z: float | None) -> dict[str, Any]:
    """Resolve a printer profile or custom dimensions."""
    if printer_profile:
        p = printer_profile.lower().replace(" ", "_").replace("-", "_")
        if p not in PRINTER_PROFILES:
            raise ValueError(
                f"Unknown printer profile '{printer_profile}'. "
                f"Available: {list(PRINTER_PROFILES.keys())}"
            )
        return PRINTER_PROFILES[p]
    if x is not None and y is not None and z is not None:
        return {
            "name": "Custom",
            "build_x": x, "build_y": y, "build_z": z,
            "technology": "FDM",
        }
    raise ValueError("Provide either printer_profile or custom x, y, z dimensions.")


def check_build_volume(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Check if a part fits within a printer's build volume.

    Args:
        part_id: Part to check.
        printer_profile: Named printer profile (e.g., 'ender3', 'bambu_x1c').
        x: Custom build volume X in mm (if no profile).
        y: Custom build volume Y in mm.
        z: Custom build volume Z in mm.

    Returns:
        Dict with fits, per-axis margins, and recommendations.
    """
    profile = _get_profile(printer_profile, x, y, z)
    part = get_part(part_id)
    bb = part.bounding_box()

    part_x = bb.max.X - bb.min.X
    part_y = bb.max.Y - bb.min.Y
    part_z = bb.max.Z - bb.min.Z

    margin_x = profile["build_x"] - part_x
    margin_y = profile["build_y"] - part_y
    margin_z = profile["build_z"] - part_z

    fits = margin_x >= 0 and margin_y >= 0 and margin_z >= 0

    violations = []
    if margin_x < 0:
        violations.append(f"X: part is {abs(round(margin_x, 1))}mm too wide")
    if margin_y < 0:
        violations.append(f"Y: part is {abs(round(margin_y, 1))}mm too deep")
    if margin_z < 0:
        violations.append(f"Z: part is {abs(round(margin_z, 1))}mm too tall")

    return {
        "part_id": part_id,
        "check": "build_volume",
        "printer": profile["name"],
        "technology": profile["technology"],
        "fits": fits,
        "part_size": {
            "x": round(part_x, 2),
            "y": round(part_y, 2),
            "z": round(part_z, 2),
        },
        "build_volume": {
            "x": profile["build_x"],
            "y": profile["build_y"],
            "z": profile["build_z"],
        },
        "margins": {
            "x": round(margin_x, 2),
            "y": round(margin_y, 2),
            "z": round(margin_z, 2),
        },
        "violations": violations,
        "recommendation": (
            "Part fits within build volume."
            if fits
            else f"Part does not fit. {'; '.join(violations)}. "
            "Consider scaling down or splitting the part."
        ),
    }


def suggest_scaling(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Suggest a uniform scale factor to fit a part in the build volume.

    Args:
        part_id: Part to check.
        printer_profile: Named printer profile.
        x, y, z: Custom build volume dimensions.

    Returns:
        Dict with suggested scale factor and resulting dimensions.
    """
    profile = _get_profile(printer_profile, x, y, z)
    part = get_part(part_id)
    bb = part.bounding_box()

    part_x = bb.max.X - bb.min.X
    part_y = bb.max.Y - bb.min.Y
    part_z = bb.max.Z - bb.min.Z

    # Calculate max uniform scale that fits all axes
    scale_x = profile["build_x"] / part_x if part_x > 0 else 999
    scale_y = profile["build_y"] / part_y if part_y > 0 else 999
    scale_z = profile["build_z"] / part_z if part_z > 0 else 999
    scale = min(scale_x, scale_y, scale_z)

    already_fits = scale >= 1.0

    return {
        "part_id": part_id,
        "check": "suggest_scaling",
        "printer": profile["name"],
        "already_fits": already_fits,
        "suggested_scale": round(min(scale, 1.0), 4) if not already_fits else 1.0,
        "original_size": {
            "x": round(part_x, 2),
            "y": round(part_y, 2),
            "z": round(part_z, 2),
        },
        "scaled_size": {
            "x": round(part_x * min(scale, 1.0), 2) if not already_fits else round(part_x, 2),
            "y": round(part_y * min(scale, 1.0), 2) if not already_fits else round(part_y, 2),
            "z": round(part_z * min(scale, 1.0), 2) if not already_fits else round(part_z, 2),
        },
        "recommendation": (
            "Part already fits, no scaling needed."
            if already_fits
            else f"Scale uniformly to {round(scale * 100, 1)}% to fit."
        ),
    }


def suggest_splitting(
    part_id: str,
    printer_profile: str | None = None,
    x: float | None = None,
    y: float | None = None,
    z: float | None = None,
) -> dict[str, Any]:
    """Suggest split planes for an oversized part.

    Recommends where to split the part so each piece fits within
    the build volume.

    Args:
        part_id: Part to check.
        printer_profile: Named printer profile.
        x, y, z: Custom build volume dimensions.

    Returns:
        Dict with suggested split planes.
    """
    profile = _get_profile(printer_profile, x, y, z)
    part = get_part(part_id)
    bb = part.bounding_box()

    part_dims = {
        "X": bb.max.X - bb.min.X,
        "Y": bb.max.Y - bb.min.Y,
        "Z": bb.max.Z - bb.min.Z,
    }
    build_dims = {
        "X": profile["build_x"],
        "Y": profile["build_y"],
        "Z": profile["build_z"],
    }

    splits = []
    for axis in ("X", "Y", "Z"):
        if part_dims[axis] > build_dims[axis]:
            num_pieces = int(part_dims[axis] / build_dims[axis]) + 1
            step = part_dims[axis] / num_pieces
            origin = {"X": bb.min.X, "Y": bb.min.Y, "Z": bb.min.Z}[axis]
            for i in range(1, num_pieces):
                splits.append({
                    "axis": axis,
                    "offset_mm": round(origin + step * i, 2),
                    "piece_index": i,
                })

    already_fits = len(splits) == 0

    return {
        "part_id": part_id,
        "check": "suggest_splitting",
        "printer": profile["name"],
        "already_fits": already_fits,
        "part_size": {k: round(v, 2) for k, v in part_dims.items()},
        "build_volume": build_dims,
        "suggested_splits": splits,
        "total_pieces": max(1, len(splits) + 1),
        "recommendation": (
            "Part already fits, no splitting needed."
            if already_fits
            else f"Split into {len(splits) + 1} pieces using the suggested planes."
        ),
    }


def list_printer_profiles() -> dict[str, Any]:
    """List all built-in printer profiles.

    Returns:
        Dict mapping profile names to their specifications.
    """
    return {
        "profile_count": len(PRINTER_PROFILES),
        "profiles": {
            k: {
                "name": v["name"],
                "build_volume": {
                    "x": v["build_x"],
                    "y": v["build_y"],
                    "z": v["build_z"],
                },
                "technology": v["technology"],
            }
            for k, v in PRINTER_PROFILES.items()
        },
    }
