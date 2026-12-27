"""Экспорт серий и персонажей в .blend: арматуры, меши на костях, ключи анимации, камера.

python3 studio/blender_export.py            — все серии + characters.blend + лист моделей
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

from characters import CHARS, draw_character
from core import FPS, H, ROOT, W, Frame, ell_pts, rect, text, xf
from episodes import ALL

U = 0.01  # пиксель сценария -> единица Blender
ASSETS = os.path.join(ROOT, "assets", "episodes")


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def material(hex_, alpha):
    name = f"flat_{hex_}_{int(alpha*100)}"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    rgb = tuple(lin(int(hex_[i:i+2], 16) / 255) for i in (1, 3, 5))
    m.diffuse_color = (*rgb, alpha)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    if alpha < 1:
        mix = nt.nodes.new("ShaderNodeMixShader")
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix.inputs["Fac"].default_value = alpha
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        m.blend_method = "BLEND"
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def clean(k):
    out = []
    for p in k:
        if not out or abs(out[-1][0]-p[0]) + abs(out[-1][1]-p[1]) > 0.15:
            out.append(p)
    if len(out) > 1 and abs(out[0][0]-out[-1][0]) + abs(out[0][1]-out[-1][1]) <= 0.15:
        out.pop()
    return out


def inside(pt, poly):
    x, y = pt
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            hit = not hit
    return hit


def fill_groups(contours):
    """Внешние контуры вместе с их отверстиями (буквы «О», «А», «Б»...)."""
    ks = [k for k in (clean(c) for c in contours) if len(k) > 2]
    if len(ks) < 2:
        return [[k] for k in ks]
    depth = [sum(inside(k[0], o) for j, o in enumerate(ks) if j != i) for i, k in enumerate(ks)]
    groups = {i: [k] for i, k in enumerate(ks) if depth[i] % 2 == 0}
    for i, k in enumerate(ks):
        if depth[i] % 2:
            for j in groups:
                if depth[j] == depth[i] - 1 and inside(k[0], ks[j]):
                    groups[j].append(k)
                    break
    return list(groups.values())


def mesh_from_shape(shape, offset, name):
    verts, faces, mats = [], [], []
    ox, oy = offset

    def add(pts, z, mi):
        base = len(verts)
        verts.extend((ox + x * U, oy - y * U, z) for x, y in pts)
        faces.append(list(range(base, base + len(pts))))
        mats.append(mi)

    slots = []
    if shape.fill:
        slots.append(material(shape.fill, shape.alpha))
        for group in fill_groups(shape.contours):
            base = len(verts)
            verts.extend((ox + x * U, oy - y * U, 0.0) for k in group for x, y in k)
            for tri in tessellate_polygon([[Vector((x, y, 0)) for x, y in k] for k in group]):
                faces.append([base + i for i in tri])
                mats.append(0)
    if shape.stroke and shape.width:
        si = len(slots)
        slots.append(material(shape.stroke, shape.alpha))
        r = shape.width / 2
        for k in shape.contours:
            n = len(k)
            for i in range(n if shape.closed else n - 1):
                (x0, y0), (x1, y1) = k[i], k[(i + 1) % n]
                ln = math.hypot(x1 - x0, y1 - y0)
                if ln < 0.01:
                    continue
                nx, ny = -(y1 - y0) / ln * r, (x1 - x0) / ln * r
                add([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], 0.0005, si)
            for i, (x, y) in enumerate(k):
                # круглые стыки только там, где контур заметно поворачивает (или на концах)
                if shape.closed or 0 < i < n - 1:
                    ax, ay = x - k[i-1][0], y - k[i-1][1]
                    bx, by = k[(i+1) % n][0] - x, k[(i+1) % n][1] - y
                    if abs(math.atan2(ax*by - ay*bx, ax*bx + ay*by)) < 0.25:
                        continue
                add(ell_pts(x, y, r, r, 6), 0.0006, si)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in slots:
        me.materials.append(m)
    for p, mi in zip(me.polygons, mats):
        p.material_index = mi
    me.update()
    return me


def pose_matrix(m):
    a, b, c, d, tx, ty = m
    return Matrix(((a, -c, 0, tx * U), (-b, d, 0, -ty * U), (0, 0, 1, 0), (0, 0, 0, 1)))


def curve(action, path, index, keys, constant=False, group=""):
    """keys: [(frame, value)] -> fcurve, повторы схлопываются."""
    out = []
    for i, (f, v) in enumerate(keys):
        if constant:
            if not out or out[-1][1] != v:
                out.append((f, v))
        else:
            if 0 < i < len(keys) - 1 and abs(keys[i-1][1] - v) < 1e-4 and abs(keys[i+1][1] - v) < 1e-4:
                continue
            out.append((f, v))
    fc = action.fcurves.new(path, index=index, action_group=group)
    fc.keyframe_points.add(len(out))
    co = []
    for f, v in out:
        co += [f, v]
    fc.keyframe_points.foreach_set("co", co)
    interp = 0 if constant else 1  # CONSTANT / LINEAR
    fc.keyframe_points.foreach_set("interpolation", [interp] * len(out))
    fc.update()


def build(frames, cams, markers, path, script_text=""):
    """frames: список Frame по кадрам (1..N)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y, sc.render.fps = W, H, FPS
    sc.frame_start, sc.frame_end = 1, len(frames)
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 8
    sc.cycles.use_denoising = False
    sc.cycles.transparent_max_bounces = 64
    sc.cycles.filter_width = 1.0
    sc.view_settings.view_transform = "Standard"

    bone_names, parents = {}, {}
    for fr in frames:
        for n, (m, par) in fr.bones.items():
            bone_names.setdefault(n, m)
            parents.setdefault(n, par)
    groups = {}
    for n in bone_names:
        key = n.split("/")[0]
        if key in ("prop", "fx", "set"):
            key = {"prop": "Props", "fx": "Effects", "set": "Set"}[key]
        groups.setdefault(key, []).append(n)

    arm_objs, rest = {}, {}
    for gname, bones in groups.items():
        arm = bpy.data.armatures.new(gname + "_rig")
        ob = bpy.data.objects.new(gname + "_rig", arm)
        sc.collection.objects.link(ob)
        ob.show_in_front = True
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        for n in bones:
            eb = arm.edit_bones.new(n[-63:])
            m = bone_names[n]
            eb.head = (m[4] * U, -m[5] * U, 0)
            eb.tail = (m[4] * U, -m[5] * U + 0.3, 0)
            rest[n] = Matrix.Translation(eb.head.copy())
        for n in bones:
            p = parents[n]
            if p in bones:
                arm.edit_bones[n[-63:]].parent = arm.edit_bones[p[-63:]]
        bpy.ops.object.mode_set(mode="OBJECT")
        arm_objs[gname] = ob

    group_of = {n: g for g, bs in groups.items() for n in bs}

    # позы
    for gname, bones in groups.items():
        ob = arm_objs[gname]
        ob.animation_data_create()
        action = bpy.data.actions.new(gname + "_anim")
        ob.animation_data.action = action
        for n in bones:
            tracks = [[] for _ in range(5)]  # x, y, rz, sx, sy
            prev_rz = 0.0
            for f, fr in enumerate(frames, 1):
                if n not in fr.bones:
                    continue
                m, par = fr.bones[n]
                P = pose_matrix(m)
                if par in group_of and group_of[par] == gname and par in fr.bones:
                    basis = (pose_matrix(fr.bones[par][0]) @ rest[par].inverted() @ rest[n]).inverted() @ P
                else:
                    basis = rest[n].inverted() @ P
                loc, rot, scl = basis.decompose()
                rz = rot.to_euler("XYZ").z
                while rz - prev_rz > math.pi:
                    rz -= 2 * math.pi
                while rz - prev_rz < -math.pi:
                    rz += 2 * math.pi
                prev_rz = rz
                for k, v in enumerate((loc.x, loc.y, rz, scl.x, scl.y)):
                    tracks[k].append((f, round(v, 5)))
            pb = ob.pose.bones[n[-63:]]
            pb.rotation_mode = "XYZ"
            base = f'pose.bones["{n[-63:]}"].'
            for k, (attr, idx) in enumerate((("location", 0), ("location", 1), ("rotation_euler", 2), ("scale", 0), ("scale", 1))):
                if tracks[k]:
                    curve(action, base + attr, idx, tracks[k], group=n[-63:])

    # меши: по одному на пару (элемент, фигура)
    visible, shapes = {}, {}
    for f, fr in enumerate(frames, 1):
        for order, (uid, sh, bone, _) in enumerate(fr.items):
            key = (uid, sh.key)
            visible.setdefault(key, {})[f] = order
            shapes[key] = (sh, bone)
    total = len(frames)
    for key, when in visible.items():
        sh, bone = shapes[key]
        r = rest[bone].translation
        name = f"{key[0]}.{key[1]}"[-63:]
        ob = bpy.data.objects.new(name, mesh_from_shape(sh, (r.x, r.y), name))
        sc.collection.objects.link(ob)
        ob.parent = arm_objs[group_of[bone]]
        vg = ob.vertex_groups.new(name=bone[-63:])
        vg.add(range(len(ob.data.vertices)), 1.0, "REPLACE")
        mod = ob.modifiers.new("rig", "ARMATURE")
        mod.object = ob.parent
        ob.animation_data_create()
        action = bpy.data.actions.new(name)
        ob.animation_data.action = action
        zs, hide, last = [], [], next(iter(when.values()))
        for f in range(1, total + 1):
            shown = f in when
            if shown:
                last = when[f]
            zs.append((f, round(last * 0.002, 4)))
            hide.append((f, 0.0 if shown else 1.0))
        if len(set(v for _, v in zs)) == 1:
            ob.location.z = zs[0][1]
        else:
            curve(action, "location", 2, zs, constant=True)
        if any(v for _, v in hide):
            curve(action, "hide_render", 0, hide, constant=True)
            curve(action, "hide_viewport", 0, hide, constant=True)

    cam = bpy.data.cameras.new("Camera")
    cam.type = "ORTHO"
    cam.sensor_fit = "VERTICAL"
    co = bpy.data.objects.new("Camera", cam)
    sc.collection.objects.link(co)
    sc.camera = co
    co.location.z = 100
    cam.clip_end = 500
    co.animation_data_create()
    a1 = bpy.data.actions.new("camera_move")
    co.animation_data.action = a1
    curve(a1, "location", 0, [(f, cx * U) for f, (cx, cy, z) in enumerate(cams, 1)])
    curve(a1, "location", 1, [(f, -cy * U) for f, (cx, cy, z) in enumerate(cams, 1)])
    cam.animation_data_create()
    a2 = bpy.data.actions.new("camera_zoom")
    cam.animation_data.action = a2
    curve(a2, "ortho_scale", 0, [(f, H / z * U) for f, (cx, cy, z) in enumerate(cams, 1)])
    for f, label in markers:
        sc.timeline_markers.new(label[:60], frame=f)
    if script_text:
        bpy.data.texts.new("script.txt").write(script_text)
    sc.frame_set(1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)


