"""Pipe Fitting & Connector skill implementation.

Provides tools for creating pipe connectors, elbows, tees, reducers,
and flanges for plumbing and pneumatic applications.
"""

from __future__ import annotations

import math
from typing import Any, Callable

from build123d import (
    Circle,
    Cylinder,
    Line,
    Pos,
    Rot,
    Axis,
    make_face,
    revolve as b123d_revolve,
    sweep as b123d_sweep,
)

from b10.core import get_bbox_dict, register_part
from b10.skills.base import BaseSkill


class PipeFittingSkill(BaseSkill):
    """Pipe fitting and connector design skill."""

    def get_tools(self) -> dict[str, Callable]:
        return {
            "create_straight_connector": self.create_straight_connector,
            "create_elbow": self.create_elbow,
            "create_tee": self.create_tee,
            "create_reducer": self.create_reducer,
            "create_flange": self.create_flange,
        }

    def create_straight_connector(
        self,
        inner_diameter: float,
        length: float,
        wall_thickness: float = 2.0,
    ) -> dict[str, Any]:
        """Create a straight pipe connector (tube).

        A hollow cylinder that can join two pipe sections.

        Args:
            inner_diameter: Inner bore diameter in mm.
            length: Total connector length in mm.
            wall_thickness: Wall thickness in mm.

        Returns:
            Dict with part_id.
        """
        violations = self.validate_constraints({"wall_thickness": wall_thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        outer_r = inner_diameter / 2 + wall_thickness
        inner_r = inner_diameter / 2
        outer = Cylinder(outer_r, length)
        inner = Cylinder(inner_r, length + 1)
        result = outer - inner
        part_id = register_part(result)
        return {
            "part_id": part_id,
            "type": "straight_connector",
            "inner_diameter": inner_diameter,
            "outer_diameter": outer_r * 2,
            "length": length,
            "wall_thickness": wall_thickness,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def create_elbow(
        self,
        inner_diameter: float,
        angle: float = 90.0,
        wall_thickness: float = 2.0,
        bend_radius: float = 0.0,
    ) -> dict[str, Any]:
        """Create a pipe elbow (angled connector).

        The elbow is created by revolving a hollow cross-section.

        Args:
            inner_diameter: Inner bore diameter in mm.
            angle: Bend angle in degrees (default 90).
            wall_thickness: Wall thickness in mm.
            bend_radius: Center-line bend radius in mm.
                If 0, defaults to 2x inner_diameter.

        Returns:
            Dict with part_id.
        """
        violations = self.validate_constraints({"wall_thickness": wall_thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        if bend_radius <= 0:
            bend_radius = inner_diameter * 2

        outer_r = inner_diameter / 2 + wall_thickness
        inner_r = inner_diameter / 2

        # Create annular cross-section positioned at bend_radius from Y axis
        outer_circle = Pos(bend_radius, 0) * Circle(outer_r)
        inner_circle = Pos(bend_radius, 0) * Circle(inner_r)
        outer_face = make_face(outer_circle)
        inner_face = make_face(inner_circle)

        outer_solid = b123d_revolve(outer_face, axis=Axis.Y, revolution_arc=angle)
        inner_solid = b123d_revolve(inner_face, axis=Axis.Y, revolution_arc=angle)
        result = outer_solid - inner_solid

        part_id = register_part(result)
        return {
            "part_id": part_id,
            "type": "elbow",
            "inner_diameter": inner_diameter,
            "angle_degrees": angle,
            "bend_radius": bend_radius,
            "wall_thickness": wall_thickness,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def create_tee(
        self,
        inner_diameter: float,
        main_length: float = 0.0,
        branch_length: float = 0.0,
        wall_thickness: float = 2.0,
    ) -> dict[str, Any]:
        """Create a T-junction pipe fitting.

        A straight main pipe with a perpendicular branch. The main pipe
        runs along the Z axis, branch extends along X.

        Args:
            inner_diameter: Inner bore diameter in mm.
            main_length: Main pipe total length in mm (0 = auto 4x diameter).
            branch_length: Branch length in mm (0 = auto 2x diameter).
            wall_thickness: Wall thickness in mm.

        Returns:
            Dict with part_id.
        """
        violations = self.validate_constraints({"wall_thickness": wall_thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        if main_length <= 0:
            main_length = inner_diameter * 4
        if branch_length <= 0:
            branch_length = inner_diameter * 2

        outer_r = inner_diameter / 2 + wall_thickness
        inner_r = inner_diameter / 2

        # Main pipe along Z
        main_outer = Cylinder(outer_r, main_length)
        main_inner = Cylinder(inner_r, main_length + 1)

        # Branch along X
        branch_outer = Rot(0, 90, 0) * Pos(0, 0, branch_length / 2) * Cylinder(
            outer_r, branch_length
        )
        branch_inner = Rot(0, 90, 0) * Pos(0, 0, branch_length / 2) * Cylinder(
            inner_r, branch_length + 1
        )

        result = (main_outer + branch_outer) - main_inner - branch_inner

        part_id = register_part(result)
        return {
            "part_id": part_id,
            "type": "tee",
            "inner_diameter": inner_diameter,
            "main_length": main_length,
            "branch_length": branch_length,
            "wall_thickness": wall_thickness,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def create_reducer(
        self,
        large_diameter: float,
        small_diameter: float,
        length: float = 0.0,
        wall_thickness: float = 2.0,
    ) -> dict[str, Any]:
        """Create a pipe reducer (diameter transition).

        A conical transition from one pipe diameter to another.

        Args:
            large_diameter: Larger inner diameter in mm.
            small_diameter: Smaller inner diameter in mm.
            length: Transition length in mm (0 = auto).
            wall_thickness: Wall thickness in mm.

        Returns:
            Dict with part_id.
        """
        violations = self.validate_constraints({"wall_thickness": wall_thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        if length <= 0:
            length = abs(large_diameter - small_diameter) * 2

        from build123d import Cone
        large_outer_r = large_diameter / 2 + wall_thickness
        small_outer_r = small_diameter / 2 + wall_thickness
        large_inner_r = large_diameter / 2
        small_inner_r = small_diameter / 2

        outer = Cone(large_outer_r, small_outer_r, length)
        inner = Cone(large_inner_r, small_inner_r, length + 1)
        result = outer - inner

        part_id = register_part(result)
        return {
            "part_id": part_id,
            "type": "reducer",
            "large_diameter": large_diameter,
            "small_diameter": small_diameter,
            "length": length,
            "wall_thickness": wall_thickness,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }

    def create_flange(
        self,
        inner_diameter: float,
        flange_diameter: float = 0.0,
        flange_thickness: float = 4.0,
        pipe_length: float = 20.0,
        wall_thickness: float = 2.0,
        bolt_count: int = 4,
        bolt_diameter: float = 4.0,
    ) -> dict[str, Any]:
        """Create a pipe flange for bolted connections.

        A short pipe section with a flat mounting flange and bolt holes.

        Args:
            inner_diameter: Inner bore diameter in mm.
            flange_diameter: Outer flange diameter in mm (0 = auto).
            flange_thickness: Flange plate thickness in mm.
            pipe_length: Length of pipe stub in mm.
            wall_thickness: Pipe wall thickness in mm.
            bolt_count: Number of bolt holes (equally spaced).
            bolt_diameter: Bolt hole diameter in mm.

        Returns:
            Dict with part_id.
        """
        violations = self.validate_constraints({"wall_thickness": wall_thickness})
        if violations:
            raise ValueError(f"Constraint violations: {violations}")

        outer_r = inner_diameter / 2 + wall_thickness
        inner_r = inner_diameter / 2
        if flange_diameter <= 0:
            flange_diameter = inner_diameter + wall_thickness * 2 + bolt_diameter * 2 + 10

        flange_r = flange_diameter / 2

        # Pipe stub
        pipe = Cylinder(outer_r, pipe_length)
        bore = Cylinder(inner_r, pipe_length + flange_thickness + 1)

        # Flange plate at bottom
        flange = Pos(0, 0, -(pipe_length + flange_thickness) / 2) * Cylinder(
            flange_r, flange_thickness
        )

        result = pipe + flange - bore

        # Bolt holes
        bolt_circle_r = (flange_r + outer_r) / 2
        for i in range(bolt_count):
            angle = 2 * math.pi * i / bolt_count
            bx = bolt_circle_r * math.cos(angle)
            by = bolt_circle_r * math.sin(angle)
            bz = -(pipe_length + flange_thickness) / 2
            bolt_hole = Pos(bx, by, bz) * Cylinder(
                bolt_diameter / 2, flange_thickness + 1
            )
            result = result - bolt_hole

        part_id = register_part(result)
        return {
            "part_id": part_id,
            "type": "flange",
            "inner_diameter": inner_diameter,
            "flange_diameter": flange_diameter,
            "bolt_count": bolt_count,
            "bolt_diameter": bolt_diameter,
            "volume_mm3": round(result.volume, 4),
            "bounding_box": get_bbox_dict(result),
        }
