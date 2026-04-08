# Example: Raspberry Pi 5 Case

## User Prompt

> "Design a case for a Raspberry Pi 5 with USB-C and HDMI port cutouts, ventilation on top, and M2.5 screw posts."

## Agent Workflow

### 1. Load the enclosure skill and check standards
```
→ load_skill("enclosure-v1")
→ Read b10://standards/ports/USB-C      → {width: 9.0, height: 3.3}
→ Read b10://standards/ports/HDMI-Micro  → {width: 6.4, height: 2.8}
→ Read b10://standards/screws/M2.5       → {clearance_hole: 2.9}
→ Read b10://materials/PETG              → good for enclosures
```

### 2. Create the base enclosure
```
→ create_box(92, 62, 28)                  # PCB 85x56 + 3mm clearance each side + wall
→ shell(part_id, thickness=2.0)           # Hollow it out
→ fillet(part_id, radius=2.0)             # Round external edges
```

### 3. Add port cutouts (south face)
```
→ add_hole(part_id, diameter=9.0, depth=3.0, face="front", offset_x=15)    # USB-C power
→ add_slot(part_id, length=6.4, width=2.8, depth=3.0, face="front", ...)   # HDMI-Micro x2
```

### 4. Add ventilation on top
```
→ sketch_slot(length=40, width=2.0)
→ linear_pattern(slot_id, direction="Y", spacing=4, count=8)
→ boolean_subtract(base_id, vent_pattern_id)
```

### 5. Add M2.5 screw posts
```
→ create_cylinder(radius=3.0, height=4.0)   # Boss OD=6mm
→ add_hole(boss_id, diameter=2.5, depth=4.0) # M2.5 clearance
# Place at Pi mounting hole positions: (3.5, 3.5), (3.5, 52.5), (61.5, 3.5), (61.5, 52.5)
```

### 6. Create matching lid
```
→ create_box(92, 62, 4)
→ fillet(lid_id, radius=2.0)
```

### 7. Validate and export
```
→ validate_printability(base_id, technology="FDM")   → PASS
→ validate_printability(lid_id, technology="FDM")     → PASS
→ export_step(base_id, "rpi5_case_base.step")
→ export_step(lid_id, "rpi5_case_lid.step")
→ export_stl(base_id, "rpi5_case_base.stl")
→ export_stl(lid_id, "rpi5_case_lid.stl")
```

## Result

Two production-ready files in the workspace, ready for slicing in Cura/PrusaSlicer. Print in PETG for durability.
