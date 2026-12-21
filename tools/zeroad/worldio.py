# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""Scenario <-> editable folder.

  original.pmp / original.xml   untouched source; everything not understood is taken from here when packing
  height.png    16-bit, (tiles+1)^2, metres = value / 92.   Row 0 is z = 0 (south edge), column 0 is x = 0.
  tiles.npz     tex (index into textures), tex2, priority; [z][x]
  world.json    size, water, terrain texture names + average colours, settings, environment
  entities.json uid, template, player, x, z, rot (radians), seed, plus read-only hints (actor, y)
Packing applies differences only. An unedited folder packs back to byte-identical files.
"""
from __future__ import annotations
import json, pathlib, shutil
import numpy as np
from PIL import Image
from . import pmp, scenario

EPS = 2e-4
KEYS = ("template", "player", "x", "z", "rot", "seed")


def read_pair(vfs, m):
    p = pathlib.Path(m)
    if p.with_name(p.name + ".pmp").is_file(): return p.with_name(p.name + ".pmp").read_bytes(), p.with_name(p.name + ".xml").read_bytes()
    return vfs.read(m + ".pmp"), vfs.read(m + ".xml")


def terrain_index(vfs):
    """terrain tag -> VFS path of its XML (tags are the file names)."""
    return {p.rsplit("/", 1)[-1][:-4]: p for p in vfs.list("art/terrains/", ".xml") if not p.endswith("terrains.xml")}


def terrain_image(vfs, idx, tag, size=64):
    from lxml import etree; from . import textures
    if tag not in idx: return None
    t = etree.fromstring(vfs.read(idx[tag])); f = next((x.get("file") for x in t.iter("texture") if x.get("name") == "baseTex"), None); return f and textures.load(vfs, "art/textures/terrain/" + f, size)


def unpack(vfs, m, out, quiet=False):
    from .templates import Templates
    a, b = read_pair(vfs, m); out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); T, S = pmp.read_pmp(a), scenario.Scenario(b)
    (out / "original.pmp").write_bytes(a); (out / "original.xml").write_bytes(b); Image.fromarray(T.heights).save(out / "height.png"); np.savez_compressed(out / "tiles.npz", tex=T.tex1, tex2=T.tex2, priority=T.priority)
    idx = terrain_index(vfs); (out / "terrain").mkdir(exist_ok=True); tx = []
    for n in T.textures:
        im = terrain_image(vfs, idx, n); rec = dict(name=n, found=im is not None)
        if im is not None: im = im.convert("RGB"); im.resize((64, 64)).save(out / f"terrain/{n}.png"); rec["color"] = [int(c) for c in np.asarray(im).reshape(-1, 3).mean(0)]
        tx.append(rec)
    env = S.environment(); water = float(env.get("Water", {}).get("WaterBody", {}).get("Height", 0) or 0); tp = Templates(vfs); act = {}; E = S.entities()
    for e in E:
        t = e["template"]
        if t not in act:
            try: n = tp.load(t)["Entity"]; act[t] = (n.get_v("VisualActor/Actor", "").replace("{civ}", n.get_v("Identity/Civ", "")).replace("{phenotype}", n.get_v("Identity/Phenotype", "male").split()[0] if n.get_v("Identity/Phenotype") else "male"), n.get_v("Position/Floating") == "true", float(n.get_v("Position/FloatDepth", "0") or 0))
            except Exception: act[t] = (None, False, 0)
        g = T.sample(e["x"], e["z"]); e["actor"], fl, fd = act[t]; e["y"] = round(max(g, water - fd) if fl else g, 3)
    (out / "entities.json").write_text(json.dumps(E, indent=0)); (out / "world.json").write_text(json.dumps(dict(source=m, patches=T.patches, size_m=T.size_m, water=water, textures=tx, settings=S.settings(), environment=env), indent=1))
    miss = sorted(t for t, a_ in act.items() if not a_[0]); quiet or print(f"{m}: {T.patches} patches, {T.size_m:.0f} m, {len(E)} entities, {len(act)} templates, {len(tx)} terrain textures ({sum(not t['found'] for t in tx)} unresolved); templates without actor: {miss}")


def pack(d, out):
    d, out = pathlib.Path(d), pathlib.Path(out); T, S = pmp.read_pmp((d / "original.pmp").read_bytes()), scenario.Scenario((d / "original.xml").read_bytes()); W = json.loads((d / "world.json").read_text()); log = {}
    h = (np.load(d / "height.npy") if (d / "height.npy").exists() else np.asarray(Image.open(d / "height.png"))).astype("i8")   # height.npy is written by the Blender exporter
    if h.shape != T.heights.shape: raise SystemExit("height.png has the wrong size; changing the map size is not supported by pack")
    if h.min() < 0 or h.max() > 65535: raise SystemExit("height out of range")
    log["heights_changed"] = int((h != T.heights).sum()); T.heights = h.astype("<u2"); z = np.load(d / "tiles.npz"); names = [t["name"] for t in W["textures"]]
    if (z["tex"] >= len(names)).any(): raise SystemExit("tiles.npz refers to a missing texture")
    log["tiles_changed"] = int((z["tex"] != T.tex1).sum() + (z["priority"] != T.priority).sum()); T.tex1, T.tex2, T.priority = z["tex"], z["tex2"], z["priority"]; T.textures = names
    old = {e["uid"]: e for e in S.entities()}; new = json.loads((d / "entities.json").read_text()); seen = set(); c = dict(moved=0, rotated=0, owner=0, added=0, removed=0)
    for e in new:
        u = e.get("uid")
        if u is None or u not in old:
            u = S.add(e["template"], e.get("player") or 0, e["x"], e["z"], e.get("rot", 2.35619), u); c["added"] += 1; seen.add(u); continue
        if u in seen: raise SystemExit(f"uid {u} appears twice")
        seen.add(u); q = old[u]
        if e["template"] != q["template"]: raise SystemExit(f"entity {u}: change a template by removing it and adding a new entity")
        mv = abs(e["x"] - q["x"]) > EPS or abs(e["z"] - q["z"]) > EPS; ro = abs((e["rot"] - q["rot"] + np.pi) % (2 * np.pi) - np.pi) > EPS
        if mv or ro: S.move(u, *((e["x"], e["z"]) if mv else (None, None)), e["rot"] if ro else None); c["moved"] += mv; c["rotated"] += ro
        if e.get("player") != q["player"]: S.set_player(u, e["player"]); c["owner"] += 1
    for u in old:
        if u not in seen: S.remove(u); c["removed"] += 1
    if W["settings"] != S.settings(): S.set_settings(W["settings"]); log["settings"] = "changed"
    env = S.environment()
    def walk(n, o, p=""):
        for k in n:
            if isinstance(n[k], dict) and isinstance(o.get(k), dict) and any(isinstance(x, dict) for x in o[k].values()) or (isinstance(n[k], dict) and k in ("Fog", "Water", "WaterBody", "Postproc")): walk(n[k], o[k], p + k + "/")
            elif n[k] != o.get(k): S.set_environment(p + k, n[k]); log.setdefault("environment", []).append(p + k)
    walk(W["environment"], env); out.parent.mkdir(parents=True, exist_ok=True); a, b = pmp.write_pmp(T), S.to_bytes(); out.with_name(out.name + ".pmp").write_bytes(a); out.with_name(out.name + ".xml").write_bytes(b); log.update(c, pmp_identical=a == (d / "original.pmp").read_bytes(), xml_identical=b == (d / "original.xml").read_bytes()); print(json.dumps(log)); return log


def diff(vfs, a, b):
    (pa, xa), (pb, xb) = read_pair(vfs, a), read_pair(vfs, b); A, B, S, U = pmp.read_pmp(pa), pmp.read_pmp(pb), scenario.Scenario(xa), scenario.Scenario(xb); r = dict(pmp_identical=pa == pb, xml_identical=xa == xb)
    if A.heights.shape == B.heights.shape:
        d = B.heights.astype(int) - A.heights; n = lambda m: np.array(m.textures, object)[m.tex1]; r.update(heights_changed=int((d != 0).sum()), max_height_change_m=round(float(np.abs(d).max() / 92), 3), tile_textures_changed=int((n(A) != n(B)).sum()), priorities_changed=int((A.priority != B.priority).sum()))
    ea, eb = ({e["uid"]: e for e in s.entities()} for s in (S, U)); both = ea.keys() & eb.keys(); near = lambda x, y, k: abs(x[k] - y[k]) <= .002; ang = lambda x, y: abs((x["rot"] - y["rot"] + np.pi) % (2 * np.pi) - np.pi) <= .002
    r.update(entities=(len(ea), len(eb)), added=[eb[u] for u in sorted(eb.keys() - ea.keys())], removed=sorted(ea.keys() - eb.keys()), moved=[u for u in sorted(both) if not (near(ea[u], eb[u], "x") and near(ea[u], eb[u], "z"))], rotated=[u for u in sorted(both) if not ang(ea[u], eb[u])], owner_changed=[u for u in sorted(both) if ea[u]["player"] != eb[u]["player"]], template_changed=[u for u in sorted(both) if ea[u]["template"] != eb[u]["template"]])
    sa, sb = S.settings(), U.settings(); r["settings_changed"] = sorted(k for k in sa.keys() | sb.keys() if sa.get(k) != sb.get(k)); g = lambda s: sorted((x.getparent().get("uid"), x.get("group"), x.get("group2")) for x in s.root.iter("Obstruction")); r["obstruction_groups_equal"] = g(S) == g(U)
    def env(s): return [(p, float(v) if v.replace(".", "", 1).replace("-", "", 1).isdigit() else v) for p, v in ((s.root.getroottree().getpath(e) + "@" + k, v) for e in s.root.find("Environment").iter() for k, v in [*e.attrib.items(), ("text", (e.text or "").strip())])]
    va, vb = dict(env(S)), dict(env(U)); r["environment_changed"] = sorted(k for k in va.keys() | vb.keys() if va.get(k) != vb.get(k) and not (isinstance(va.get(k), float) and isinstance(vb.get(k), float) and abs(va[k] - vb[k]) < 1e-3)); return r


def to_js(d, mod, name, label=None):
    """Editable folder -> native random-map script (maps/random/NAME.{js,json,pmp}). The script replays the map through the engine's own
    generator, so it can be extended with procedural code. Not representable there: linked wall groups, garrisons, turrets, actor seeds,
    camera paths, triggers (they need extra trigger scripts)."""
    d, out = pathlib.Path(d), pathlib.Path(mod) / "maps/random"; out.mkdir(parents=True, exist_ok=True); tmp = out / name; pack(d, tmp); S = scenario.Scenario((out / f"{name}.xml").read_bytes()); (out / f"{name}.xml").unlink(); T = pmp.read_pmp((out / f"{name}.pmp").read_bytes()); num = lambda v: float(v)
    def conv(k, v):
        if isinstance(v, dict) and set(v) == {"r", "g", "b"}: return dict({a: num(b) for a, b in v.items()}, a=1)
        if isinstance(v, dict): return num(v["angle"]) if set(v) == {"angle"} else {a: conv(a, b) for a, b in v.items()}
        try: return num(v)
        except (TypeError, ValueError): return v
    env = conv("", S.environment()); pp = env.get("Postproc", {})
    if "PostEffect" in pp: pp["PostprocEffect"] = pp.pop("PostEffect")            # the generator uses another name than the map file
    E = [[e["template"], e["uid"], e["player"] or 0, round(e["x"] / 4, 5), round(e["z"] / 4, 5), round(e["rot"], 5)] for e in S.entities()]; pr = np.unique(T.priority.astype("i4"), return_inverse=True)[1].reshape(T.priority.shape).T.ravel().tolist();   # signed 32-bit in the file, 16-bit here: keep the order only
    st = S.settings()
    js = f"""Engine.LoadLibrary("rmgen");

