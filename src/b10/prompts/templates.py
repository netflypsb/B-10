"""Prompt templates for B-10 agent workflows.

Each function returns a list of message dicts suitable for MCP prompt responses.
Technology-specific defaults are pulled from the validation module.
"""

from __future__ import annotations

from b10.validation.printability import TECH_DEFAULTS


def _tech_info(technology: str) -> dict:
    tech = technology.upper()
    defaults = TECH_DEFAULTS.get(tech, TECH_DEFAULTS["FDM"])
    return {
        "min_wall": defaults["min_wall"],
        "max_overhang": defaults["max_overhang"],
        "min_feature": defaults["min_feature"],
    }


def design_part(description: str, manufacturing: str = "FDM") -> list[dict]:
    """Guide the agent through designing a general 3D-printable part.

    Args:
        description: Natural language description of the desired part.
        manufacturing: Target manufacturing technology.
    """
    info = _tech_info(manufacturing)
    return [
        {
            "role": "user",
            "content": f"""Design a 3D-printable part with B-10.

**Part Description:** {description}
**Manufacturing:** {manufacturing}

Follow this workflow:
1. ANALYZE the description — identify key dimensions, features, and constraints
2. PLAN the modeling approach — which primitives, operations, and sequences to use
3. BUILD the geometry step by step using B-10 tools:
   - Start with the main body (primitive or extruded sketch)
   - Add features (holes, cutouts, fillets, patterns)
   - Apply manufacturing considerations (draft angles, min wall thickness)
4. VALIDATE using validate_printability(technology="{manufacturing}")
5. FIX any validation issues
6. EXPORT as STEP (for CAD) and STL or 3MF (for printing)

Design constraints for {manufacturing}:
- Minimum wall thickness: {info['min_wall']}mm
- Maximum overhang without supports: {info['max_overhang']}°
- Minimum feature size: {info['min_feature']}mm

Consult b10://materials for material selection guidance.
""",
        }
    ]


def design_enclosure(
    pcb_length: float,
    pcb_width: float,
    pcb_height: float,
    ports: str = "",
    components: str = "",
) -> list[dict]:
    """Guide through designing an electronics enclosure.

    Args:
        pcb_length: PCB length in mm.
        pcb_width: PCB width in mm.
        pcb_height: Total component height above PCB in mm.
        ports: Comma-separated port types (e.g., "USB-C, HDMI").
        components: Description of major components and positions.
    """
    port_list = [p.strip() for p in ports.split(",") if p.strip()] if ports else []
    port_steps = ""
    for p in port_list:
        port_steps += f"   - add_port_cutout(port_type=\"{p}\", face=<appropriate_face>)\n"

    return [
        {
            "role": "user",
            "content": f"""Design an electronics enclosure using B-10.

**PCB Dimensions:** {pcb_length} x {pcb_width} x {pcb_height}mm
**Ports:** {ports or 'None specified'}
**Components:** {components or 'None specified'}

Load the enclosure skill first: load_skill("enclosure-v1")

Workflow:
1. CREATE BASE: create_enclosure_base with 2mm clearance on each side
   - inner_length={pcb_length + 4}, inner_width={pcb_width + 4}, inner_height={pcb_height + 5}
2. ADD STANDOFFS: PCB mounting standoffs at corner positions
3. ADD PORT CUTOUTS:
{port_steps or '   - (no ports specified)'}
4. ADD VENTILATION: If heat-generating components, add vent slots on sides
5. CREATE LID: Matching lid with lip for alignment
6. ADD SNAP-FITS or screw posts for assembly
7. FILLET external edges (radius 1-2mm) for aesthetics and strength
8. VALIDATE for FDM printing: validate_printability(technology="FDM")
9. EXPORT as assembly STEP + individual STL files

Reference port dimensions: b10://standards/ports/{{port_type}}
Material suggestions: b10://materials (PLA for prototypes, PETG for production)
""",
        }
    ]


