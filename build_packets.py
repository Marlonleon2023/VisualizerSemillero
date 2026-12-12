# -*- coding: utf-8 -*-
"""
Genera packets.js a partir de:
  - UI_SeedPackets.package/data.json  (recursos, offsets "additional")
  - OBB/packages/LAWNSTRINGS-ES-ES.json y LAWNSTRINGS-EN-US.json (nombres)
  - OBB/packages/PLANTTYPES.json (mundo de origen, para sugerir marco)

Uso:  python build_packets.py
"""
import json
import os
import struct
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.join(HERE, "UI_SeedPackets.package")
OBB_PACKAGES = os.path.normpath(os.path.join(
    HERE, "..", "main.502.com.ea.game.pvz2_hex.obb.project", "packages"))

DATA_JSON = os.path.join(PACKAGE, "data.json")
OUT_JS = os.path.join(HERE, "packets.js")

BASE = "UI_SeedPackets.package/resource/"

FRAME_LABELS = {
    "READY": "Listo (césped)",
    "SELECTED": "Seleccionado (vacío)",
    "READY_PREMIUM": "Listo premium",
    "SELECTED_PREMIUM": "Seleccionado premium",
    "EMPTY_PACKET": "Vacío",
    "PLANTILLA": "Plantilla",
    "ATLANTIS": "Atlantis",
    "BEACH": "Playa",
    "BOOST": "Boost",
    "COWBOY": "Vaquero",
    "DARK": "Oscuro",
    "DINO": "Dino",
    "EGYPT": "Egipto",
    "EIGHTIES": "Años 80",
    "FAIRY": "Hadas",
    "FUTURE": "Futuro",
    "HEIAN": "Heian",
    "HOMELESS": "Sin hogar",
    "HOUSE": "Casa",
    "ICEAGE": "Edad de hielo",
    "KONGFU": "Kung-fu",
    "LEGENDARIA": "Legendaria",
    "LOSTCITY": "Ciudad perdida",
    "MODERN": "Moderno",
    "MODERNDAY": "Día moderno",
    "MOON": "Luna",
    "PIRATE": "Pirata",
    "RENAI": "Renai",
    "RIFT1A": "Rift 1A",
    "RIFT71": "Rift 71",
    "SUBWAY": "Subterráneo",
}

BASE_FRAMES = ["READY", "SELECTED", "READY_PREMIUM",
               "SELECTED_PREMIUM", "EMPTY_PACKET", "PLANTILLA"]


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def loc_strings(filename):
    path = os.path.join(OBB_PACKAGES, filename)
    if not os.path.exists(path):
        print("AVISO: no existe", path)
        return {}
    data = load_json(path)
    values = data["objects"][0]["objdata"]["LocStringValues"]
    return dict(zip(values[0::2], values[1::2]))


def plant_worlds():
    path = os.path.join(OBB_PACKAGES, "PLANTTYPES.json")
    worlds = {}
    if not os.path.exists(path):
        print("AVISO: no existe", path)
        return worlds
    for obj in load_json(path).get("objects", []):
        body = obj.get("objdata") or {}
        world = (body.get("HomeWorld") or "").lower()
        for alias in obj.get("aliases", []) or []:
            worlds[str(alias).lower()] = world
        type_name = (body.get("TypeName") or "").lower()
        if type_name:
            worlds[type_name] = world
    return worlds


def prettify(key):
    text = key.replace("_", " ").replace(".PNG", "").strip()
    return " ".join(word.capitalize() for word in text.split())


