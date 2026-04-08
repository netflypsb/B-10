"""Electronics Enclosure skill implementation.

Provides tools for creating electronics enclosures with lids,
port cutouts, ventilation, mounting posts, and PCB standoffs.
"""

from __future__ import annotations

import math
from typing import Any, Callable

from build123d import (
    Box,
    Cylinder,
    Pos,
    Rot,
    fillet as b123d_fillet,
    offset as b123d_offset,
)

from b10.core import get_bbox_dict, get_part, register_part
from b10.skills.base import BaseSkill


# ---------------------------------------------------------------------------
# Standard port dimensions library (width x height in mm)
# ---------------------------------------------------------------------------

PORT_DIMENSIONS: dict[str, tuple[float, float]] = {
    "USB-C": (9.0, 3.3),
    "USB-A": (12.0, 5.0),
    "USB-B": (11.5, 10.5),
    "micro-USB": (7.8, 2.6),
    "HDMI": (15.0, 5.5),
    "mini-HDMI": (11.2, 3.2),
    "micro-HDMI": (6.4, 2.8),
    "barrel-jack": (9.0, 11.0),
    "RJ45": (16.0, 13.5),
    "micro-SD": (13.0, 1.5),
    "3.5mm-audio": (6.0, 6.0),
    "power-switch": (13.0, 8.0),
    "LED-5mm": (5.2, 5.2),
}