def export_episode(ep):
    frames, cams, markers, lines = [], [], [], []
    for si, s in enumerate(ep.shots):
        label = f"{si+1}. {s['line'][0]}: {s['line'][1]}" if s["line"] else f"{si+1}. {s['action']}"
        markers.append((len(frames) + 1, label))
        lines.append(f"{s['t0']:6.2f}s  {label}  [{s['action']}]")
        for i in range(s["n"]):
            fr, cam = ep.frame(si, i, True)
            frames.append(fr)
            cams.append(cam)
    out = os.path.join(ASSETS, ep.id)
    os.makedirs(out, exist_ok=True)
    build(frames, cams, markers, os.path.join(out, "scene.blend"), "\n".join(lines))
    print(ep.id, "blend ok", len(frames), flush=True)


def model_sheet_frame():
    """Все герои с четырёх ракурсов: спереди, 3/4, сбоку, сзади."""
    out = Frame()
    bg = out.bone("set/sheet", xf())
    out.add(bg, rect(-1500, -600, 4800, 3800, "#fff3dc", 0, None, 0))
    views = (("СПЕРЕДИ", 0.0, "front"), ("3/4", 0.5, "front"), ("СБОКУ", 1.0, "front"), ("СЗАДИ", 0.0, "back"))
    for row, cid in enumerate(CHARS):
        y = 560 + row * 640
        out.add(bg, rect(-700, y + 12, 3400, 10, "#e2c9a0", 4, None, 0), text(CHARS[cid]["name"], 64, "#2a1a1f", -420, y - 300, maxw=420))
        for col, (label, turn, view) in enumerate(views):
            st = dict(x=40 + col * 500, y=y, s=0.62, turn=turn, view=view, expr="happy" if col == 0 else "neutral")
            d = draw_character(cid, f"{cid}_{col}", st, 1.0)
            for part in (d["body"], d["arm_l"], d["arm_r"]):
                if part is not d["body"]:
                    hand, fingers = d["front_l" if part is d["arm_l"] else "front_r"]
                    part.add(hand, *fingers)
                out.bones.update(part.bones)
                out.items += part.items
            if row == 0:
                out.add(bg, text(label, 48, "#8a5433", st["x"], -40))
    return out


