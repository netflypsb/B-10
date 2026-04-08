"""Design pattern library for B-10.

Common 3D printing design patterns with guidance on parameters,
suitable materials, and implementation tips.
"""

from __future__ import annotations

from typing import Any

PATTERNS: dict[str, dict[str, Any]] = {
    "snap_fit_cantilever": {
        "name": "Cantilever Snap-Fit",
        "description": "Flexible beam with hook for tool-less assembly",
        "parameters": {
            "beam_length_mm": "10-20mm typical",
            "beam_thickness_mm": "1.5-2.0mm for PLA",
            "hook_depth_mm": "0.5-1.0mm",
            "taper_angle_deg": "30-45°",
        },
        "materials": ["ABS", "PETG", "Nylon_PA12"],
        "notes": "Avoid PLA — too brittle for repeated flex. Print beam in XY plane for best flexibility.",
        "implementation": (
            "1. Create a rectangular beam protruding from the wall\n"
            "2. Add a hook/barb at the tip\n"
            "3. Taper beam thickness from base to tip\n"
            "4. Add fillet at base to reduce stress concentration"
        ),
    },
    "living_hinge": {
        "name": "Living Hinge",
        "description": "Thin, flexible section that acts as a hinge between two rigid parts",
        "parameters": {
            "hinge_thickness_mm": "0.3-0.5mm for PP, 0.8mm for PETG",
            "hinge_length_mm": "1-3mm (along axis of rotation)",
            "flex_radius_mm": "2-5mm",
        },
        "materials": ["PP", "Nylon_PA12", "TPU_95A"],
        "notes": "Best in PP or Nylon. PLA will crack after 1-2 cycles. Orient print so layers are parallel to hinge.",
        "implementation": (
            "1. Create two rigid sections\n"
            "2. Connect with a thin strip (the hinge)\n"
            "3. Add rounded transition from rigid to flexible\n"
            "4. Test with 0.3mm thickness for PP, 0.8mm for PETG"
        ),
    },
    "press_fit_pin": {
        "name": "Press-Fit Pin / Peg",
        "description": "Interference-fit cylindrical connection for permanent or semi-permanent assembly",
        "parameters": {
            "pin_diameter_mm": "Match hole - 0.1mm to -0.2mm interference",
            "pin_length_mm": "1.5-2x diameter",
            "chamfer_mm": "0.5mm at tip for easy insertion",
        },
        "materials": ["PLA", "PETG", "ABS", "Nylon_PA12"],
        "notes": "Print pin vertically for round cross-section. Add 0.1mm chamfer at entry. Compensate for printer tolerance.",
        "implementation": (
            "1. Create cylinder for pin\n"
            "2. Add chamfer at insertion end\n"
            "3. Create matching hole with 0.1-0.2mm clearance\n"
            "4. Add relief channel along pin for trapped air"
        ),
    },
    "screw_boss": {
        "name": "Screw Boss",
        "description": "Reinforced cylindrical post for self-tapping screw",
        "parameters": {
            "outer_diameter_mm": "2x screw diameter",
            "hole_diameter_mm": "Screw minor diameter - 0.2mm",
            "boss_height_mm": "2x screw diameter minimum",
            "wall_thickness_mm": "≥2mm around hole",
        },
        "materials": ["ABS", "PETG", "PC", "Nylon_PA12"],
        "notes": "Avoid PLA for repeated screw insertion. Add gussets for side loads. For M3: hole=2.5mm, boss OD=7mm.",
        "implementation": (
            "1. Create cylinder at mounting point\n"
            "2. Subtract hole for screw\n"
            "3. Add gussets connecting boss to wall\n"
            "4. Add chamfer at hole entry"
        ),
    },
    "heat_insert_boss": {
        "name": "Heat-Set Insert Boss",
        "description": "Cylindrical post designed for brass heat-set threaded inserts",
        "parameters": {
            "hole_diameter_mm": "Insert OD + 0.1mm",
            "boss_outer_diameter_mm": "Insert OD + 4mm minimum",
            "hole_depth_mm": "Insert length + 1mm",
            "chamfer_mm": "0.5mm at entry",
        },
        "materials": ["PLA", "ABS", "PETG", "Nylon_PA12"],
        "notes": "Most reliable threaded connection for 3D prints. M3 insert: hole=4.0mm, boss OD=8mm. M4: hole=5.3mm.",
        "implementation": (
            "1. Create boss cylinder\n"
            "2. Subtract hole slightly larger than insert OD\n"
            "3. Add chamfer at top for insertion guide\n"
            "4. Add gussets if boss is free-standing"
        ),
    },
    "ventilation_louver": {
        "name": "Ventilation Louver",
        "description": "Angled slots that allow airflow while blocking line-of-sight and debris",
        "parameters": {
            "slot_width_mm": "1.5-3mm",
            "slot_spacing_mm": "2-4mm (wall between slots)",
            "louver_angle_deg": "30-45° from horizontal",
            "total_area_mm2": "Calculate based on airflow needs",
        },
        "materials": ["PLA", "PETG", "ABS", "ASA"],
        "notes": "Print louvers at 45° to avoid supports. Open area typically 40-60% for good airflow.",
        "implementation": (
            "1. Create array of angled rectangular cutouts\n"
            "2. Angle at 30-45° from horizontal\n"
            "3. Space 2-4mm apart\n"
            "4. Add thin frame around louver area for strength"
        ),
    },
    "cable_routing_clip": {
        "name": "Cable Routing Clip",
        "description": "Clip that snaps onto a surface or mounts with a screw to hold cables",
        "parameters": {
            "cable_diameter_mm": "Match cable + 0.5mm clearance",
            "clip_thickness_mm": "1.5-2mm",
            "opening_mm": "70% of cable diameter for snap-in",
            "base_width_mm": "Cable diameter + 6mm",
        },
        "materials": ["PETG", "ABS", "Nylon_PA12", "TPU_95A"],
        "notes": "Add slight flex to opening for snap-in. PETG is ideal — strong enough to hold, flexible enough to snap.",
        "implementation": (
            "1. Create C-shaped cross section\n"
            "2. Extrude to desired length\n"
            "3. Add mounting tab with screw hole\n"
            "4. Add fillet at stress points"
        ),
    },
    "pcb_edge_guide": {
        "name": "PCB Edge Guide / Card Slot",
        "description": "Slot that guides and holds a PCB by its edges",
        "parameters": {
            "slot_width_mm": "PCB thickness + 0.3mm (typically 1.9mm for 1.6mm PCB)",
            "slot_depth_mm": "2-3mm",
            "guide_height_mm": "5-10mm",
        },
        "materials": ["PLA", "PETG", "ABS"],
        "notes": "Add chamfer at slot entry. For standard 1.6mm PCB, use 1.9mm slot width.",
        "implementation": (
            "1. Create wall with slot cut into it\n"
            "2. Chamfer slot entry for easy insertion\n"
            "3. Add relief at bottom of slot\n"
            "4. Optional: add latch at top to lock PCB"
        ),
    },
    "stacking_feature": {
        "name": "Stacking Feature",
        "description": "Interlocking features that allow identical parts to stack securely",
        "parameters": {
            "pin_diameter_mm": "3-5mm",
            "pin_height_mm": "3-5mm",
            "socket_diameter_mm": "Pin diameter + 0.3mm",
            "socket_depth_mm": "Pin height + 0.5mm",
        },
        "materials": ["PLA", "PETG", "ABS"],
        "notes": "Place pins on top, sockets on bottom. Use 3-4 per part at corners. Add chamfer on pins.",
        "implementation": (
            "1. Add cylindrical pins on top surface\n"
            "2. Add matching sockets on bottom surface\n"
            "3. Chamfer pin tips for alignment\n"
            "4. Slight draft angle on pins for easy separation"
        ),
    },
    "label_recess": {
        "name": "Label Recess / Emboss Area",
        "description": "Recessed or raised area for labels, logos, or text",
        "parameters": {
            "recess_depth_mm": "0.3-0.5mm for labels, 0.6-1mm for embossed text",
            "border_radius_mm": "1-2mm",
            "min_text_height_mm": "5mm for readability (3mm minimum)",
            "min_line_width_mm": "0.5mm (nozzle dependent)",
        },
        "materials": ["PLA", "PETG", "ABS"],
        "notes": "Recesses print better than raised text. 0.4mm minimum line width for 0.4mm nozzle.",
        "implementation": (
            "1. Create shallow rectangular recess on flat surface\n"
            "2. Fillet corners of recess\n"
            "3. For text: extrude text shapes into recess\n"
            "4. Ensure minimum feature size for printability"
        ),
    },
}


def get_pattern(name: str) -> dict[str, Any] | None:
    """Get details for a specific design pattern."""
    return PATTERNS.get(name)


def list_patterns() -> list[dict[str, Any]]:
    """List all available design patterns."""
    return [
        {
            "id": k,
            "name": v["name"],
            "description": v["description"],
            "materials": v["materials"],
        }
        for k, v in PATTERNS.items()
    ]
