#!/usr/bin/env python3
# SPDX-FileCopyrightText: Dacians for 0 A.D. contributors
# SPDX-License-Identifier: GPL-2.0-or-later
"""One phone page with every Dacian piece, the music and the sounds: build_gallery.py [--no-draw] -> build/gallery (not in git)
Names, histories and rules come from the mod's own files, pictures from docs/images/buildings and pictures.json here; the sound files are the mod's, byte for byte."""
import html, json, pathlib, re, shutil, sys
from xml.etree import ElementTree as ET
R = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(R / "tools"))
from PIL import Image                                                       # noqa: E402
from zeroad import pictures as PP, render as Q, textures                    # noqa: E402
from zeroad.templates import Templates                                      # noqa: E402
from zeroad.vfs import VFS                                                  # noqa: E402
M = R / "mods/dacians"; H = pathlib.Path(__file__).resolve().parent; W = Q.CACHE / "gallery"; OUT = R / "build/gallery"; e = html.escape
vfs = VFS(["mod", "public", str(M)]); T = Templates(vfs); UI = "art/textures/ui/session/portraits/"

if "--no-draw" not in sys.argv:
    PP.pictures(vfs, manifest=H / "pictures.json", root=W, seen=W / "seen_gallery.json", workers=3)
shutil.rmtree(OUT, ignore_errors=True); [(OUT / d).mkdir(parents=True) for d in ("img", "audio")]; used = set()


def img(src, alt, eager=False, crop=None):
    src = pathlib.Path(src); im = Image.open(src).convert("RGB"); im = im.crop(crop) if crop else im; im.thumbnail((1000, 1000), Image.LANCZOS); f = OUT / "img" / f"{src.stem}.webp"; im.save(f, quality=84, method=5)
    return f'<img src="img/{f.name}" width="{im.width}" height="{im.height}" alt="{e(alt)}"{"" if eager else " loading=lazy decoding=async"}>'


ICONS = []
def icon(path, alt=""):
    """one cell of the icon sheet; a single file instead of fifty"""
    if path not in ICONS: ICONS.append(path)
    n = ICONS.index(path); return f'<span class="icon" role="img" aria-label="{e(alt or "game icon")}" style="background-position:{-64 * (n % 8)}px {-64 * (n // 8)}px"></span>'


B = lambda n: R / f"docs/images/buildings/{n}.jpg"; P = lambda n: next(W.glob(f"gallery/{n}.*"))
def card(t, pics, tag="", note=""):
    """pics: [(file, caption)]; several become a row to swipe"""
    x = T.load(t)["Entity"]; name = x.get_v("Identity/GenericName"); own = x.get_v("Identity/SpecificName") or ""; used.add(t.split("/")[-1]); i = x.get_v("Identity/Icon")
    hist = x.get_v("Identity/History") or ""; hist = "" if hist.startswith("Temporary") else hist
    fig = [f"<figure>{img(f, name + (', ' + c if c else ''))}" + (f"<figcaption>{e(c)}</figcaption>" if c else "") + "</figure>" for f, c in pics]
    row = fig[0] if len(fig) == 1 else f'<div class="row" tabindex="0" role="group" aria-label="{e(name)}, {len(fig)} pictures, swipe sideways">{"".join(fig)}</div>'
    return f'<article>{row}<div class="t">{icon(i, "game icon") if i and tag != "b" else ""}<h3>{e(name)}{f" <i>{e(own)}</i>" if own and own != name else ""}</h3>' + (f'<p class="tag">{e(note)}</p>' if note else "") + (f"<p>{e(hist)}</p>" if hist else "") + "</div></article>"