// Generated by `zeroad map-to-js`. Terrain comes from {name}.pmp; [template, id, player, x, z, rotation] with x and z in tiles.
const ENTITIES = {json.dumps(E, separators=(",", ":")).replace("],[", "],{0}[".format(chr(10)))};
const PRIORITY = {json.dumps(pr, separators=(",", ":")) if any(pr) else "null"};
const ENVIRONMENT = {json.dumps(env)};

export function* generateMap()
{{
	const terrain = Engine.LoadMapTerrain("maps/random/{name}.pmp");
	const size = Math.sqrt(terrain.textureIDs.length);
	yield 50;
	const index = new Uint16Array(size * size);
	const priority = new Uint16Array(size * size);
	for (let x = 0; x < size; ++x)
		for (let z = 0; z < size; ++z)
		{{
			index[z * size + x] = terrain.textureIDs[x * size + z];
			priority[z * size + x] = PRIORITY ? PRIORITY[x * size + z] : 0;
		}}
	// Procedural additions can go here before the data is handed to the engine.
	return {{
		"entities": ENTITIES.map(([templateName, id, player, x, z, rotation]) => ({{
			templateName, id, player, "position": new Vector3D(x, 0, z), "rotation": new Vector3D(0, rotation, 0) }})),
		"height": new Uint16Array(terrain.height),
		"seaLevel": SEA_LEVEL,
		"size": size,
		"textureNames": terrain.textureNames,
		"tileData": {{ "index": index, "priority": priority }},
		"Camera": g_Camera,
		"Environment": Object.assign({{}}, g_Environment, ENVIRONMENT)
	}};
}}
"""
    (out / f"{name}.js").write_text(js); (out / f"{name}.json").write_text(json.dumps(dict(settings=dict(Name=label or name, Script=name + ".js", Description=st.get("Description", "") or "Generated from an external map.", CircularMap=bool(st.get("CircularMap", False)))), indent=1) + "\n"); print(f"{out}/{name}.js: {len(E)} entities, {T.patches} patches")
