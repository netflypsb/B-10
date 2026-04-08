"""Tests for B-10 standards library."""

from __future__ import annotations

from b10.resources.standards import (
    BEARINGS,
    PIPES,
    PORTS,
    SCREWS,
    get_bearing,
    get_pipe,
    get_port,
    get_screw,
    list_bearings,
    list_pipes,
    list_ports,
    list_screws,
)


class TestScrews:
    def test_m3_dimensions(self):
        m3 = get_screw("M3")
        assert m3 is not None
        assert m3["thread_diameter_mm"] == 3.0
        assert m3["clearance_hole_mm"] == 3.4
        assert m3["heat_insert_hole_mm"] == 4.0

    def test_m5_dimensions(self):
        m5 = get_screw("M5")
        assert m5 is not None
        assert m5["thread_diameter_mm"] == 5.0

    def test_unknown_screw(self):
        assert get_screw("M99") is None

    def test_list_screws(self):
        result = list_screws()
        assert "M3" in result
        assert "M4" in result
        assert len(result) >= 8


class TestPorts:
    def test_usb_c(self):
        usbc = get_port("USB-C")
        assert usbc is not None
        assert usbc["width_mm"] == 9.0
        assert usbc["height_mm"] == 3.3

    def test_hdmi_a(self):
        hdmi = get_port("HDMI-A")
        assert hdmi is not None
        assert hdmi["width_mm"] == 15.0

    def test_rj45(self):
        rj = get_port("RJ45")
        assert rj is not None
        assert rj["width_mm"] == 16.0

    def test_unknown_port(self):
        assert get_port("Thunderbolt99") is None

    def test_list_ports(self):
        result = list_ports()
        assert "USB-C" in result
        assert len(result) >= 10


class TestBearings:
    def test_608_bearing(self):
        b = get_bearing("608")
        assert b is not None
        assert b["bore_mm"] == 8.0
        assert b["od_mm"] == 22.0
        assert b["width_mm"] == 7.0

    def test_flanged_bearing(self):
        b = get_bearing("F625")
        assert b is not None
        assert "flange_od_mm" in b

    def test_list_bearings(self):
        result = list_bearings()
        assert "608" in result
        assert len(result) >= 8


class TestPipes:
    def test_metric_pipe(self):
        p = get_pipe("20mm_metric")
        assert p is not None
        assert p["od_mm"] == 20.0
        assert p["standard"] == "metric"

    def test_npt_pipe(self):
        p = get_pipe("1/2_npt")
        assert p is not None
        assert p["standard"] == "NPT"

    def test_list_pipes(self):
        result = list_pipes()
        assert len(result) >= 10
