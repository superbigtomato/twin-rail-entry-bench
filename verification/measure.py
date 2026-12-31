"""Read current evaluated geometry. Blender 4.5.3, no save, no parameter writes."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector
import json
from collections import defaultdict

VERSION=(Path(__file__).resolve().parents[1]/"VERSION").read_text(encoding="utf-8").strip()
TOL=0.01
def check(condition,label):
    if not condition:
        raise AssertionError(label)
def near(observed,expected,label):
    check(abs(observed-expected) <= TOL, f'{label}: {observed} vs {expected}')
def snap(v):
    return round(v,6)
def bounds(points):
    return [(min(x),max(x)) for x in zip(*points)]
def span(b,axis=0):
    return b[axis][1]-b[axis][0]
def sample(obj,graph):
    evaluated=obj.evaluated_get(graph)
    mesh=evaluated.to_mesh()
    try:
        pts=[tuple(evaluated.matrix_world@v.co) for v in mesh.vertices]
        check(pts,obj.name+' empty mesh')
        # Gather connected parts using disjoint sets of edge vertices.
        parent=list(range(len(pts)))
        def root(x):
            while parent[x]!=x:
                parent[x]=parent[parent[x]]
                x=parent[x]
            return x
        for edge in mesh.edges:
            a,b=edge.vertices
            parent[root(a)]=root(b)
        parts=defaultdict(list)
        for i,p in enumerate(pts):
            parts[root(i)].append(p)
        check(mesh.polygons and mesh.materials,'missing faces or materials '+obj.name)
        check(all(mesh.materials[f.material_index] is not None for f in mesh.polygons),'material slot '+obj.name)
        return bounds(pts),sorted(bounds(block) for block in parts.values()),len(pts)
    finally:
        evaluated.to_mesh_clear()
def inspect_slats(intervals,w,n,g):
    check(len(intervals)==n,'slat count')
    expected=(w-(n-1)*g)/n
    ends=[]
    gaps=[]
    errors=[]
    for i,(lo,hi) in enumerate(intervals):
        x=-w/2+i*(expected+g)
        for val,target,key in [(lo,x,'left'),(hi,x+expected,'right'),(hi-lo,expected,'width')]:
            near(val,target,f'slat {i+1} {key}')
            errors.append(abs(val-target))
        ends.append([snap(lo),snap(hi)])
        if i:
            d=lo-intervals[i-1][1]
            near(d,g,f'gap {i}')
            errors.append(abs(d-g))
            gaps.append(snap(d))
    return ends,gaps,max(errors)
def contact_height(evaluated, origin, direction):
    """Ray cast in local space and test the world-space contact normal."""
    world = evaluated.matrix_world
    inverse = world.inverted()
    point = inverse @ Vector(origin)
    ray = inverse.to_3x3() @ Vector((0, 0, direction))
    hit, local, normal, _ = evaluated.ray_cast(point, ray)
    check(hit, evaluated.name + ' missing contact surface')
    normal_world = (inverse.to_3x3().transposed() @ normal).normalized()
    check(normal_world.z * direction < -0.9999,
          evaluated.name + ' non-horizontal or inverted contact normal')
    z = (world @ local).z
    check(math.isfinite(z), evaluated.name + ' invalid contact height')
    return z


def inspect_pads(obj, width, boxes, graph):
    """Check individual identity, placement and nine paired hits per pad."""
    records = []
    for pad_id in (9, 10, 11, 12):
        pad = obj[pad_id]
        frame_id = 2 if pad_id < 11 else 3
        frame = obj[frame_id]
        check(pad.parent == frame, pad.name + ' wrong frame parent')
        x = (-1 if frame_id == 2 else 1) * (width / 2 + 15)
        y = -181 if pad_id in (9, 11) else 181
        box = boxes[pad_id]
        for axis, (mid, half) in enumerate(((x, 16), (y, 14), (5, 5))):
            label = pad.name + ' bounds ' + 'XYZ'[axis]
            near(box[axis][0], mid - half, label + ' min')
            near(box[axis][1], mid + half, label + ' max')
        evaluated_pad = pad.evaluated_get(graph)
        evaluated_frame = frame.evaluated_get(graph)
        gaps, deviations = [], []
        for dx in (-8, 0, 8):
            for dy in (-7, 0, 7):
                top = contact_height(evaluated_pad, (x+dx, y+dy, 14), -1)
                bottom = contact_height(evaluated_frame, (x+dx, y+dy, 6), 1)
                where = f"{pad.name} contact ({dx}, {dy})"
                near(top, 10, where + ' pad top')
                near(bottom, 10, where + ' frame base')
                near(top, bottom, where + ' separation')
                gaps.append(abs(top-bottom))
                deviations.extend((abs(top-10), abs(bottom-10)))
        records.append({
            'pad': pad_id, 'frame': frame_id,
            'center_xy_mm': [snap((lo+hi)/2) for lo,hi in box[:2]],
            'extent_mm': [snap(hi-lo) for lo,hi in box],
            'sample_pairs': len(gaps),
            'max_abs_gap_mm': max(gaps),
            'max_abs_z_error_mm': max(deviations),
        })
    return records


def inspect():
    scene=bpy.context.scene
    check(scene.get('Version')==VERSION, 'scene version mismatch')
    check(scene.unit_settings.system=='METRIC' and abs(scene.unit_settings.scale_length-.001)<1e-9,
          'expected one millimetre per Blender unit')
    C=bpy.data.collections['Twin Arch | Furniture']
    obj={int(o.name[:2]):o for o in C.all_objects}
    check(set(obj)==set(range(1,17)) and len(C.all_objects)==16,'16 selectable parts')
    check(obj[1].get('Version')==VERSION, 'control version mismatch')
    for i,o in obj.items():
        check(not o.hide_select and not o.hide_viewport and not o.hide_get(),o.name+' hidden')
        check(any(m.type=='BEVEL' and m.show_viewport for m in o.modifiers),o.name+' bevel')
        if i in [1,4,5,6,7,8]:
            check(o.modifiers[0].type=='NODES' and o.modifiers[0].node_group,o.name+' native generator')
        if i in [2,3,4,5,6,7,8]:
            d=o.animation_data.drivers[0].driver
            check(d.is_valid and d.is_simple_expression and d.variables[0].targets[0].id==obj[1],o.name+' width driver')
    m=obj[1].modifiers[0]
    w,n,g=[m[s.identifier] for s in m.node_group.interface.items_tree if s.in_out=='INPUT']
    graph=bpy.context.evaluated_depsgraph_get()
    out={i:sample(o,graph) for i,o in obj.items()}
    b={i:v[0] for i,v in out.items()}
    intervals=[q[0] for q in out[1][1]]
    ends,gaps,error=inspect_slats(intervals,w,n,g)
    near(b[1][2][0],418,'seat base Z')
    near(b[8][2][1],158,'rack top Z')
    near(b[1][2][0]-b[8][2][1],260,'clearance')
    near(b[2][0][1],-w/2,'left jamb')
    near(b[3][0][0],w/2,'right jamb')
    for i in (4,5,6,7,8):
        near(b[i][0][0],-w/2,obj[i].name+' left')
        near(b[i][0][1],w/2,obj[i].name+' right')
        near(span(b[i]),w,obj[i].name+' width')
    for i in (6,7):
        near(b[i][2][1],b[1][2][0],'seat to supports')
        near(b[i][2][0]-b[8][2][1],230,'local clearance')
    check(len(out[8][1])==7,'rack has seven real rails')
    for rail in out[8][1]:
        near(span(rail),w,'each rack rail')
    contacts=inspect_pads(obj,w,b,graph)
    check(all(obj[i].data.materials[0]==obj[9].data.materials[0] for i in (10,11,12)),
          'pads should share the same finish')
    mats=[obj[i].data.materials[0] for i in (1,2,9,15)]
    check(len(set(mats))==4 and all(v.use_nodes for v in mats),'independent finishes')
    rough=[snap(v.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value) for v in mats]
    check(rough==[.37,.32,.65,.28],'finish defaults')
    check(not bpy.data.libraries and not bpy.data.texts and not bpy.data.actions,'linked files, embedded scripts or actions')
    check(not bpy.utils.blend_paths(absolute=False,packed=False,local=True),'external paths')
    return {
        'version':bpy.context.scene['Version'],'blender':bpy.app.version_string,'W':w,'N':n,'G':g,
        'slats_x_mm':ends,'slat_widths_mm':[snap(y-x) for x,y in intervals],
        'gaps_mm':gaps,'max_slat_error_mm':round(error,8),
        'frame_centers_mm':[snap(sum(b[i][0])*.5) for i in (2,3)],
        'spans_trim_support_rack_mm':[snap(span(b[i])) for i in (4,5,6,7,8)],
        'clearance_mm':snap(b[1][2][0]-b[8][2][1]),'under_support_mm':snap(b[6][2][0]-b[8][2][1]),
        'parts':len(obj),'vertices':sum(v[2] for v in out.values()),'roughness':rough,
        'rack_rails':len(out[8][1]),'pad_contacts':contacts,'pass':True
    }
if __name__=='__main__':
    if '--' in sys.argv and '--version' in sys.argv[sys.argv.index('--')+1:]:
        print('TwinArch measure ' + VERSION)
    else:
        print(json.dumps(inspect(),indent=2))