def export_characters():
    fr = model_sheet_frame()
    build([fr], [(800, 1700, 0.5)], [], os.path.join(ROOT, "assets", "characters.blend"),
          "\n".join(f"{c['name']}: {c['role']}; голос {c['voiceName']} ({c['voice']})" for c in CHARS.values()))
    import skia
    from render import draw
    s = skia.Surface(1500, 2250)
    canvas = s.getCanvas()
    k = 1500 / 2700
    canvas.scale(k, k)
    canvas.translate(700, 150)
    canvas.save()
    for _, sh, _, m in fr.items:
        canvas.save()
        canvas.concat(skia.Matrix.MakeAll(m[0], m[2], m[4], m[1], m[3], m[5], 0, 0, 1))
        p = sh.path()
        if sh.fill:
            h = sh.fill
            canvas.drawPath(p, skia.Paint(AntiAlias=True, Color=skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), int(255 * sh.alpha))))
        if sh.stroke and sh.width:
            h = sh.stroke
            canvas.drawPath(p, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=sh.width, StrokeJoin=skia.Paint.kRound_Join,
                                          StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))))
        canvas.restore()
    canvas.restore()
    os.makedirs(os.path.join(ROOT, "public", "series"), exist_ok=True)
    s.makeImageSnapshot().save(os.path.join(ROOT, "public", "series", "models.jpg"), skia.kJPEG, 90)
    print("characters ok", flush=True)


if __name__ == "__main__":
    only = sys.argv[1:]
    if not only or "characters" in only:
        export_characters()
    for make in ALL:
        ep = make()
        if not only or ep.id in only:
            export_episode(ep)
