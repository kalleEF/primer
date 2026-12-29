import sys; sys.path.insert(0, "/home/claude/work/v16/lib")
from edit import edit
edit("/home/claude/work/v16/p/osp/toy.html", [
 ("const besideMap = [[10, 5, \"start\"], [10, 5, \"start\"], [-9, -5, \"end\"], [-9, -5, \"end\"], [-9, -6, \"end\"], [10, 5, \"start\"], [-9, -5, \"end\"], [-10, 5, \"end\"]];",
  "const besideMap = [[10, 5, \"start\"], [10, 5, \"start\"], [-9, 13, \"end\"], [-9, 0, \"end\"], [-9, -9, \"end\"], [10, 5, \"start\"], [-9, -5, \"end\"], [-10, 5, \"end\"]];\n  const besideLink = [[9, 5, \"start\"], [9, -9, \"start\"], [-8, 15, \"end\"], [-8, 15, \"end\"], [-9, 7, \"end\"], [8, 17, \"start\"], [-7, 19, \"end\"], [6, -10, \"middle\"]];"),
 ("    const high = k === 1 || k === 4 || k === 7;\n    link.text(place[k], poor[k], name, { dx: place[k] > 90 ? -4 : place[k] < 4 ? 8 : 6, dy: high ? -10 : k === 0 ? 5 : 18, anchor: place[k] > 90 ? \"end\" : \"start\" });",
  "    const [dx, dy, anchor] = besideLink[k];\n    link.text(place[k], poor[k], name, { dx: place[k] > 90 ? 0 : dx, dy, anchor: place[k] > 90 ? \"end\" : anchor });"),
])
