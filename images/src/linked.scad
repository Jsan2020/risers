// n risers linked in use, front riser first.
include <pose.scad>
n = 3;
for (i = [0 : n - 1]) riser_at(chain(i, n));