s = lambda n: "structures/dac/" + n; u = lambda n: "units/dac/" + n; ranks = lambda n: [(P(f"{n}_{r}"), c) for r, c in (("b", "Basic"), ("a", "Advanced"), ("e", "Elite"))]
buildings = [card(s("civil_centre"), [(B("civil_centre"), "")]), card(s("house"), [(B("house_a"), "First look"), (B("house_b"), "Second look")], note="The game picks one of two looks.")] + [card(s(n), [(B(n), "")]) for n in "farmstead woodland_hamlet storehouse market corral dock barracks stable arsenal forge temple fortress defense_tower sentry_tower outpost".split()]
buildings += [card(s("wall_long"), [(B("wall_long"), "Long"), (P("wall_medium"), "Medium"), (P("wall_short"), "Short")]), card(s("wall_gate"), [(B("wall_gate"), "")]), card(s("wall_tower"), [(B("wall_tower"), "")]), card(s("wonder"), [(B("wonder"), "")], note="The wonder")]; used |= {"wall_medium", "wall_short", "wallset_stone"}
boats = [card(u(n), [(B(n), "")]) for n in ("ship_fishing", "ship_scout", "ship_merchant", "ship_arrow", "ship_fire")]; used.add("ship_fire_fire")
people = [card(u("support_civilian"), [(P("woman"), "Woman, madder-red dress"), (P("woman_2"), "Woman, green dress"), (P("man"), "Man")]), card(u("infantry_swordsman_b"), ranks("swordsman")), card(u("infantry_spearman_b"), ranks("spearman")), card(u("infantry_javelineer_b"), ranks("javelineer")), card(u("infantry_archer_b"), ranks("archer")),
  card(u("cavalry_javelineer_b"), ranks("rider_jav")), card(u("cavalry_swordsman_b"), ranks("rider_sword")),
  card(u("champion_infantry_swordsman"), [(P("falx_1"), "Standing"), (P("falx_2"), "Raising the falx, with helmet"), (P("falx_3"), "Striking")], note="Champion"), card(u("champion_infantry_spearman"), [(P("noble_1"), "Iron scales, felt cap"), (P("noble_2"), "Bronze scales, helmet")], note="Champion"),
  card(u("champion_infantry_trumpeter"), [(P("draco_1"), "Iron scales, felt cap"), (P("draco_2"), "Running, bronze scales")], note="Champion"), card(u("champion_cavalry"), [(P("roxolani_1"), "Bronze scales"), (P("roxolani_2"), "Iron scales")], note="Champion"),
  card(u("support_healer_b"), ranks("healer")), card(u("messenger"), [(P("messenger"), "The Messenger: bear hide, sun staff, torch"), (P("messenger_plea"), "Making his plea"), (P("messenger_back"), "From behind"), (R / "docs/images/rites/circle_victory.jpg", "In the game: circle of the Plea for Victory"), (R / "docs/images/rites/circle_harvest.jpg", "In the game: circle of the Plea for Harvest"), (B("rite_victory"), "Plea for Victory: the fire that protects soldiers"), (B("rite_harvest"), "Plea for Harvest: the fire that speeds up workers")], note="He gives his life for one of two pleas."), card(u("support_trader"), [(P("trader"), "")], note="The donkey is the game's own; the man is ours."), card(u("siege_oxybeles_packed"), [(P("bolt"), "Set up"), (P("bolt_packed"), "On the move")], note="The crew is ours. The machine, cart and horse are the game's own.")]
used |= {f"{a}_{r}" for a in ("infantry_swordsman", "infantry_spearman", "infantry_javelineer", "infantry_archer", "cavalry_javelineer", "cavalry_swordsman", "support_healer") for r in "ae"} | {"siege_oxybeles_unpacked", "support_civilian_house"}
used |= {"rite_victory", "rite_harvest"}
heroes = [card(u("hero_" + n), [(P(n), "")]) for n in ("burebista", "deceneus", "decebalus", "dromichaetes")]
borrowed = [card(u("siege_ram"), [(P("ram"), "")], "b", BORROW := "Borrowed for now")] if "<!-- TEMPORARY" in (M / "simulation/templates/units/dac/siege_ram.xml").read_text() or "TEMPORARY" in (M / "simulation/templates/units/dac/siege_ram.xml").read_text() else []
if not borrowed: people.append(card(u("siege_ram"), [(P("ram"), "")])); BORROW = "Borrowed for now"
borrowed += [card(s("field"), [(P("field"), "")], "b", "Shared with six shipped civilizations"), card(u("catafalque"), [(P("catafalque"), "")], "b", "Shared by all civilizations")]
missing = {p.stem for p in M.glob("simulation/templates/*/dac/*.xml")} - used; assert not missing, f"not in the gallery: {missing}"