class EnclosureSkill(BaseSkill):
    """Electronics enclosure design skill."""

    def get_tools(self) -> dict[str, Callable]:
        return {
            "create_enclosure_base": self.create_enclosure_base,
            "create_enclosure_lid": self.create_enclosure_lid,
            "add_port_cutout": self.add_port_cutout,
            "add_ventilation_slots": self.add_ventilation_slots,
            "add_mounting_post": self.add_mounting_post,
            "add_snap_fit": self.add_snap_fit,
            "add_pcb_standoff": self.add_pcb_standoff,
        }

    def get_prompts(self) -> dict[str, dict]:
        return {
            "design_enclosure": {
                "name": "Design Electronics Enclosure",
                "description": (
                    "Guide the agent through designing an electronics enclosure. "
                    "Asks for PCB dimensions, port locations, and material choice."
                ),
                "arguments": [
                    {"name": "pcb_length", "description": "PCB length in mm", "required": True},
                    {"name": "pcb_width", "description": "PCB width in mm", "required": True},
                    {"name": "pcb_height", "description": "Max component height above PCB in mm", "required": True},
                    {"name": "material", "description": "Material (PLA, ABS, PETG)", "required": False},
                ],
            }
        }

    # ------------------------------------------------------------------
    # Tools
    # ------------------------------------------------------------------

    def create_enclosure_base(
        self,
        inner_length: float,
        inner_width: float,
        inner_height: float,
        wall: float = 2.0,
        corner_radius: float = 2.0,
    ) -> dict[str, Any]:
        """Create the base shell of an electronics enclosure.

        The base is an open-top box with filleted outer edges.

        Args:
            inner_length: Interior length (X) in mm.
            inner_width: Interior width (Y) in mm.
            inner_height: Interior height (Z) in mm.
            wall: Wall thickness in mm.
            corner_radius: Outer corner radius in mm.

        Returns:
            Dict with part_id for the enclosure base.
        """
        violations = self.validate_constraints({"wall_thickness": wall})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        outer_l = inner_length + 2 * wall
        outer_w = inner_width + 2 * wall
        outer_h = inner_height + wall  # floor + open top

        outer_box = Box(outer_l, outer_w, outer_h)

        # Shell first (remove top face) — must be done before filleting
        top_face = sorted(outer_box.faces(), key=lambda f: f.center().Z)[-1]
        base = b123d_offset(outer_box, amount=-wall, openings=top_face)

        # Fillet outer vertical edges after shelling
        if corner_radius > 0 and corner_radius < min(outer_l, outer_w) / 2:
            bb = base.bounding_box()
            vertical_edges = [
                e for e in base.edges()
                if (
                    abs(e.center().X - bb.min.X) < 0.5
                    or abs(e.center().X - bb.max.X) < 0.5
                    or abs(e.center().Y - bb.min.Y) < 0.5
                    or abs(e.center().Y - bb.max.Y) < 0.5
                )
                and abs(e.center().Z - bb.min.Z) > 0.5
                and abs(e.center().Z - bb.max.Z) > 0.5
            ]
            if vertical_edges:
                base = b123d_fillet(vertical_edges, radius=corner_radius)

        part_id = register_part(base)
        return {
            "part_id": part_id,
            "type": "enclosure_base",
            "inner_dimensions": {
                "length": inner_length,
                "width": inner_width,
                "height": inner_height,
            },
            "wall_thickness": wall,
            "corner_radius": corner_radius,
            "volume_mm3": round(base.volume, 4),
            "bounding_box": get_bbox_dict(base),
        }

    def create_enclosure_lid(
        self,
        base_part_id: str,
        lip_height: float = 3.0,
        clearance: float = 0.2,
        wall: float = 2.0,
    ) -> dict[str, Any]:
        """Create a matching lid for an enclosure base.

        The lid has a recessed lip that fits inside the base opening.

        Args:
            base_part_id: The enclosure base part.
            lip_height: Height of the lip that fits inside the base in mm.
            clearance: Gap between lid lip and base inner wall in mm.
            wall: Lid wall thickness in mm.

        Returns:
            Dict with part_id for the lid.
        """
        base = get_part(base_part_id)
        bb = base.bounding_box()
        outer_l = bb.max.X - bb.min.X
        outer_w = bb.max.Y - bb.min.Y

        # Lid top plate
        lid = Box(outer_l, outer_w, wall)

        # Inner lip that fits inside the base
        lip_l = outer_l - 2 * wall - 2 * clearance
        lip_w = outer_w - 2 * wall - 2 * clearance
        if lip_l > 0 and lip_w > 0 and lip_height > 0:
            lip = Pos(0, 0, -(wall / 2 + lip_height / 2)) * Box(lip_l, lip_w, lip_height)
            lip_inner = Pos(0, 0, -(wall / 2 + lip_height / 2)) * Box(
                lip_l - 2 * wall, lip_w - 2 * wall, lip_height
            )
            lid = lid + lip - lip_inner

        # Position lid above the base
        lid_z = bb.max.Z + wall / 2
        lid = Pos(
            (bb.min.X + bb.max.X) / 2,
            (bb.min.Y + bb.max.Y) / 2,
            lid_z,
        ) * lid

        part_id = register_part(lid)
        return {
            "part_id": part_id,
            "type": "enclosure_lid",
            "base_part_id": base_part_id,
            "lip_height": lip_height,
            "clearance": clearance,
            "volume_mm3": round(lid.volume, 4),
            "bounding_box": get_bbox_dict(lid),
        }

    def add_port_cutout(
        self,
        part_id: str,
        port_type: str,
        face: str = "front",
        x_offset: float = 0.0,
        z_offset: float = 0.0,
        margin: float = 0.5,
    ) -> dict[str, Any]:
        """Cut a standard port opening into an enclosure wall.

        Args:
            part_id: The enclosure part.
            port_type: Port standard — "USB-C", "USB-A", "HDMI",
                "barrel-jack", "RJ45", "micro-SD", etc.
            face: Which wall — "front", "back", "left", "right".
            x_offset: Horizontal offset from center in mm.
            z_offset: Vertical offset from center of wall in mm.
            margin: Extra clearance around port in mm.

        Returns:
            Dict with new part_id.
        """
        if port_type not in PORT_DIMENSIONS:
            raise ValueError(
                f"Unknown port type '{port_type}'. "
                f"Available: {list(PORT_DIMENSIONS.keys())}"
            )
        pw, ph = PORT_DIMENSIONS[port_type]
        pw += 2 * margin
        ph += 2 * margin

        part = get_part(part_id)
        bb = part.bounding_box()
        cx = (bb.min.X + bb.max.X) / 2
        cy = (bb.min.Y + bb.max.Y) / 2
        cz = (bb.min.Z + bb.max.Z) / 2
        thickness = 10  # oversize to ensure full cut-through

        if face == "front":
            cutter = Pos(cx + x_offset, bb.max.Y, cz + z_offset) * Box(pw, thickness, ph)
        elif face == "back":
            cutter = Pos(cx + x_offset, bb.min.Y, cz + z_offset) * Box(pw, thickness, ph)
        elif face == "right":
            cutter = Pos(bb.max.X, cy + x_offset, cz + z_offset) * Box(thickness, pw, ph)
        elif face == "left":
            cutter = Pos(bb.min.X, cy + x_offset, cz + z_offset) * Box(thickness, pw, ph)
        else:
            raise ValueError(
                f"Invalid face '{face}'. Use 'front', 'back', 'left', 'right'."
            )

        result = part - cutter
        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "port_cutout",
            "port_type": port_type,
            "port_size": {"width": pw, "height": ph},
            "face": face,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def add_ventilation_slots(
        self,
        part_id: str,
        face: str = "right",
        slot_width: float = 1.5,
        slot_length: float = 15.0,
        count: int = 5,
        spacing: float = 3.0,
    ) -> dict[str, Any]:
        """Add an array of ventilation slots to a face.

        Args:
            part_id: The enclosure part.
            face: Which wall — "front", "back", "left", "right", "top".
            slot_width: Width of each slot in mm.
            slot_length: Length of each slot in mm.
            count: Number of slots.
            spacing: Center-to-center spacing in mm.

        Returns:
            Dict with new part_id.
        """
        part = get_part(part_id)
        bb = part.bounding_box()
        cx = (bb.min.X + bb.max.X) / 2
        cy = (bb.min.Y + bb.max.Y) / 2
        cz = (bb.min.Z + bb.max.Z) / 2
        thickness = 10

        total_span = (count - 1) * spacing
        start_offset = -total_span / 2

        result = part
        for i in range(count):
            offset = start_offset + i * spacing
            if face in ("front", "back"):
                y_pos = bb.max.Y if face == "front" else bb.min.Y
                slot = Pos(cx + offset, y_pos, cz) * Box(slot_width, thickness, slot_length)
            elif face in ("left", "right"):
                x_pos = bb.max.X if face == "right" else bb.min.X
                slot = Pos(x_pos, cy + offset, cz) * Box(thickness, slot_width, slot_length)
            elif face == "top":
                slot = Pos(cx + offset, cy, bb.max.Z) * Box(slot_width, slot_length, thickness)
            else:
                raise ValueError(f"Invalid face '{face}'.")
            result = result - slot

        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "ventilation_slots",
            "face": face,
            "slot_count": count,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def add_mounting_post(
        self,
        part_id: str,
        x: float,
        y: float,
        outer_diameter: float = 6.0,
        inner_diameter: float = 2.5,
        height: float = 5.0,
    ) -> dict[str, Any]:
        """Add a screw mounting post inside the enclosure.

        Args:
            part_id: The enclosure base part.
            x: Post X position (relative to enclosure center) in mm.
            y: Post Y position in mm.
            outer_diameter: Outer diameter of the post in mm.
            inner_diameter: Screw hole diameter in mm.
            height: Post height from floor in mm.

        Returns:
            Dict with new part_id.
        """
        part = get_part(part_id)
        bb = part.bounding_box()
        floor_z = bb.min.Z
        cx = (bb.min.X + bb.max.X) / 2
        cy = (bb.min.Y + bb.max.Y) / 2

        post = Pos(cx + x, cy + y, floor_z + height / 2) * Cylinder(
            outer_diameter / 2, height
        )
        hole = Pos(cx + x, cy + y, floor_z + height / 2) * Cylinder(
            inner_diameter / 2, height + 1
        )
        result = part + post - hole

        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "mounting_post",
            "position": {"x": x, "y": y},
            "outer_diameter": outer_diameter,
            "inner_diameter": inner_diameter,
            "height": height,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def add_snap_fit(
        self,
        base_part_id: str,
        x: float = 0.0,
        y_side: str = "front",
        clip_width: float = 5.0,
        clip_height: float = 3.0,
        clip_depth: float = 1.5,
    ) -> dict[str, Any]:
        """Add a snap-fit clip to the outside of the enclosure base.

        The clip protrudes from the outer wall near the top edge.

        Args:
            base_part_id: The enclosure base part.
            x: X offset from center in mm.
            y_side: Which side — "front", "back", "left", "right".
            clip_width: Clip width in mm.
            clip_height: Clip height in mm.
            clip_depth: How far the clip protrudes in mm.

        Returns:
            Dict with new part_id.
        """
        part = get_part(base_part_id)
        bb = part.bounding_box()
        cx = (bb.min.X + bb.max.X) / 2
        cy = (bb.min.Y + bb.max.Y) / 2
        top_z = bb.max.Z - clip_height / 2

        if y_side == "front":
            clip = Pos(cx + x, bb.max.Y + clip_depth / 2, top_z) * Box(
                clip_width, clip_depth, clip_height
            )
        elif y_side == "back":
            clip = Pos(cx + x, bb.min.Y - clip_depth / 2, top_z) * Box(
                clip_width, clip_depth, clip_height
            )
        elif y_side == "right":
            clip = Pos(bb.max.X + clip_depth / 2, cy + x, top_z) * Box(
                clip_depth, clip_width, clip_height
            )
        elif y_side == "left":
            clip = Pos(bb.min.X - clip_depth / 2, cy + x, top_z) * Box(
                clip_depth, clip_width, clip_height
            )
        else:
            raise ValueError(f"Invalid y_side '{y_side}'.")

        result = part + clip
        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "snap_fit",
            "side": y_side,
            "clip_dimensions": {
                "width": clip_width,
                "height": clip_height,
                "depth": clip_depth,
            },
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def add_pcb_standoff(
        self,
        part_id: str,
        x: float,
        y: float,
        height: float = 3.0,
        screw_diameter: float = 2.5,
        outer_diameter: float = 5.0,
    ) -> dict[str, Any]:
        """Add a PCB standoff post inside the enclosure.

        A standoff is a short cylinder with a screw hole, positioned on the
        floor of the enclosure to support a PCB at a fixed height.

        Args:
            part_id: The enclosure base part.
            x: X position relative to enclosure center in mm.
            y: Y position relative to enclosure center in mm.
            height: Standoff height in mm.
            screw_diameter: Screw hole diameter in mm.
            outer_diameter: Outer diameter of the standoff in mm.

        Returns:
            Dict with new part_id.
        """
        part = get_part(part_id)
        bb = part.bounding_box()
        floor_z = bb.min.Z
        cx = (bb.min.X + bb.max.X) / 2
        cy = (bb.min.Y + bb.max.Y) / 2

        post = Pos(cx + x, cy + y, floor_z + height / 2) * Cylinder(
            outer_diameter / 2, height
        )
        hole = Pos(cx + x, cy + y, floor_z + height / 2) * Cylinder(
            screw_diameter / 2, height + 1
        )
        result = part + post - hole
        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "pcb_standoff",
            "position": {"x": x, "y": y},
            "height": height,
            "screw_diameter": screw_diameter,
            "outer_diameter": outer_diameter,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }
