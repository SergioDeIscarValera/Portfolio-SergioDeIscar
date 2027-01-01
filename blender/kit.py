"""Faceted modelling helpers: every solid is flat shaded and carries one flat colour."""

import math

import bmesh
import bpy
from mathutils import Matrix, Vector

PALETTE = {
    "gold": "#f1c32d", "gold_dim": "#b98f1c", "red": "#c2152f", "ink": "#12110f", "cream": "#efe7d6",
    "suit": "#131215", "suit_light": "#201f23", "shirt": "#f4f0e6", "shoe": "#0c0b0a",
    "wall": "#4a5a3c", "wall_dark": "#37452e", "trim": "#e6d9a8", "door": "#dccf98", "ceiling": "#c9bd8d",
    "floor": "#6b4a2e", "floor_dark": "#553a24", "hall": "#4b3f35", "hall_floor": "#7a2f2a", "wood": "#a8571c", "wood_dark": "#6b3511",
    "kitchen": "#b98d63", "tile": "#d8cba4", "fridge": "#efe4c0", "chrome": "#b9b6ac", "black": "#0d0c0b",
    "denim": "#3f5a78", "denim_dark": "#2f4560", "pig": "#e79a92", "pig_dark": "#c96f6c", "purple": "#5b3f92", "tomato": "#d8392b",
    "leaf": "#3f7a35", "cloud": "#e9eef0", "cloud_dark": "#b4c3cc", "shirt_teal": "#2f7f86", "khaki": "#a08a5c",
    "chair": "#a98f5a", "sofa": "#7d5a34", "sofa_dark": "#5f4326", "bun": "#d98f3a", "meat": "#5a2d18", "lettuce": "#6da03a", "cheese": "#f2b632",
    "paper": "#e6d27a", "cup": "#f3ead8", "cup_stripe": "#a03a86", "blind": "#d59a2b", "sky": "#cfe0ee", "glow": "#ffd24a",
    "navy": "#1f2b47", "navy_light": "#2e3d61", "wallpaper": "#e3d9b4", "leaves": "#5c8a3c", "terracotta": "#c4633a", "steel": "#c9c5b8",
    "bowl_green": "#5fae7c", "beam": "#1d2c5e", "beam_dark": "#111a3b", "neon": "#4f7dff", "lamp": "#fff1cf", "stone": "#8d7a62", "stone_dark": "#6a5a48",
    "bar": "#7a1f1c", "crowd": "#1c1720", "crowd_red": "#4a1a1f", "stage": "#e0d3b2", "stage_dark": "#3a3230", "bamboo": "#c79a55", "panel": "#c9a468",
    "asphalt": "#4c4844", "lane": "#e9d9a0", "vinyl": "#d8c7a0", "vinyl_dark": "#b39f76", "dash": "#5a2320", "verge": "#a99a5e", "palm": "#5f7d36",
    "shelf": "#4b3a28", "shelf_dark": "#33271b", "shop": "#54492f", "glass": "#9fc0b4", "neon_green": "#67f08a", "neon_red": "#ff4a5e",
    "panelling": "#a5652a", "panelling_dark": "#7f4a1c", "crust": "#c98a3c", "crumb": "#f0d59a", "formica": "#d9cfa8",
    "plaster": "#e8e2d2", "chair_stripe": "#d9cfb6", "bottle": "#3d6b4a",
    "sweater": "#cf6a1c", "haze": "#9db38f", "hill": "#4f6b45", "hill_dark": "#36502f", "pool": "#3f9fc4", "pool_light": "#7cc6dd", "carrot": "#e8742a", "mane": "#4f2a14",
}


