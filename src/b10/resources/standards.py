"""Standard dimensions library for B-10.

Reference data for common standards: screws, ports, bearings, pipes.
"""

from __future__ import annotations

from typing import Any

# ---------------------------------------------------------------------------
# Metric screw standards (ISO 4762 / DIN 912 socket head cap screws)
# ---------------------------------------------------------------------------

SCREWS: dict[str, dict[str, Any]] = {
    "M2": {
        "thread_diameter_mm": 2.0,
        "pitch_mm": 0.4,
        "head_diameter_mm": 3.8,
        "head_height_mm": 2.0,
        "socket_size_mm": 1.5,
        "clearance_hole_mm": 2.4,
        "close_fit_hole_mm": 2.2,
        "tap_drill_mm": 1.6,
        "heat_insert_hole_mm": 3.2,
    },
    "M2.5": {
        "thread_diameter_mm": 2.5,
        "pitch_mm": 0.45,
        "head_diameter_mm": 4.5,
        "head_height_mm": 2.5,
        "socket_size_mm": 2.0,
        "clearance_hole_mm": 2.9,
        "close_fit_hole_mm": 2.7,
        "tap_drill_mm": 2.05,
        "heat_insert_hole_mm": 3.6,
    },
    "M3": {
        "thread_diameter_mm": 3.0,
        "pitch_mm": 0.5,
        "head_diameter_mm": 5.5,
        "head_height_mm": 3.0,
        "socket_size_mm": 2.5,
        "clearance_hole_mm": 3.4,
        "close_fit_hole_mm": 3.2,
        "tap_drill_mm": 2.5,
        "heat_insert_hole_mm": 4.0,
    },
    "M4": {
        "thread_diameter_mm": 4.0,
        "pitch_mm": 0.7,
        "head_diameter_mm": 7.0,
        "head_height_mm": 4.0,
        "socket_size_mm": 3.0,
        "clearance_hole_mm": 4.5,
        "close_fit_hole_mm": 4.3,
        "tap_drill_mm": 3.3,
        "heat_insert_hole_mm": 5.3,
    },
    "M5": {
        "thread_diameter_mm": 5.0,
        "pitch_mm": 0.8,
        "head_diameter_mm": 8.5,
        "head_height_mm": 5.0,
        "socket_size_mm": 4.0,
        "clearance_hole_mm": 5.5,
        "close_fit_hole_mm": 5.3,
        "tap_drill_mm": 4.2,
        "heat_insert_hole_mm": 6.4,
    },
    "M6": {
        "thread_diameter_mm": 6.0,
        "pitch_mm": 1.0,
        "head_diameter_mm": 10.0,
        "head_height_mm": 6.0,
        "socket_size_mm": 5.0,
        "clearance_hole_mm": 6.6,
        "close_fit_hole_mm": 6.4,
        "tap_drill_mm": 5.0,
        "heat_insert_hole_mm": 8.0,
    },
    "M8": {
        "thread_diameter_mm": 8.0,
        "pitch_mm": 1.25,
        "head_diameter_mm": 13.0,
        "head_height_mm": 8.0,
        "socket_size_mm": 6.0,
        "clearance_hole_mm": 9.0,
        "close_fit_hole_mm": 8.4,
        "tap_drill_mm": 6.75,
        "heat_insert_hole_mm": 10.0,
    },
    "M10": {
        "thread_diameter_mm": 10.0,
        "pitch_mm": 1.5,
        "head_diameter_mm": 16.0,
        "head_height_mm": 10.0,
        "socket_size_mm": 8.0,
        "clearance_hole_mm": 11.0,
        "close_fit_hole_mm": 10.5,
        "tap_drill_mm": 8.5,
        "heat_insert_hole_mm": 12.0,
    },
}

# ---------------------------------------------------------------------------
# Port / connector cutout dimensions
# ---------------------------------------------------------------------------

