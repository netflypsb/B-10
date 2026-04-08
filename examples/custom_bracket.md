# Example: Custom Mounting Bracket

## User Prompt

> "I need an L-shaped mounting bracket. The vertical plate is 60x40mm and the horizontal plate is 60x35mm, both 4mm thick. Add four M4 mounting holes and fillet the inner corner. Export as STEP and STL."

## Agent Workflow

### 1. Check screw dimensions
```
→ Read b10://standards/screws/M4  → {clearance_hole: 4.5, head_diameter: 7.0}
```

### 2. Create the L-bracket body
```
→ create_box(60, 4, 40)                    # Vertical plate
→ create_box(60, 35, 4)                    # Horizontal plate
→ move(horizontal_id, y=0, z=0)            # Position at base
→ boolean_union(vertical_id, horizontal_id) # Join into L-shape
→ fillet(union_id, radius=4.0)             # Fillet inner corner
```

### 3. Add M4 mounting holes
```
# Vertical plate holes (2)
→ add_hole(bracket_id, diameter=4.5, depth=4, face="front", offset_x=15, offset_z=20)
→ add_hole(bracket_id, diameter=4.5, depth=4, face="front", offset_x=45, offset_z=20)

# Horizontal plate holes (2)
→ add_hole(bracket_id, diameter=4.5, depth=4, face="bottom", offset_x=15, offset_y=17)
→ add_hole(bracket_id, diameter=4.5, depth=4, face="bottom", offset_x=45, offset_y=17)
```

### 4. Validate and export
```
→ validate_printability(bracket_id, technology="FDM")
→ get_print_report(bracket_id, technology="FDM")
→ export_step(bracket_id, "l_bracket_m4.step")
→ export_stl(bracket_id, "l_bracket_m4.stl")
```

## Result

A printable L-bracket with proper clearance holes for M4 bolts. Print with the vertical plate facing up for best layer adhesion at the corner joint.
