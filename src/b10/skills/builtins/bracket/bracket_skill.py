"""Structural Bracket skill implementation.

Provides tools for creating L-brackets, T-brackets, corner brackets,
gussets, and mounting holes.
"""

from __future__ import annotations

from typing import Any, Callable

from build123d import (
    Box,
    Cylinder,
    Pos,
    Rot,
    fillet as b123d_fillet,
)

from b10.core import get_bbox_dict, get_part, register_part
from b10.skills.base import BaseSkill


class BracketSkill(BaseSkill):
    """Structural bracket design skill."""

    def get_tools(self) -> dict[str, Callable]:
        return {
            "create_l_bracket": self.create_l_bracket,
            "create_t_bracket": self.create_t_bracket,
            "create_corner_bracket": self.create_corner_bracket,
            "add_gusset": self.add_gusset,
            "add_mounting_holes": self.add_mounting_holes,
        }

    def create_l_bracket(
        self,
        leg_length: float = 40.0,
        leg_width: float = 20.0,
        thickness: float = 4.0,
        fillet_radius: float = 2.0,
    ) -> dict[str, Any]:
        """Create an L-shaped bracket.

        Two perpendicular flat legs meeting at a corner. The bracket lies
        in the XZ plane with one leg along X and one along Z.

        Args:
            leg_length: Length of each leg in mm.
            leg_width: Width (depth into Y) in mm.
            thickness: Material thickness in mm.
            fillet_radius: Inside corner fillet radius in mm.

        Returns:
            Dict with part_id for the L-bracket.
        """
        violations = self.validate_constraints({"min_thickness": thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        # Horizontal leg (along X)
        h_leg = Pos(leg_length / 2, 0, thickness / 2) * Box(
            leg_length, leg_width, thickness
        )
        # Vertical leg (along Z)
        v_leg = Pos(thickness / 2, 0, leg_length / 2) * Box(
            thickness, leg_width, leg_length
        )
        bracket = h_leg + v_leg

        part_id = register_part(bracket)
        return {
            "part_id": part_id,
            "type": "l_bracket",
            "leg_length": leg_length,
            "leg_width": leg_width,
            "thickness": thickness,
            "volume_mm3": round(bracket.volume, 4),
            "bounding_box": get_bbox_dict(bracket),
        }

    def create_t_bracket(
        self,
        top_length: float = 60.0,
        stem_length: float = 40.0,
        width: float = 20.0,
        thickness: float = 4.0,
    ) -> dict[str, Any]:
        """Create a T-shaped bracket.

        A horizontal top bar with a vertical stem. Lies in the XZ plane.

        Args:
            top_length: Length of the top bar (along X) in mm.
            stem_length: Length of the vertical stem in mm.
            width: Width (depth into Y) in mm.
            thickness: Material thickness in mm.

        Returns:
            Dict with part_id for the T-bracket.
        """
        # Top bar
        top = Pos(0, 0, stem_length + thickness / 2) * Box(
            top_length, width, thickness
        )
        # Stem
        stem = Pos(0, 0, stem_length / 2) * Box(thickness, width, stem_length)
        bracket = top + stem

        part_id = register_part(bracket)
        return {
            "part_id": part_id,
            "type": "t_bracket",
            "top_length": top_length,
            "stem_length": stem_length,
            "width": width,
            "thickness": thickness,
            "volume_mm3": round(bracket.volume, 4),
            "bounding_box": get_bbox_dict(bracket),
        }

    def create_corner_bracket(
        self,
        size: float = 30.0,
        width: float = 20.0,
        thickness: float = 4.0,
    ) -> dict[str, Any]:
        """Create a right-angle corner bracket (3D corner piece).

        Three perpendicular flat plates meeting at a corner, for
        reinforcing 90-degree joints.

        Args:
            size: Length of each leg from the corner in mm.
            width: Not used for 3D corner; plate size = size.
            thickness: Material thickness in mm.

        Returns:
            Dict with part_id for the corner bracket.
        """
        # XY plate (floor)
        xy_plate = Pos(size / 2, size / 2, thickness / 2) * Box(
            size, size, thickness
        )
        # XZ plate (wall along Y=0)
        xz_plate = Pos(size / 2, thickness / 2, size / 2) * Box(
            size, thickness, size
        )
        # YZ plate (wall along X=0)
        yz_plate = Pos(thickness / 2, size / 2, size / 2) * Box(
            thickness, size, size
        )
        bracket = xy_plate + xz_plate + yz_plate

        part_id = register_part(bracket)
        return {
            "part_id": part_id,
            "type": "corner_bracket",
            "size": size,
            "thickness": thickness,
            "volume_mm3": round(bracket.volume, 4),
            "bounding_box": get_bbox_dict(bracket),
        }

    def add_gusset(
        self,
        part_id: str,
        gusset_size: float = 15.0,
        gusset_thickness: float = 0.0,
    ) -> dict[str, Any]:
        """Add a triangular gusset (reinforcement) to a bracket.

        Places a right-triangle prism in the XZ corner of the part
        to reinforce the joint. Uses a wedge-shaped solid (box - cut).

        Args:
            part_id: The bracket part.
            gusset_size: Size of the gusset legs in mm.
            gusset_thickness: Thickness in Y. If 0, matches part Y extent.

        Returns:
            Dict with new part_id.
        """
        part = get_part(part_id)
        bb = part.bounding_box()
        if gusset_thickness <= 0:
            gusset_thickness = bb.max.Y - bb.min.Y

        cy = (bb.min.Y + bb.max.Y) / 2

        # Create a triangular gusset by subtracting a diagonal cut from a box
        block = Pos(gusset_size / 2, cy, gusset_size / 2) * Box(
            gusset_size, gusset_thickness, gusset_size
        )
        # Cut diagonally: remove upper-right triangle
        # Use a large rotated box to cut the diagonal
        cut_size = gusset_size * 3
        cutter = (
            Pos(gusset_size / 2, cy, gusset_size / 2)
            * Rot(0, 45, 0)
            * Box(cut_size, gusset_thickness + 2, cut_size)
        )
        gusset = block - cutter
        result = part + gusset

        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "gusset",
            "gusset_size": gusset_size,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def add_mounting_holes(
        self,
        part_id: str,
        positions: list[list[float]],
        diameter: float = 4.0,
        direction: str = "Z",
    ) -> dict[str, Any]:
        """Add through-holes at specified positions for mounting screws.

        Args:
            part_id: The bracket part.
            positions: List of [x, y] or [x, y, z] positions in mm.
            diameter: Hole diameter in mm.
            direction: Hole direction — "X", "Y", or "Z".

        Returns:
            Dict with new part_id.
        """
        part = get_part(part_id)
        bb = part.bounding_box()
        radius = diameter / 2
        # Make holes generously long to go through
        depth = max(
            bb.max.X - bb.min.X,
            bb.max.Y - bb.min.Y,
            bb.max.Z - bb.min.Z,
        ) + 2

        result = part
        for pos in positions:
            px, py = pos[0], pos[1]
            pz = pos[2] if len(pos) > 2 else (bb.min.Z + bb.max.Z) / 2

            if direction.upper() == "Z":
                hole = Pos(px, py, pz) * Cylinder(radius, depth)
            elif direction.upper() == "Y":
                hole = Pos(px, py, pz) * Rot(90, 0, 0) * Cylinder(radius, depth)
            elif direction.upper() == "X":
                hole = Pos(px, py, pz) * Rot(0, 90, 0) * Cylinder(radius, depth)
            else:
                raise ValueError(f"Invalid direction '{direction}'.")
            result = result - hole

        new_id = register_part(result)
        return {
            "part_id": new_id,
            "operation": "mounting_holes",
            "hole_count": len(positions),
            "diameter": diameter,
            "direction": direction.upper(),
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }
