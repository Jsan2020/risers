// n risers packed as the case holds them: plate on plate, each shifted stack_step along y (see case/case_v1.scad).
n = 30; step = 3.6; t = 2.24;
for (i = [0 : n - 1]) translate([0, i * step, i * t]) color([0.88, 0.88, 0.88]) import("../../bedrock-v1/bedrock_v1_flat_riser.stl");