def main():
    data = load_json(DATA_JSON)
    resources = data["subgroups"]["UI_SeedPackets"]["resource"]
    es = loc_strings("LAWNSTRINGS-ES-ES.json")
    en = loc_strings("LAWNSTRINGS-EN-US.json")
    worlds = plant_worlds()

    frames = []
    tabs = []
    locks = []
    overlays = []
    plants = []
    skipped = []

    for res in resources:
        rid = res["id"]
        path = res["path"]
        additional = res.get("additional") or {}
        full = os.path.join(PACKAGE, "resource", path.replace("/", os.sep))
        size = png_size(full) if os.path.exists(full) else None
        if not size:
            skipped.append((rid, "sin imagen"))
            continue
        w, h = size
        suffix = rid.replace("IMAGE_UI_PACKETS_", "")
        if suffix.startswith("DOTS_"):
            # Los dots_* son puntos decorativos 1x1 px del atlas: no se editan.
            skipped.append((rid, "dots decorativos (oculto)"))
            continue
        item = {
            "id": rid,
            "key": suffix.lower(),
            "file": path,
            "x": additional.get("x", 0),
            "y": additional.get("y", 0),
            "w": w,
            "h": h,
        }
        in_packets = "/packets/" in "/" + path
        in_semillero = "/semillero/" in "/" + path

        if in_packets and suffix not in ("LOCKED", "LOCK_SMALL", "ICON", "ICON_PREMIUM") and "additional" in res:
            filename = os.path.basename(path)
            stem = filename
            while stem.lower().endswith(".png"):
                stem = stem[:-4]
            stem = stem.lower()
            type_key = stem.upper().replace(" ", "_")
            name = es.get(type_key)
            if not name or name == type_key:
                name = en.get(type_key)
            if not name or name == type_key:
                name = prettify(stem)
            item.update({
                "type": stem,
                "name": name.strip(),
                "world": worlds.get(stem, ""),
            })
            plants.append(item)
        elif rid == "IMAGE_UI_PACKETS_PRICE_TAB":
            item["label"] = "Normal"
            tabs.append(item)
        elif rid == "IMAGE_UI_PACKETS_PRICE_TAB_PREMIUM":
            item["label"] = "Premium"
            tabs.append(item)
        elif rid == "IMAGE_UI_PACKETS_PRICE_TAB_SELECTED":
            item["label"] = "Seleccionado"
            tabs.append(item)
        elif rid == "IMAGE_UI_PACKETS_LOCKED":
            item["label"] = "Candado grande"
            locks.append(item)
        elif rid == "IMAGE_UI_PACKETS_LOCK_SMALL":
            item["label"] = "Candado pequeño"
            locks.append(item)
        elif rid == "IMAGE_UI_PACKETS_COOLDOWN":
            item["label"] = "Recarga (velo blanco)"
            overlays.append(item)
        elif rid == "IMAGE_UI_PACKETS_SELECT":
            item["label"] = "Selección (esquinas)"
            overlays.append(item)
        elif in_semillero:
            item["label"] = FRAME_LABELS.get(suffix, prettify(suffix))
            item["group"] = "base" if suffix in BASE_FRAMES else "mundo"
            frames.append(item)
        else:
            skipped.append((rid, "no es paquete ni marco"))

    frames.sort(key=lambda f: (0 if f.get("group") == "base" else 1,
                               BASE_FRAMES.index(f["key"].upper())
                               if f["key"].upper() in BASE_FRAMES else 0,
                               f["label"]))
    tabs.sort(key=lambda t: ["normal", "premium", "seleccionado"].index(t["label"].lower()))
    plants.sort(key=lambda p: (p["name"].lower(), p["type"]))

    payload = {
        "meta": {
            "source": "UI_SeedPackets.package/data.json",
            "resolution": data["category"]["resolution"],
            "generated": datetime.now().isoformat(timespec="seconds"),
            "imageBase": BASE,
            "totalResources": len(resources),
        },
        "plants": plants,
        "frames": frames,
        "tabs": tabs,
        "locks": locks,
        "overlays": overlays,
    }

    with open(OUT_JS, "w", encoding="utf-8") as fh:
        fh.write("/* Generado por build_packets.py — no editar a mano. */\n")
        fh.write("window.PACKET_DATA = ")
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write(";\n")

    print("Plantas: {}".format(len(plants)))
    print("Marcos: {} | pestañas: {} | candados: {} | overlays: {}".format(
        len(frames), len(tabs), len(locks), len(overlays)))
    print("Omitidos: {}".format(len(skipped)))
    for rid, why in skipped[:20]:
        print("  - {} ({})".format(rid, why))
    print("Escrito:", OUT_JS)


if __name__ == "__main__":
    main()
