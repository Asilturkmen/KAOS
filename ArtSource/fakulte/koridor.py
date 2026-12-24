"""plan.py'deki koridor parçalarını tek dış çizgide birleştirir (python, shapely gerekir). Plan değişince çalıştır -> koridor.json"""
import json, os
import plan as F
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
r = []
for k in range(3):
    g = unary_union([Polygon(p).buffer(.012, join_style=2) for p in F.KORIDOR[k]]).buffer(-.012, join_style=2).simplify(.02); assert g.geom_type == "Polygon"; g = orient(g); r.append([[[round(x, 3), round(y, 3)] for x, y in c.coords[:-1]] for c in (g.exterior, *g.interiors)])
json.dump(r, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "koridor.json"), "w")); print([[len(c) for c in k] for k in r])
