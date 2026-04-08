# Example: Pipe Adapter

## User Prompt

> "Create an adapter that connects a 20mm metric pipe to a 25mm metric pipe. It should be 40mm long with a smooth transition."

## Agent Workflow

### 1. Check pipe standards
```
→ Read b10://standards/pipes/20mm_metric  → {od: 20.0, id: 16.0}
→ Read b10://standards/pipes/25mm_metric  → {od: 25.0, id: 21.0}
```

### 2. Create the adapter using loft
```
# Outer shell: loft from 25mm circle to 20mm circle
→ sketch_circle(radius=12.5)              # 25mm OD end
→ sketch_circle(radius=10.0)              # 20mm OD end
→ loft(sketch1_id, sketch2_id, height=40) # Smooth transition

# Inner bore: loft from 21mm to 16mm
→ sketch_circle(radius=10.5)              # 25mm ID end
→ sketch_circle(radius=8.0)               # 20mm ID end
→ loft(inner1_id, inner2_id, height=40)

# Subtract inner from outer
→ boolean_subtract(outer_id, inner_id)
```

### 3. Add features
```
→ fillet(adapter_id, radius=0.5)          # Smooth edges
→ chamfer(adapter_id, distance=1.0)       # Entry chamfers on both ends
```

### 4. Validate and export
```
→ validate_printability(adapter_id, technology="FDM")
→ Read b10://materials/PETG               # Water-resistant material
→ export_step(adapter_id, "pipe_adapter_20_25.step")
→ export_stl(adapter_id, "pipe_adapter_20_25.stl")
→ export_3mf(adapter_id, "pipe_adapter_20_25.3mf", material="PETG")
```

## Result

A smooth pipe adapter with correct inner and outer diameters for both pipe sizes. Print in PETG for water resistance, 100% infill for pressure.