def linear(hex_colour):
    channels = [int(hex_colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels] + [1.0]


def material(name):
    found = bpy.data.materials.get(name)
    if found:
        return found
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    shader = next(n for n in made.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = linear(PALETTE[name])
    shader.inputs["Roughness"].default_value = 1.0
    return made


class Part:
    """One animated node: geometry sorted by colour, joined into a single object."""

    def __init__(self, name, at=(0, 0, 0), turn=0.0, parent=None):
        self.name, self.at, self.turn, self.parent = name, at, turn, parent
        self.solids = {}

    def mesh(self, colour):
        return self.solids.setdefault(colour, bmesh.new())

    def _add(self, colour, solid, matrix=None):
        if matrix:
            solid.transform(matrix)
        solid.normal_update()  # `recalc_face_normals` reads them, and a turned solid keeps the old ones.
        bmesh.ops.recalc_face_normals(solid, faces=solid.faces)
        scratch = bpy.data.meshes.new("scratch")
        solid.to_mesh(scratch)
        solid.free()
        self.mesh(colour).from_mesh(scratch)
        bpy.data.meshes.remove(scratch)

    def box(self, colour, size, at=(0, 0, 0), bevel=0.0, turn=(0, 0, 0)):
        solid = bmesh.new()
        bmesh.ops.create_cube(solid, size=1, matrix=Matrix.Diagonal((*size, 1)))
        if bevel:
            # A bevel over half of the thinnest side folds the box through itself.
            bmesh.ops.bevel(solid, geom=solid.edges[:], offset=min(bevel, min(size) * .3), segments=1, affect="EDGES")
        self._add(colour, solid, placed(at, turn))

    def cylinder(self, colour, r1, r2, height, at=(0, 0, 0), sides=10, turn=(0, 0, 0)):
        solid = bmesh.new()
        bmesh.ops.create_cone(solid, cap_ends=True, segments=sides, radius1=r1, radius2=r2, depth=height)
        self._add(colour, solid, placed(at, turn))

    def ball(self, colour, radius, at=(0, 0, 0), scale=(1, 1, 1), detail=1, turn=(0, 0, 0)):
        solid = bmesh.new()
        bmesh.ops.create_icosphere(solid, subdivisions=detail, radius=radius)
        solid.transform(Matrix.Diagonal((*scale, 1)))
        self._add(colour, solid, placed(at, turn))

    def hull(self, colour, points, mirror=False):
        if mirror:
            points = list(points) + [(-x, y, z) for x, y, z in points if x]
        solid = bmesh.new()
        verts = [solid.verts.new(p) for p in points]
        bmesh.ops.convex_hull(solid, input=verts)
        bmesh.ops.delete(solid, geom=[v for v in solid.verts if not v.link_faces], context="VERTS")
        self._add(colour, solid)

    def pair(self, colour, points):
        """The same hull on both sides of the face."""
        self.hull(colour, points)
        self.hull(colour, [(-x, y, z) for x, y, z in points])

    def patch(self, colour, skull, outline, lift, back=0.0):
        """Paints a convex outline, seen from the front as (x, z), on both sides of a mirrored hull: it lies on the skin wherever that bends."""
        for side in (-1, 1):
            solid = bmesh.new()
            for x, y, z in list(skull) + [(-x, y, z) for x, y, z in skull if x]:
                solid.verts.new((x, y, z))
            bmesh.ops.convex_hull(solid, input=solid.verts[:])
            bmesh.ops.delete(solid, geom=[v for v in solid.verts if not v.link_faces], context="VERTS")
            middle = sum((v.co for v in solid.verts), Vector()) / len(solid.verts)
            for v in solid.verts:
                v.co += (v.co - middle).normalized() * lift
            points = [Vector((side * x, 0, z)) for x, z in outline]
            heart = sum(points, Vector()) / len(points)
            cuts = [(Vector((0, back, 0)), Vector((0, 1, 0)))]
            for a, b in zip(points, points[1:] + points[:1]):
                out = Vector((b.z - a.z, 0, a.x - b.x))
                cuts.append((a, out if out.dot(a - heart) > 0 else -out))
            for at, out in cuts:
                bmesh.ops.bisect_plane(solid, geom=solid.verts[:] + solid.edges[:] + solid.faces[:], plane_co=at, plane_no=out, clear_outer=True)
                bmesh.ops.holes_fill(solid, edges=[e for e in solid.edges if e.is_boundary])
            self._add(colour, solid)

    def plate(self, colour, outline, thick, axis="x"):
        """An outline given as (depth, height), given a thickness across `axis`."""
        solid = bmesh.new()
        half = thick / 2
        put = (lambda a, b, t: (t, a, b)) if axis == "x" else (lambda a, b, t: (a, t, b))
        front = [solid.verts.new(put(a, b, -half)) for a, b in outline]
        back = [solid.verts.new(put(a, b, half)) for a, b in outline]
        solid.faces.new(front)
        solid.faces.new(reversed(back))
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            solid.faces.new((front[i], back[i], back[j], front[j]))
        bmesh.ops.triangulate(solid, faces=[f for f in solid.faces if len(f.verts) > 4])
        self._add(colour, solid)

    def loft(self, colour, rings, sides=12, power=2.8):
        """Rings of (x, y, z, half width, half depth), joined bottom to top."""
        solid = bmesh.new()
        rows = []
        for x, y, z, rx, ry in rings:
            row = []
            for k in range(sides):
                a = 2 * math.pi * (k + 0.5) / sides
                c, s = math.cos(a), math.sin(a)
                row.append(solid.verts.new((
                    x + rx * math.copysign(abs(c) ** (2 / power), c), y + ry * math.copysign(abs(s) ** (2 / power), s), z)))
            rows.append(row)
        for low, high in zip(rows, rows[1:]):
            for k in range(sides):
                solid.faces.new((low[k], low[(k + 1) % sides], high[(k + 1) % sides], high[k]))
        solid.faces.new(reversed(rows[0]))
        solid.faces.new(rows[-1])
        self._add(colour, solid)

    def tube(self, colour, points, radii, sides=8):
        for a, b, ra, rb in zip(points, points[1:], radii, radii[1:]):
            a, b = Vector(a), Vector(b)
            solid = bmesh.new()
            bmesh.ops.create_cone(solid, cap_ends=True, segments=sides, radius1=ra, radius2=rb, depth=(b - a).length)
            aim = (b - a).to_track_quat("Z", "Y").to_matrix().to_4x4()
            self._add(colour, solid, Matrix.Translation((a + b) / 2) @ aim)

    def build(self):
        pieces = []
        for colour, solid in self.solids.items():
            mesh = bpy.data.meshes.new(f"{self.name}.{colour}")
            solid.to_mesh(mesh)
            solid.free()
            mesh.materials.append(material(colour))
            piece = bpy.data.objects.new(mesh.name, mesh)
            bpy.context.collection.objects.link(piece)
            pieces.append(piece)
        if not pieces:
            node = bpy.data.objects.new(self.name, None)
            bpy.context.collection.objects.link(node)
        else:
            bpy.ops.object.select_all(action="DESELECT")
            for piece in pieces:
                piece.select_set(True)
            bpy.context.view_layer.objects.active = pieces[0]
            if len(pieces) > 1:
                bpy.ops.object.join()
            node = bpy.context.view_layer.objects.active
            node.name = self.name
        node.location = self.at
        node.rotation_euler = (0, 0, self.turn)
        if self.parent:
            node.parent = self.parent
        return node


def export(out):
    triangles = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True, export_texcoords=False, export_animations=False, export_yup=True)
    print(f"BUILT {out}: {len(bpy.data.objects)} nodes, {triangles} triangles")


def placed(at, turn):
    spin = Matrix.Rotation(turn[2], 4, "Z") @ Matrix.Rotation(turn[1], 4, "Y") @ Matrix.Rotation(turn[0], 4, "X")
    return Matrix.Translation(at) @ spin