simple = lambda t, f, p, tag="": f'<article>{f}<div class="t"><h3>{e(t)}</h3>' + (f'<p class="tag">{e(tag)}</p>' if tag else "") + f"<p>{e(p)}</p></div></article>"
gear = [simple(t, f"<figure>{img(P(n), t)}</figure>", p) for t, n, p in (("Sica", "p_sica", "The short curved sword, sharp on the inside of the curve. Carried by the Sica Swordsman, the Draco Bearer and Decebalus."), ("Falx", "p_falx", "The long two-handed blade of the Falx Warrior."),
  ("Draco", "p_draco", "The wolf-headed standard. It also flies on tower roofs and beside the military and civic buildings."), ("Oval shield", "p_shield", "Citizen soldiers. The blue takes the player's colour."), ("Noble shield", "p_shield_noble", "Champions, elite riders and heroes."), ("Felt cap", "p_cap", "The cap of elite soldiers, nobles and priests."), ("Helmet", "p_helmet", "Some falx warriors, nobles and draco bearers; Burebista and Dromichaetes."), ("Riveted helmet", "p_cone", "Roxolani lancers, the allied heavy riders."))]
flat = lambda f, n: (Image.alpha_composite(Image.new("RGBA", (i := Image.open(f).convert("RGBA")).size, (28, 38, 31, 255)), i).resize((760, 760), Image.LANCZOS).save(W / f"{n}.png"), W / f"{n}.png")[1]
gear += [simple("Civilization emblem", f"<figure>{img(flat(M / 'art/textures/ui/session/portraits/emblems/emblem_dacians.png', 'emblem'), 'Emblem')}</figure>", "Shown wherever the game asks which civilization you play."), simple("Banner", f"<figure>{img(flat(M / 'art/textures/skins/props/banner_dacian.png', 'banner'), 'Banner texture')}</figure>", "The cloth of the flag that marks a rally point. This is the flat texture; the strip at the side is the pole.")]


def tech(f):
    d = json.loads(f.read_text()); i = "technologies/" + d["icon"]; ours = (M / UI / i).exists(); return f'<li>{icon(i)}<div><h3>{e(d["genericName"])}</h3><p>{e(d["tooltip"])}</p><p class="d">{e(d["description"])}{"" if ours else " Icon: the game’s own."}</p></div></li>'
TD = M / "simulation/data/technologies"; techs = "".join(map(tech, sorted(TD.glob("dac_*.json")))); bonuses = "".join(map(tech, sorted((TD / "civbonuses").glob("*.json"))))

J = json.loads((R / "assets/dacian_audio/audio.json").read_text()); CLIP = {"smithy": "Smithy at work", "door": "Wooden door", "timber": "Timber set down", "horn": "War horn", "battle_cry": "Group battle cry", "male_effort_1": "Man, effort 1", "male_effort_2": "Man, effort 2", "male_fight_1": "Man, fighting grunt 1", "male_fight_2": "Man, fighting grunt 2", "male_fight_3": "Man, fighting grunt 3", "male_attack_1": "Man, attack grunt 1", "male_attack_2": "Man, attack grunt 2", "female_effort_1": "Woman, effort", "messenger_ready": "Messenger ready", "messenger_tap_1": "Messenger answers 1", "messenger_tap_2": "Messenger answers 2", "plea_victory": "Plea for Victory begins", "plea_harvest": "Plea for Harvest begins", "lit_victory": "Fire of Victory is lit", "lit_harvest": "Fire of Harvest is lit", "fire_out": "The fire goes out"}
assert set(CLIP) == set(J["clips"])
for f in (*(M / "audio/dacian").glob("*.ogg"), *(M / "audio/music").glob("*.ogg")): shutil.copyfile(f, OUT / "audio" / f.name)
player = lambda f, label: f'<audio controls preload="none" src="audio/{f}" aria-label="{e(label)}"></audio>'


def group(f, title, when):
    x = ET.parse(M / "audio" / f).getroot(); v = lambda k: float(x.findtext(k)); clips = [c.text for c in x.findall("Sound")]; n = len(clips)
    return f'<li><button class="hear" data-c="{e(" ".join(clips))}" data-g="{v("GainLower")} {v("GainUpper")}" data-p="{v("PitchLower")} {v("PitchUpper")}">Play</button><div><h3>{e(title)}</h3><p>{e(when)}</p><p class="d">{f"One of {n} clips at random. " if n > 1 else ""}Volume {round(100 * v("GainLower"))}–{round(100 * v("GainUpper"))}%, pitch up to {round(100 * (v("PitchUpper") - 1))}% higher or lower.</p></div></li>'
I, V = "interface/dacian/", "voice/dacian/civ/civ_"; signs = [(I + "horn.xml", "War horn", "A hero has been trained; the civic centre raises the alarm."), (I + "battle_cry.xml", "Group battle cry", "A Draco Bearer has been trained; Draco Standards is finished."), (I + "select_forge.xml", "Smithy", "You select the Royal Ironworks."), (I + "select_house.xml", "Wooden door", "You select a house or a hamlet."), (I + "complete_timber.xml", "Timber set down", "A timber building is finished: house, woodland hamlet, storehouse, farmstead, corral, market, dock, barracks, stable, arsenal, ironworks, Great Sanctuary, sentry tower, outpost."), (I + "messenger_ready.xml", "Messenger ready", "The Messenger to Zalmoxis has been trained."), (I + "messenger_answer.xml", "Drum tap", "You select the Messenger or tell him to walk."), (I + "plea_victory.xml", "Plea for Victory", "The Messenger makes his plea, 3 seconds."), (I + "lit_victory.xml", "Fire of Victory", "The fire is lit: soldiers inside the red circle are protected."), (I + "plea_harvest.xml", "Plea for Harvest", "The Messenger makes his plea, 3 seconds."), (I + "lit_harvest.xml", "Fire of Harvest", "The fire is lit: workers inside the blue circle gather faster."), (I + "fire_out.xml", "The fire goes out", "The help of a fire has ended.")]
ACT = dict(select="you select them", walk="ordered to walk", attack="ordered to attack", gather="ordered to gather", build="ordered to build", repair="ordered to repair", garrison="ordered into a building", heal="ordered to heal", trade="ordered to trade", collect_treasure="ordered to pick up treasure"); voices = []
for who, name in (("male", "Men"), ("female", "Women")):
    same = {}; [same.setdefault(tuple(c), []).append(ACT[a]) for a, c in ((a, J["voices"][who][a]) for a in ACT)]; key = {ACT[a]: a for a in ACT}
    voices += [(f"{V}{who}_{key[w[0]]}.xml", f"{name}: " + (w[0] if len(w) == 1 else "any order" if len(w) == len(ACT) else w[0] + " and more"), "When " + ", ".join(w) + ".") for c, w in same.items()]
sounds = "".join(group(*g) for g in signs); answers = "".join(group(*g) for g in voices); clips = "".join(f"<li><h3>{e(t)}</h3>{player(n + '.ogg', t)}<p class=d><code>{n}.ogg</code></p></li>" for n, t in CLIP.items())
def length(f): import subprocess; x = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout); return f"{int(x // 60)}:{int(x % 60):02}"
music = "".join(f'<li><h3>{e(t["title"])}</h3><p>{length(M / "audio/music" / t["file"])} · {e(t["why"])}</p>{player(t["file"], t["title"])}</li>' for t in J["music"]["tracks"])
fs = "".join(f'<li>“{e(f["title"])}” by {e(f["by"])}, <a href="https://freesound.org/s/{f["id"]}/">freesound.org/s/{f["id"]}</a></li>' for f in J["freesound"].values()); mc = "; ".join(f'“{e(t["title"])}”' for t in J["music"]["tracks"])
hero = img(W / "hero.png" if (W / "hero.png").exists() else R / "docs/images/settlement_atlas.jpg", "A Dacian town in the game: round royal hall, houses, walls, soldiers and the round sanctuary", True, None if (W / "hero.png").exists() else (0, 0, 1310, 924))
sheet = Image.new("RGBA", (1024, 128 * -(-len(ICONS) // 8)))
for n, p in enumerate(ICONS): sheet.paste(textures.load(vfs, vfs.texture(UI + p)).convert("RGBA").resize((128, 128), Image.LANCZOS), (128 * (n % 8), 128 * (n // 8)))
sheet.save(OUT / "img/icons.webp", quality=88)
page = (H / "page.html").read_text(); D = dict(HERO=hero, BUILDINGS="".join(buildings), BOATS="".join(boats), PEOPLE="".join(people), HEROES="".join(heroes), GEAR="".join(gear), TECHS=techs, BONUSES=bonuses, MUSIC=music, TRACKS=e(json.dumps([[t["file"], t["title"]] for t in J["music"]["tracks"]])), SOUNDS=sounds, ANSWERS=answers, CLIPS=clips, BORROWED="".join(borrowed), FREESOUND=fs, TITLES=mc)
page = re.sub(r"\{\{(\w+)\}\}", lambda m: D[m[1]], page); (OUT / "index.html").write_text(page, encoding="utf8")
F = [f for f in OUT.rglob("*") if f.is_file()]; print(len(F), "files,", round(sum(f.stat().st_size for f in F) / 1e6, 1), "MB ->", OUT)