def validate_model(part_id: str, technology: str = "FDM") -> list[dict]:
    """Guide through validating and fixing a model for manufacturing.

    Args:
        part_id: The part to validate.
        technology: Target manufacturing technology.
    """
    info = _tech_info(technology)
    return [
        {
            "role": "user",
            "content": f"""Validate part '{part_id}' for {technology} printing.

Run validate_printability("{part_id}", technology="{technology}").

For each issue found:
- WALL THICKNESS (min {info['min_wall']}mm): If too thin, thicken walls or redesign
- OVERHANGS (max {info['max_overhang']}°): Rotate the part, add chamfers, or split
- NON-WATERTIGHT: Run repair_mesh() to auto-fix
- BUILD VOLUME: Check against target printer, consider scaling or splitting
- FEATURE SIZE (min {info['min_feature']}mm): Remove or enlarge small features
- NORMALS: Run fix_normals() if inconsistent

After fixing, re-validate until all checks pass.
Export the validated model as STEP and 3MF.
""",
        }
    ]


def optimize_for_print(part_id: str, priority: str = "quality") -> list[dict]:
    """Guide through optimizing a part for best print results.

    Args:
        part_id: The part to optimize.
        priority: "quality", "speed", "strength", or "material_saving".
    """
    strategies = {
        "quality": (
            "- Add fillets (1-2mm) to all external edges to reduce layer lines\n"
            "- Minimize overhangs or orient for best surface finish\n"
            "- Use 0.12mm or 0.16mm layer height for visible surfaces\n"
            "- Ensure walls are multiples of nozzle diameter (0.4mm)"
        ),
        "speed": (
            "- Maximize wall thickness to reduce infill need\n"
            "- Minimize small features that slow down print head\n"
            "- Orient for minimum height (fewer layers)\n"
            "- Simplify geometry where possible"
        ),
        "strength": (
            "- Orient load-bearing features along layer lines (XY plane)\n"
            "- Increase wall thickness in stressed areas\n"
            "- Add fillets at stress concentration points\n"
            "- Consider material: PETG/Nylon > PLA for strength\n"
            "- Add gussets to bracket-like features"
        ),
        "material_saving": (
            "- Shell the part — use minimum safe wall thickness\n"
            "- Add lightening holes in non-structural areas\n"
            "- Optimize infill by using thick walls + low infill\n"
            "- Remove unnecessary material from hidden surfaces"
        ),
    }
    tips = strategies.get(priority, strategies["quality"])

    return [
        {
            "role": "user",
            "content": f"""Optimize part '{part_id}' for printing with priority: **{priority}**.

Optimization strategies for {priority}:
{tips}

Workflow:
1. ANALYZE: Run get_mesh_stats("{part_id}") and suggest_orientation("{part_id}")
2. ORIENT: Reposition if a better orientation exists
3. MODIFY: Apply the strategies above
4. VALIDATE: Run validate_printability to ensure changes didn't break anything
5. COMPARE: Report before/after volume, face count, and validation status
6. EXPORT the optimized part
""",
        }
    ]


def design_from_reference(description: str, measurements: str) -> list[dict]:
    """Guide through designing a part based on real-world measurements.

    Args:
        description: What the part is and what it's for.
        measurements: Key measurements in mm (e.g., "length=50, bore=8, depth=12").
    """
    return [
        {
            "role": "user",
            "content": f"""Design a part based on real-world measurements using B-10.

**Description:** {description}
**Measurements:** {measurements}

Workflow:
1. PARSE measurements — identify critical dimensions and tolerances
2. PLAN the geometry — how the measurements map to CAD features
3. ADD CLEARANCES — for fits:
   - Press fit: -0.1mm to -0.2mm (interference)
   - Sliding fit: +0.1mm to +0.2mm
   - Loose fit: +0.3mm to +0.5mm
   - 3D print compensation: +0.2mm for holes, -0.1mm for pins
4. BUILD step by step using B-10 tools
5. VERIFY dimensions against the original measurements
6. VALIDATE for manufacturing
7. EXPORT

Reference standards if applicable: b10://standards/screws/{{type}}, b10://standards/bearings/{{type}}
""",
        }
    ]