PORTS: dict[str, dict[str, Any]] = {
    "USB-C": {
        "width_mm": 9.0,
        "height_mm": 3.3,
        "depth_mm": 7.5,
        "corner_radius_mm": 1.0,
        "notes": "Add 0.5mm clearance on each side for tolerance",
    },
    "USB-A": {
        "width_mm": 12.0,
        "height_mm": 4.5,
        "depth_mm": 14.0,
        "corner_radius_mm": 0.5,
        "notes": "Standard USB Type-A receptacle",
    },
    "USB-Micro": {
        "width_mm": 7.8,
        "height_mm": 2.7,
        "depth_mm": 5.6,
        "corner_radius_mm": 0.3,
        "notes": "Micro-USB B connector",
    },
    "HDMI-A": {
        "width_mm": 15.0,
        "height_mm": 5.5,
        "depth_mm": 11.0,
        "corner_radius_mm": 0.5,
        "notes": "Full-size HDMI Type-A",
    },
    "HDMI-Mini": {
        "width_mm": 11.2,
        "height_mm": 3.2,
        "depth_mm": 8.5,
        "corner_radius_mm": 0.3,
        "notes": "Mini HDMI Type-C connector",
    },
    "HDMI-Micro": {
        "width_mm": 6.4,
        "height_mm": 2.8,
        "depth_mm": 6.5,
        "corner_radius_mm": 0.3,
        "notes": "Micro HDMI Type-D connector",
    },
    "Micro-SD": {
        "width_mm": 12.0,
        "height_mm": 1.5,
        "depth_mm": 12.0,
        "corner_radius_mm": 0.0,
        "notes": "Micro SD card slot opening",
    },
    "SD-Card": {
        "width_mm": 24.5,
        "height_mm": 2.5,
        "depth_mm": 32.0,
        "corner_radius_mm": 1.0,
        "notes": "Full-size SD card slot",
    },
    "3.5mm_Audio": {
        "diameter_mm": 6.5,
        "depth_mm": 14.0,
        "shape": "circular",
        "notes": "3.5mm TRS/TRRS audio jack",
    },
    "Barrel_Jack_5521": {
        "diameter_mm": 8.0,
        "depth_mm": 11.0,
        "shape": "circular",
        "notes": "5.5x2.1mm barrel jack (most common DC power)",
    },
    "Barrel_Jack_5525": {
        "diameter_mm": 8.0,
        "depth_mm": 11.0,
        "shape": "circular",
        "notes": "5.5x2.5mm barrel jack",
    },
    "RJ45": {
        "width_mm": 16.0,
        "height_mm": 13.5,
        "depth_mm": 21.0,
        "corner_radius_mm": 0.5,
        "notes": "Ethernet RJ45 jack",
    },
    "DB9": {
        "width_mm": 31.0,
        "height_mm": 12.5,
        "depth_mm": 12.0,
        "corner_radius_mm": 0.0,
        "shape": "D-sub",
        "notes": "DB9 serial connector",
    },
    "Power_Switch_KCD1": {
        "width_mm": 13.0,
        "height_mm": 8.0,
        "corner_radius_mm": 1.5,
        "notes": "KCD1 rocker switch cutout",
    },
    "IEC_C14": {
        "width_mm": 27.5,
        "height_mm": 20.0,
        "depth_mm": 26.0,
        "corner_radius_mm": 2.0,
        "notes": "IEC C14 inlet (standard PC power connector)",
    },
    "SMA_Connector": {
        "diameter_mm": 6.5,
        "depth_mm": 10.0,
        "shape": "circular",
        "notes": "SMA antenna connector",
    },
}

# ---------------------------------------------------------------------------
# Common ball bearing dimensions (metric, sealed)
# ---------------------------------------------------------------------------

BEARINGS: dict[str, dict[str, Any]] = {
    "608": {
        "bore_mm": 8.0,
        "od_mm": 22.0,
        "width_mm": 7.0,
        "notes": "Most common bearing (skateboards, 3D printers)",
    },
    "623": {
        "bore_mm": 3.0,
        "od_mm": 10.0,
        "width_mm": 4.0,
        "notes": "Small bearing, common in 3D printers",
    },
    "624": {
        "bore_mm": 4.0,
        "od_mm": 13.0,
        "width_mm": 5.0,
        "notes": "Common in small mechanisms",
    },
    "625": {
        "bore_mm": 5.0,
        "od_mm": 16.0,
        "width_mm": 5.0,
        "notes": "Common in 3D printer V-slot wheels",
    },
    "626": {
        "bore_mm": 6.0,
        "od_mm": 19.0,
        "width_mm": 6.0,
        "notes": "Medium small bearing",
    },
    "6000": {
        "bore_mm": 10.0,
        "od_mm": 26.0,
        "width_mm": 8.0,
        "notes": "General purpose",
    },
    "6001": {
        "bore_mm": 12.0,
        "od_mm": 28.0,
        "width_mm": 8.0,
        "notes": "General purpose",
    },
    "6200": {
        "bore_mm": 10.0,
        "od_mm": 30.0,
        "width_mm": 9.0,
        "notes": "Light series, higher load than 6000",
    },
    "6201": {
        "bore_mm": 12.0,
        "od_mm": 32.0,
        "width_mm": 10.0,
        "notes": "Light series",
    },
    "F623": {
        "bore_mm": 3.0,
        "od_mm": 10.0,
        "width_mm": 4.0,
        "flange_od_mm": 11.5,
        "notes": "Flanged version of 623",
    },
    "F625": {
        "bore_mm": 5.0,
        "od_mm": 16.0,
        "width_mm": 5.0,
        "flange_od_mm": 18.0,
        "notes": "Flanged version of 625",
    },
}

# ---------------------------------------------------------------------------
# Pipe standards (metric and common fractional)
# ---------------------------------------------------------------------------

PIPES: dict[str, dict[str, Any]] = {
    "6mm_metric": {"od_mm": 6.0, "id_mm": 4.0, "wall_mm": 1.0, "standard": "metric"},
    "8mm_metric": {"od_mm": 8.0, "id_mm": 6.0, "wall_mm": 1.0, "standard": "metric"},
    "10mm_metric": {"od_mm": 10.0, "id_mm": 8.0, "wall_mm": 1.0, "standard": "metric"},
    "12mm_metric": {"od_mm": 12.0, "id_mm": 10.0, "wall_mm": 1.0, "standard": "metric"},
    "16mm_metric": {"od_mm": 16.0, "id_mm": 13.0, "wall_mm": 1.5, "standard": "metric"},
    "20mm_metric": {"od_mm": 20.0, "id_mm": 16.0, "wall_mm": 2.0, "standard": "metric"},
    "25mm_metric": {"od_mm": 25.0, "id_mm": 21.0, "wall_mm": 2.0, "standard": "metric"},
    "32mm_metric": {"od_mm": 32.0, "id_mm": 28.0, "wall_mm": 2.0, "standard": "metric"},
    "1/4_npt": {"od_mm": 13.72, "id_mm": 9.24, "wall_mm": 2.24, "standard": "NPT"},
    "3/8_npt": {"od_mm": 17.15, "id_mm": 12.52, "wall_mm": 2.31, "standard": "NPT"},
    "1/2_npt": {"od_mm": 21.34, "id_mm": 15.80, "wall_mm": 2.77, "standard": "NPT"},
    "3/4_npt": {"od_mm": 26.67, "id_mm": 20.93, "wall_mm": 2.87, "standard": "NPT"},
    "1_npt": {"od_mm": 33.40, "id_mm": 26.64, "wall_mm": 3.38, "standard": "NPT"},
}


# ---------------------------------------------------------------------------
# Lookup functions
# ---------------------------------------------------------------------------


def get_screw(screw_type: str) -> dict[str, Any] | None:
    return SCREWS.get(screw_type)


def get_port(port_type: str) -> dict[str, Any] | None:
    return PORTS.get(port_type)


def get_bearing(bearing_type: str) -> dict[str, Any] | None:
    return BEARINGS.get(bearing_type)


def get_pipe(pipe_standard: str) -> dict[str, Any] | None:
    return PIPES.get(pipe_standard)


def list_screws() -> list[str]:
    return list(SCREWS.keys())


def list_ports() -> list[str]:
    return list(PORTS.keys())


def list_bearings() -> list[str]:
    return list(BEARINGS.keys())


def list_pipes() -> list[str]:
    return list(PIPES.keys())
