"""Build Bambu Studio plate projects from STLs, reusing the process/printer profile in print-profiles/plate_settings_base.3mf
and baking in the stock Bambu filament preset (read from the local Bambu Studio install).
usage: python3 tools/build_plates.py [--printer x1c|a1] [--filament basic|matte]   (run from the repo root)
  x1c basic (default) -> projects/      x1c matte -> projects/matte/
  filenames end in the printer and filament, e.g. plate_C_9_ext_A1_PETG-Basic.3mf
  a1 basic -> projects/a1/              a1 matte  -> projects/a1/matte/
For the A1 the machine preset, the A1 Wave Risers process (print-profiles/wave_risers_petg_a1.json) and the
A1 filament preset are applied on top of the base project.
"""
import re, struct, zipfile, math, itertools, os, json, argparse
import numpy as np

FILAMENTS = {"basic": "Bambu PETG Basic", "matte": "Bambu PETG Matte"}
PRINTERS = {"x1c": dict(suffix="@BBL X1C"),        # machine and process come from the base project as they are
            "a1":  dict(suffix="@BBL A1", machine="Bambu Lab A1 0.4 nozzle", process="print-profiles/wave_risers_petg_a1.json")}
BBL_DIR = os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Bambu Studio", "resources", "profiles", "BBL")
PRESET_META = {"type", "name", "inherits", "from", "setting_id", "instantiation", "include", "description",
               "compatible_printers", "compatible_printers_condition", "version", "filament_id"}

BASE = "print-profiles/plate_settings_base.3mf"   # supplies the Wave Risers PETG process/printer settings (its models are ignored)
FULL = "bedrock-v1/bedrock_v1_flat_riser.stl"
EXT  = "bedrock-v1/extensions/bedrock_extension.stl"
BOTTOM = "bedrock-v1/extensions/bedrock_extension_bottom_piece.stl"
BED, MARGIN, GAP = 256.0, 4.0, 4.0
EXCL_X, EXCL_Y = 20.0, 30.0              # X1C front-left no-print corner is 18 x 28 mm; 2 mm extra

def load_stl(fn):
    b = open(fn, "rb").read()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = np.array(re.findall(rb"vertex\s+(\S+)\s+(\S+)\s+(\S+)", b), dtype=float).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", b[80:84])[0]
        a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        v = a["v"].reshape(-1, 3, 3).astype(float)
    pts = v.reshape(-1, 3)
    mn, mx = pts.min(0), pts.max(0)
    c = (mn + mx) / 2
    uniq, inv = np.unique(np.round(pts - c, 5), axis=0, return_inverse=True)
    return dict(verts=uniq, tris=inv.reshape(-1, 3), size=mx - mn, center=c)

def obj_model(mesh, uid, cid):
    vs = "\n".join(f'     <vertex x="{x:.6g}" y="{y:.6g}" z="{z:.6g}"/>' for x, y, z in mesh["verts"])
    ts = "\n".join(f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh["tris"])
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" requiredextensions="p">
 <metadata name="BambuStudio:3mfVersion">1</metadata>
 <resources>
  <object id="{cid}" p:UUID="{uid}" type="model">
   <mesh>
    <vertices>
{vs}
    </vertices>
    <triangles>
{ts}
    </triangles>
   </mesh>
  </object>
 </resources>
 <build/>
</model>
'''

def load_preset(name):
    """Resolve a Bambu system filament preset: inherits chain, then includes, then its own keys."""
    idx = getattr(load_preset, "idx", None)
    if idx is None:
        idx = load_preset.idx = {}
        for d in ("machine", "process", "filament"):
            for f in os.listdir(os.path.join(BBL_DIR, d)):
                if f.endswith(".json"):
                    with open(os.path.join(BBL_DIR, d, f), encoding="utf8") as fh:
                        j = json.load(fh)
                    idx[j.get("name", f[:-5])] = j
    j = idx[name]
    out = load_preset(j["inherits"]) if j.get("inherits") else {}
    for inc in j.get("include", []):
        out.update({k: v for k, v in load_preset(inc).items() if k not in PRESET_META})
    out.update(j)
    return out

def apply_printer(ps, pr):
    """Swap the base project's printer and process for another printer's (machine preset + user process preset)."""
    m = load_preset(pr["machine"])
    with open(pr["process"], encoding="utf8") as fh:
        user = json.load(fh)
    proc = load_preset(user["inherits"])
    proc.update(user)
    for src in (m, proc):
        for k, v in src.items():
            if k not in PRESET_META and k in ps:
                ps[k] = v
    ps["printer_settings_id"] = pr["machine"]
    ps["print_settings_id"] = user["name"]
    ps["print_compatible_printers"] = load_preset(user["inherits"]).get("compatible_printers", [pr["machine"]])
    ps["inherits_group"][0] = user["inherits"]
    ps["inherits_group"][2] = ""
    skip = PRESET_META | {"print_settings_id", "print_extruder_id", "print_extruder_variant"}
    ps["different_settings_to_system"][0] = ";".join(sorted(k for k in user if k not in skip))
    ps["different_settings_to_system"][2] = ""

def apply_filament(ps, preset_name):
    """Overwrite the filament settings in project_settings.config with a system preset, unmodified."""
    p = load_preset(preset_name)
    variants = p.get("filament_extruder_variant", [])
    vi = variants.index(ps["filament_extruder_variant"][0]) if ps["filament_extruder_variant"][0] in variants else 0
    for k, v in p.items():
        if k in PRESET_META or k not in ps or k == "filament_extruder_variant":
            continue
        if isinstance(v, list) and len(v) == len(variants) > 1 and len(ps[k]) == 1:
            v = [v[vi]]                                 # one value per extruder variant: keep ours
        ps[k] = v
    ps["filament_settings_id"] = [preset_name]
    ps["filament_ids"] = [p["filament_id"]]
    ps["inherits_group"][1] = ""                        # system preset: nothing inherited, nothing changed
    ps["different_settings_to_system"][1] = ""

def project_settings(ps_bytes):
    ps = json.loads(ps_bytes)
    if "machine" in PRINTER:
        apply_printer(ps, PRINTER)
    apply_filament(ps, FILAMENT)
    return json.dumps(ps, indent=4).encode()

def footprint(mesh, rot):
    w, d = mesh["size"][0], mesh["size"][1]
    return (d, w) if rot else (w, d)

def build(name, items, out):
    """items: list of (mesh_key, cx, cy, rot90)"""
    meshes = {"full": load_stl(FULL), "ext": load_stl(EXT), "bottom": load_stl(BOTTOM)}
    # checks: inside bed with margin, no overlaps with at least GAP between footprints
    boxes = []
    for k, cx, cy, rot in items:
        w, d = footprint(meshes[k], rot)
        boxes.append((cx - w / 2, cx + w / 2, cy - d / 2, cy + d / 2))
    for i, (x0, x1, y0, y1) in enumerate(boxes):
        assert x0 >= MARGIN - 1e-6 and y0 >= MARGIN - 1e-6 and x1 <= BED - MARGIN + 1e-6 and y1 <= BED - MARGIN + 1e-6, (name, i, boxes[i])
    for i, (x0, x1, y0, y1) in enumerate(boxes):
        assert not (x0 < EXCL_X and y0 < EXCL_Y), (name, i, 'in front-left exclusion zone')
    mingap = 1e9
    for (i, a), (j, b) in itertools.combinations(enumerate(boxes), 2):
        gx = max(b[0] - a[1], a[0] - b[1]); gy = max(b[2] - a[3], a[2] - b[3])
        gap = max(gx, gy); mingap = min(mingap, gap)
        assert gap >= GAP - 1e-6, (name, i, j, gap)
    zc = meshes["full"]["size"][2] / 2
    zin = zipfile.ZipFile(BASE)
    drop = lambda n: n.startswith("3D/Objects/") or n.endswith(".png") or n in (
        "3D/3dmodel.model", "3D/_rels/3dmodel.model.rels", "Metadata/model_settings.config", "Metadata/cut_information.xml")
    zout = zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED)
    for n in zin.namelist():
        if not drop(n):
            data = zin.read(n)
            if n == "Metadata/project_settings.config":
                data = project_settings(data)
            zout.writestr(n, data)
    rels, res, build_items, objs, insts, cuts = [], [], [], [], [], []
    for k, (key, cx, cy, rot) in enumerate(items, start=1):
        m = meshes[key]; oid = 2 * k; cid = 2 * k - 1
        fname = {k: os.path.basename(p) for k, p in (("full", FULL), ("ext", EXT), ("bottom", BOTTOM))}[key]
        zout.writestr(f"3D/Objects/object_{k}.model", obj_model(m, f"{k:04x}0000-81cb-4c03-9d28-80fed5dfa1dc", cid))
        rels.append(f' <Relationship Target="/3D/Objects/object_{k}.model" Id="rel-{k}" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>')
        res.append(f'''  <object id="{oid}" p:UUID="{k:08x}-61cb-4c03-9d28-80fed5dfa1dc" type="model">
   <components>
    <component p:path="/3D/Objects/object_{k}.model" objectid="{cid}" p:UUID="{k:04x}0000-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>''')
        rot_s = "0 1 0 -1 0 0 0 0 1" if rot else "1 0 0 0 1 0 0 0 1"
        build_items.append(f'  <item objectid="{oid}" p:UUID="{k:08x}-b1ec-4553-aec9-835e5b724bb4" transform="{rot_s} {cx:.6f} {cy:.6f} {zc:.6f}" printable="1"/>')
        c = m["center"]
        objs.append(f'''  <object id="{oid}">
    <metadata key="name" value="{fname}"/>
    <metadata key="extruder" value="1"/>
    <metadata face_count="{len(m['tris'])}"/>
    <part id="{oid - 1 + 1000}" subtype="normal_part" uuid="{k:08x}-2275-4b44-b0ce-b2fc32cb2ca0">
      <metadata key="name" value="{fname}"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <metadata key="source_file" value="{fname}"/>
      <metadata key="source_object_id" value="0"/>
      <metadata key="source_volume_id" value="0"/>
      <metadata key="source_offset_x" value="{c[0]:.6g}"/>
      <metadata key="source_offset_y" value="{c[1]:.6g}"/>
      <metadata key="source_offset_z" value="{c[2]:.6g}"/>
      <mesh_stat face_count="{len(m['tris'])}" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
  </object>''')
        insts.append(f'''    <model_instance>
      <metadata key="object_id" value="{oid}"/>
      <metadata key="instance_id" value="0"/>
      <metadata key="identify_id" value="{100 + k}"/>
    </model_instance>''')
        cuts.append(f' <object id="{oid}">\n  <cut_id id="0" check_sum="1" connectors_cnt="0"/>\n </object>')
    base_model = zin.read("3D/3dmodel.model").decode()
    head = base_model.split(" <resources>")[0]
    head = re.sub(r' <metadata name="Thumbnail_[^"]*">[^<]*</metadata>\n', "", head)
    head = re.sub(r'(CreationDate|ModificationDate)">[^<]*<', r'\1">2026-11-18<', head)
    model = head + " <resources>\n" + "\n".join(res) + '\n </resources>\n <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n' + "\n".join(build_items) + "\n </build>\n</model>\n"
    zout.writestr("3D/3dmodel.model", model)
    zout.writestr("3D/_rels/3dmodel.model.rels", '<?xml version="1.0" encoding="UTF-8"?>\n<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n' + "\n".join(rels) + "\n</Relationships>")
    ms = zin.read("Metadata/model_settings.config").decode()
    plate_head = re.search(r"<plate>.*?(?=<model_instance>)", ms, re.S).group(0)
    plate_head = re.sub(r'\s*<metadata key="(thumbnail_file|thumbnail_no_light_file|top_file|pick_file)"[^>]*/>', "", plate_head)
    zout.writestr("Metadata/model_settings.config", '<?xml version="1.0" encoding="UTF-8"?>\n<config>\n' + "\n".join(objs) + "\n  " + plate_head + "\n".join(insts) + "\n  </plate>\n</config>\n")
    zout.writestr("Metadata/cut_information.xml", '<?xml version="1.0" encoding="utf-8"?>\n<objects>\n' + "\n".join(cuts) + "\n</objects>\n")
    zout.close()
    return mingap

F = (175.0, 67.4); E = (79.375, 67.4)
Y0 = EXCL_Y                                   # keep the left column clear of the front-left exclusion corner
def stack_ys(n, depth, y_lo, y_hi):
    gap = (y_hi - y_lo - n * depth) / (n - 1)
    return [y_lo + depth / 2 + i * (depth + gap) for i in range(n)]

plates = {}
# A: 3 full stacked on the right, 1 full turned 90 deg on the left
a_cx = BED - MARGIN - F[0] / 2
a_ys = stack_ys(3, F[1], 20.0, BED - MARGIN)
plates["plate_A_4_full"] = [("full", a_cx, y, False) for y in a_ys] + [("full", MARGIN + F[1] / 2, BED / 2 + 10, True)]
# B: 3 full stacked on the left (clear of the exclusion corner), 3 extensions turned 90 deg in the strip on the right
b_ys = stack_ys(3, F[1], Y0, BED - MARGIN)
e_ys = stack_ys(3, E[0], MARGIN, BED - MARGIN)
plates["plate_B_3_full_3_ext"] = [("full", MARGIN + F[0] / 2, y, False) for y in b_ys] + [("ext", BED - MARGIN - E[1] / 2, y, True) for y in e_ys]
# B2: same as B but the top extension is the bottom piece (one per set)
plates["plate_B2_3_full_2_ext_1_bottom"] = plates["plate_B_3_full_3_ext"][:5] + [("bottom",) + plates["plate_B_3_full_3_ext"][5][1:]]
# C: 9 extensions, 3 x 3, bottom row lifted above the exclusion corner
xs = [BED / 2 + (i - 1) * (E[0] + 4.5) for i in range(3)]
c_ys = stack_ys(3, E[1], Y0, BED - MARGIN)
plates["plate_C_9_ext"] = [("ext", x, y, False) for y in c_ys for x in xs]

# D: single full riser, centred (quick test print)
plates["plate_D_1_full"] = [("full", BED / 2, BED / 2, False)]

ap = argparse.ArgumentParser()
ap.add_argument("--printer", choices=PRINTERS, default="x1c")
ap.add_argument("--filament", choices=FILAMENTS, default="basic")
args = ap.parse_args()
PRINTER = PRINTERS[args.printer]
FILAMENT = f"{FILAMENTS[args.filament]} {PRINTER['suffix']}"
outdir = "/".join(["projects"] + (["a1"] if args.printer == "a1" else []) + (["matte"] if args.filament == "matte" else []))
os.makedirs(outdir, exist_ok=True)
print(f"filament: {FILAMENT} -> {outdir}/")
for name, items in plates.items():
    fname = f"{name}_{args.printer.upper()}_PETG-{args.filament.capitalize()}"   # printer + filament show in the printer's recent-files list
    g = build(name, items, f"{outdir}/{fname}.3mf")
    print(f"{name}: {len(items)} parts, min gap between parts {g:.1f} mm")
