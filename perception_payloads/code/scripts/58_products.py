"""
Stage 58 - which robot, sensor and computer products the studies name.

The charting records whether a study names its platform, sensors and computer
as products (checklist items S1-S3) and keeps the raw strings. This stage reads
the products themselves out of those strings and counts the studies that name
each one, so the paper can say which products the field uses.

INPUTS
    ../data/charting_v2.xlsx        final codes and the raw sensor and computer strings
    work/rci_A_all_records.xlsx     pass A evidence quotation for item S1 (platform)
    work/rci_B_all_records.xlsx     pass B evidence quotation for item S1
    ../data/full_text_screening_results.xlsx   platform charted in the earlier review

RULES
    Only studies with a positive final code count: S1 for platforms, S2 for
    sensors, S3 (strict reading) for computers, so the totals equal the checklist
    counts. A product is canonicalized to manufacturer and series (e.g. "Intel
    RealSense D435i" and "RealSense D435" are both "Intel RealSense D435/D435i");
    a manufacturer named without a model is listed as "model not stated". Devices
    the codebook classes as not optical or not carried by the robot (IMUs, a
    total station, a satellite instrument) are left out. Every study's products
    are written to work/products_by_study.csv for checking.

OUTPUTS
    ../tables/tab_products.tex      supplementary table
    ../tables/tab_sensor_products.tex   main-text table: sensor products by modality
    work/products_by_study.csv      study -> platform, sensors, computer
    work/products_numbers.csv       macros for numbers.tex (40_emit_numbers.py)
"""
from __future__ import annotations

import re
import unicodedata
from collections import Counter
from pathlib import Path

import pandas as pd

from _common import WORK_DIR

ROOT = WORK_DIR.parent.parent
OUT = ROOT / "tables"

# Platform: first matching rule wins, applied to the S1 evidence of both passes
# and the earlier review's platform string. Overrides settle the cases where the
# quotation names a robot the study only cites.
PLATFORM_OVERRIDE = {
    "r2-1031": ("MangDang", "Mini Pupper"),        # Unitree A1 appears only in related work
    "r2-0934": ("Unitree", "model not stated"),    # "the small Unitree robot dog [52]"
    "r2-1156": ("Research prototype", "PRIME"),
}
PLATFORM_RULES = [
    (r"mini pupper", ("MangDang", "Mini Pupper")),
    (r"sg.climbot", ("Research prototype", "SG-Climbot")),
    (r"spibot", ("Research prototype", "Spibot / HIT_Spibot")),
    (r"vertipaw", ("Research prototype", "VertiPaw")),
    (r"menzi|heap", ("Research prototype", "HEAP (Menzi Muck M545)")),
    (r"anymal\s*d\b", ("ANYbotics", "ANYmal D")),
    (r"anymal\s*c", ("ANYbotics", "ANYmal C")),
    (r"anymal\s*b|anymal \(version b\)|version b|b300", ("ANYbotics", "ANYmal B")),
    (r"anymal", ("ANYbotics", "ANYmal, version not stated")),
    (r"aliengo", ("Unitree", "Aliengo")),
    (r"laikago", ("Unitree", "Laikago")),
    (r"go\s?2", ("Unitree", "Go2")),
    (r"go\s?1", ("Unitree", "Go1")),
    (r"\ba1\b", ("Unitree", "A1")),
    (r"x30", ("DEEP Robotics", "X30 Pro")),
    (r"lite\s?3", ("DEEP Robotics", "Lite3")),
    (r"jueying mini", ("DEEP Robotics", "Jueying Mini")),
    (r"vision 60", ("Ghost Robotics", "Vision 60")),
    (r"cyberdog", ("Xiaomi", "CyberDog 2")),
    (r"alphadog", ("WEILAN", "AlphaDog C501")),
    (r"\bspot\b", ("Boston Dynamics", "Spot")),
]

# Sensors: rules on the raw string of the study; each rule can fire once per study.
SENSOR_EXCLUDE = re.compile(r"microstrain|3dm-gx5|bmi085|leica ts16|sentinel|kromek", re.I)
SENSOR_RULES = [
    (r"d435\s?i|d435i", ("Intel", "RealSense D435/D435i")),
    (r"d435\b", ("Intel", "RealSense D435/D435i")),
    (r"d455|realsense 455|realsense d45\b", ("Intel", "RealSense D455")),
    (r"d415", ("Intel", "RealSense D415")),
    (r"d430", ("Intel", "RealSense D430")),
    (r"d400", ("Intel", "RealSense D400 series")),
    (r"t265", ("Intel", "RealSense T265")),
    # one study writes "Intel Realsense 265 RGB-D cameras": kept as written
    (r"realsense 265", ("Intel", "RealSense 265, described as RGB-D (model unclear)")),
    (r"vlp-?16|puck", ("Velodyne", "VLP-16")),
    (r"vlp-?32", ("Velodyne", "VLP-32")),
    (r"os0", ("Ouster", "OS0")),
    (r"os-?1", ("Ouster", "OS1")),
    (r"pandar|xt-?32", ("Hesai", "PandarXT-32")),
    (r"mid-?360", ("Livox", "Mid-360")),
    (r"avia", ("Livox", "Avia")),
    (r"bpearl", ("RoboSense", "RS-Bpearl")),
    (r"helios", ("RoboSense", "RS-Helios-5515")),
    (r"rplidar", ("SLAMTEC", "RPLIDAR")),
    (r"sick lms", ("SICK", "LMS")),
    (r"utm-30lx", ("Hokuyo", "UTM-30LX")),
    (r"faro", ("FARO", "Focus")),
    (r"blk.?360", ("Leica", "BLK360")),
    (r"rtc360", ("Leica", "RTC360")),
    (r"p40", ("Leica", "ScanStation P40")),
    (r"trimble x7", ("Trimble", "X7")),
    (r"kinect", ("Microsoft", "Azure Kinect")),
    (r"zed\s?2", ("Stereolabs", "ZED 2")),
    (r"zed mini", ("Stereolabs", "ZED Mini")),
    (r"pico\W?flexx", ("pmd", "pico flexx")),
    (r"zvd1p", ("Zivid", "One+")),
    (r"boson", ("Teledyne FLIR", "Boson")),
    (r"duo pro", ("Teledyne FLIR", "Duo Pro R")),
    (r"gxm320", ("Teledyne", "GXM320")),
    (r"theta v", ("Ricoh", "Theta V")),
    (r"theta x", ("Ricoh", "Theta X")),
    (r"insta360", ("Insta360", "Ace")),
    (r"imx-?273", ("Sony", "IMX273 image sensor")),
    (r"see3cam", ("e-con Systems", "See3CAM_24CUG")),
    (r"b0201", ("Arducam", "B0201")),
    (r"adns", ("Avago", "ADNS-9800 optical navigation sensor")),
]
# Modality class of each sensor product, in the codebook's terms. Every product
# must fall in a class the codebook gave the same study (checked in main()).
PRODUCT_CLASS = [
    (("Velodyne", "Ouster", "Hesai", "Livox", "RoboSense"), "lidar", "3D LiDAR"),
    (("SLAMTEC", "SICK", "Hokuyo"), "lidar", "2D laser scanner"),
    (("FARO", "Leica", "Trimble"), "lidar", "terrestrial laser scanner"),
    (("RealSense D", "RealSense 265,", "Azure Kinect", "Zivid", "pmd"), "depth_rgbd", ""),
    (("RealSense T265", "Stereolabs"), "stereo", ""),
    (("FLIR", "GXM320"), "thermal_ir", ""),
    (("Ricoh", "Insta360", "Sony", "e-con", "Arducam", "Avago"), "rgb_camera", ""),
]
CLASS_LABEL = [("lidar", "LiDAR"), ("rgb_camera", "Monocular camera"), ("depth_rgbd", "RGB-D / depth"),
               ("thermal_ir", "Thermal / IR"), ("stereo", "Stereo"), ("event_camera", "Event camera")]


def product_class(prod: tuple[str, str]) -> tuple[str, str]:
    name = f"{prod[0]} {prod[1]}"
    for keys, cls, group in PRODUCT_CLASS:
        if any(k in name for k in keys):
            return cls, group
    raise SystemExit(f"ERROR: no modality class for sensor product {name}")


# A manufacturer named without a model counts only when no model of it is named.
SENSOR_FAMILY = [
    (r"velodyne", ("Velodyne", "model not stated")),
    (r"ouster", ("Ouster", "model not stated")),
    (r"realsense", ("Intel", "RealSense, model not stated")),
    (r"flir", ("Teledyne FLIR", "model not stated")),
]

COMPUTE_RULES = [
    (r"xavier nx|nx xavier|jetson nx", ("NVIDIA", "Jetson Xavier NX")),
    (r"agx xavier", ("NVIDIA", "Jetson AGX Xavier")),
    (r"agx orin", ("NVIDIA", "Jetson AGX Orin")),
    (r"orin nano", ("NVIDIA", "Jetson Orin Nano")),
    (r"jetson nano", ("NVIDIA", "Jetson Nano")),
    (r"tx2", ("NVIDIA", "Jetson TX2")),
    (r"thor", ("NVIDIA", "Jetson Thor")),
    (r"nuc", ("Intel", "NUC")),
    (r"up board", ("AAEON", "UP Board")),
    (r"piko|pico-v2k4", ("AAEON", "PICO-V2K4")),
    (r"spot ?core", ("Boston Dynamics", "Spot CORE")),
    (r"rk3588", ("Rockchip", "RK3588 board")),
    (r"stm32", ("STMicroelectronics", "STM32F407")),
    (r"manifold", ("DJI", "Manifold 2-C")),
    (r"raspberry", ("Raspberry Pi", "Raspberry Pi")),
    (r"i7|core|cpu", ("Intel", "Core i7 processor")),
]


def first(text: str, rules):
    for pat, val in rules:
        if re.search(pat, text, re.I):
            return val
    return None


def all_hits(text: str, rules) -> list[tuple[str, str]]:
    out = []
    for pat, val in rules:
        if re.search(pat, text, re.I) and val not in out:
            out.append(val)
    return out


QUOTES: dict[str, pd.DataFrame] = {}


def quotes(sid: str, item: str) -> str:
    out = []
    for frame in QUOTES.values():
        if sid in frame.index and yes(frame.loc[sid, item]) and pd.notna(frame.loc[sid, f"{item}__quote"]):
            out.append(str(frame.loc[sid, f"{item}__quote"]))
    return " ".join(out)


def yes(v) -> bool:
    return str(v).strip().lower() in ("1", "1.0", "yes", "true")


def main() -> None:
    d = pd.read_excel(ROOT / "data" / "charting_v2.xlsx").set_index("record_id")
    r = d[d.status == "ok"]
    qa = pd.read_excel(WORK_DIR / "rci_A_all_records.xlsx").set_index("Pdf name")
    qb = pd.read_excel(WORK_DIR / "rci_B_all_records.xlsx").set_index("Pdf name")
    QUOTES.update(A=qa, B=qb)
    sisy = pd.read_excel(ROOT / "data" / "full_text_screening_results.xlsx").set_index("Pdf name")

    rows = []
    for sid, row in r.iterrows():
        rec = {"record_id": sid, "Author": row.Author, "Year": row.Year}
        if yes(row.rci1_platform_model):
            text = " ".join(str(x) for x in (
                qa.loc[sid, "rci1_platform_model__quote"] if sid in qa.index else "",
                qb.loc[sid, "rci1_platform_model__quote"] if sid in qb.index else "",
                sisy.loc[sid, "Robot platform"] if sid in sisy.index else "") if pd.notna(x))
            rec["platform"] = PLATFORM_OVERRIDE.get(sid) or first(text, PLATFORM_RULES)
        if yes(row.rci2_sensors_model):
            # NFKC turns typographic ligatures (the "fl" in "picoflexx") into letters
            raw = ", ".join(t for t in re.split(r"[,;\n]", unicodedata.normalize("NFKC", str(row.optical_sensors_raw)))
                            if not SENSOR_EXCLUDE.search(t))
            if not all_hits(raw, SENSOR_RULES + SENSOR_FAMILY):
                # the charted string names no product: read the S2 evidence of
                # the passes that coded the item positive
                raw += ", " + quotes(sid, "rci2_sensors_model")
            hits = all_hits(raw, SENSOR_RULES)
            makers = {m for m, _ in hits}
            hits += [v for v in all_hits(raw, SENSOR_FAMILY) if v[0] not in makers]
            rec["sensors"] = hits
        if yes(row.rci3_compute_model):
            rec["computer"] = first(str(row.onboard_computer_raw), COMPUTE_RULES)
        rows.append(rec)

    def name(v) -> str:
        return f"{v[0]} {v[1]}" if v else ""

    out = pd.DataFrame([{
        "record_id": x["record_id"], "Author": x["Author"], "Year": x["Year"],
        "platform": name(x.get("platform")),
        "sensors": "; ".join(name(s) for s in x.get("sensors", [])),
        "computer": name(x.get("computer")),
    } for x in rows])
    out.to_csv(WORK_DIR / "products_by_study.csv", index=False, encoding="utf-8")

    missing = [x["record_id"] for x in rows if
               (yes(r.loc[x["record_id"], "rci1_platform_model"]) and not x.get("platform")) or
               (yes(r.loc[x["record_id"], "rci3_compute_model"]) and not x.get("computer"))]
    if missing:
        raise SystemExit(f"ERROR: positive code but no product recognized: {missing}")
    # A positive S2 code whose sensor string names no product is kept as coded and
    # shown as such in the table, so the totals still equal the checklist count.
    no_product = [x for x in rows if yes(r.loc[x["record_id"], "rci2_sensors_model"]) and not x.get("sensors")]
    for x in no_product:
        x["sensors"] = [("No product in the charted string", "coded S2 positive")]
    if no_product:
        print("WARNING: S2 positive without a recognizable product:", [x["record_id"] for x in no_product])

    # A manufacturer named without a model ("Velodyne LiDAR") is listed as
    # "model not stated" but does not count as a named sensor product: item S2
    # and the Named column need make and model, or a product family (A10).
    def named(s: tuple[str, str]) -> bool:
        return not s[0].startswith("No product") and s[1] != "model not stated"

    plat = Counter(x["platform"] for x in rows if x.get("platform"))
    sens = Counter(s for x in rows for s in x.get("sensors", []))
    comp = Counter(x["computer"] for x in rows if x.get("computer"))

    def by_maker(c: Counter) -> Counter:
        m = Counter()
        for (maker, _), n in c.items():
            m[maker] += n
        return m

    # studies, not product mentions, per manufacturer
    def studies_by_maker(key: str) -> Counter:
        m = Counter()
        for x in rows:
            v = x.get(key)
            vals = v if isinstance(v, list) else ([v] if v else [])
            if key == "sensors":
                vals = [s for s in vals if named(s)]
            for maker in {s[0] for s in vals}:
                m[maker] += 1
        return m

    plat_m, sens_m, comp_m = (studies_by_maker(k) for k in ("platform", "sensors", "computer"))
    sens_models = {k for k in sens if "not stated" not in k[1] and "unclear" not in k[1]}
    nums = {
        "ProdPlatNamed": sum(plat.values()),
        "ProdPlatDistinct": len([k for k in plat if "not stated" not in k[1]]),
        "ProdPlatSpot": plat_m["Boston Dynamics"], "ProdPlatANYmal": plat_m["ANYbotics"],
        "ProdPlatUnitree": plat_m["Unitree"], "ProdPlatDeep": plat_m["DEEP Robotics"],
        "ProdPlatPrototype": plat_m["Research prototype"],
        "ProdPlatTopThree": plat_m["Boston Dynamics"] + plat_m["ANYbotics"] + plat_m["Unitree"],
        "ProdSensDistinct": len(sens_models),
        "ProdSensMakers": len({k[0] for k in sens_models}),
        "ProdSensIntel": sens_m["Intel"], "ProdSensVelodyne": sens_m["Velodyne"],
        "ProdSensOuster": sens_m["Ouster"], "ProdSensLeica": sens_m["Leica"],
        "ProdSensHesai": sens_m["Hesai"], "ProdSensLivox": sens_m["Livox"],
        "ProdSensFLIR": sens_m["Teledyne FLIR"],
        "ProdSensDFourThreeFive": sens[("Intel", "RealSense D435/D435i")],
        "ProdSensVLPSixteen": sens[("Velodyne", "VLP-16")],
        "ProdCompDistinct": len(comp), "ProdCompJetson": comp_m["NVIDIA"],
        "ProdCompXavierNX": comp[("NVIDIA", "Jetson Xavier NX")],
        "ProdCompNUC": comp[("Intel", "NUC")], "ProdCompSpotCore": comp[("Boston Dynamics", "Spot CORE")],
    }
    # reporting of the computer product by platform manufacturer
    maker = {x["record_id"]: x["platform"][0] for x in rows if x.get("platform")}
    for m, key in (("Unitree", "Unitree"), ("Boston Dynamics", "Spot"), ("ANYbotics", "ANYmal")):
        ids = [i for i, v in maker.items() if v == m]
        nums[f"PlatComp{key}Pct"] = f"{100 * sum(yes(r.loc[i, 'rci3_compute_model']) for i in ids) / len(ids):.0f}"
    pd.Series({k: str(v) for k, v in nums.items()}, name="value").to_csv(WORK_DIR / "products_numbers.csv")

    # --- sensor products by modality (main-text table) ---------------------
    by_cls: dict[str, Counter] = {c: Counter() for c, _ in CLASS_LABEL}
    named_cls: dict[str, set] = {c: set() for c, _ in CLASS_LABEL}
    group_ids: dict[str, set] = {}
    for x in rows:
        sid = x["record_id"]
        classes = set(str(r.loc[sid, "sensor_classes"]).split("; "))
        for prod in x.get("sensors", []):
            if prod[0].startswith("No product"):
                continue
            cls, group = product_class(prod)
            if cls not in classes:
                raise SystemExit(f"ERROR: {sid} names {prod} ({cls}) but its modality coding is {classes}")
            by_cls[cls][prod] += 1
            if not named(prod):
                continue
            named_cls[cls].add(sid)
            if group:
                group_ids.setdefault(group, set()).add(sid)
    with_cls = {c: int(r.sensor_classes.astype(str).str.split("; ").map(lambda v: c in v).sum()) for c, _ in CLASS_LABEL}

    def label(prod: tuple[str, str]) -> str:
        sep = ", " if "not stated" in prod[1] else " "
        return f"{prod[0]}{sep}{prod[1]}".replace("_", r"\_")

    tab = [r"\begin{tabularx}{\fulllength}{lcc>{\raggedright\arraybackslash}X}", r"\toprule",
           r"\textbf{Modality} & \textbf{Studies} & \textbf{Named, $n$ (\%)} & \textbf{Products named (studies)}\\",
           r"\midrule"]
    for cls, lab in CLASS_LABEL:
        n, k = with_cls[cls], len(named_cls[cls])
        prods = sorted(by_cls[cls], key=lambda q: (-by_cls[cls][q], label(q)))
        pct = f"{k} ({100 * k / n:.0f})" if n else "--"
        if cls == "lidar":
            # one line per kind of LiDAR
            for i, g in enumerate(("3D LiDAR", "terrestrial laser scanner", "2D laser scanner")):
                ps = [q for q in prods if product_class(q)[1] == g]
                text = f"\\textit{{{g[0].upper() + g[1:]}s}}: " + ", ".join(f"{label(q)} ({by_cls[cls][q]})" for q in ps)
                tab.append((f"{lab} & {n} & {pct}" if i == 0 else " & & ") + f" & {text}\\\\")
        else:
            text = ", ".join(f"{label(q)} ({by_cls[cls][q]})" for q in prods) or "--"
            tab.append(f"{lab} & {n} & {pct} & {text}\\\\")
        if cls != CLASS_LABEL[-1][0]:
            tab.append(r"\midrule")
    tab += [r"\bottomrule", r"\end{tabularx}"]
    (OUT / "tab_sensor_products.tex").write_text("\n".join(tab) + "\n", encoding="utf-8")

    key = {"lidar": "Lidar", "rgb_camera": "Mono", "depth_rgbd": "Rgbd", "thermal_ir": "Thermal", "stereo": "Stereo"}
    for cls, k in key.items():
        nums[f"SP{k}N"] = with_cls[cls]
        nums[f"SP{k}Named"] = len(named_cls[cls])
        nums[f"SP{k}Pct"] = f"{100 * len(named_cls[cls]) / with_cls[cls]:.0f}"
    n_prod = Counter(len([s for s in x.get("sensors", []) if named(s)]) for x in rows if x.get("sensors"))
    sectors = {sid: set(str(r.loc[sid, "sector_classes"]).split("; ")) for sid in r.index}
    tls = group_ids.get("terrestrial laser scanner", set())
    nums.update({
        "ProdSensOne": n_prod[1], "ProdSensMulti": sum(v for k_, v in n_prod.items() if k_ >= 2),
        "SPThreeD": len(group_ids.get("3D LiDAR", set())), "SPTwoD": len(group_ids.get("2D laser scanner", set())),
        "SPTls": len(tls), "SPTlsConstr": sum("construction" in sectors[i] for i in tls),
        "SPConstrN": sum("construction" in v for v in sectors.values()),
        "ProdSensOusterOS": sens[("Ouster", "OS0")] + sens[("Ouster", "OS1")],
        "ProdSensDFourFiveFive": sens[("Intel", "RealSense D455")],
        "ProdSensTTwoSixFive": sens[("Intel", "RealSense T265")],
        "ProdSensKinect": sens[("Microsoft", "Azure Kinect")],
    })
    # the most often named products by platform and by period
    def ids_with(model: str) -> list[str]:
        return [x["record_id"] for x in rows if any(model in s[1] for s in x.get("sensors", []))]
    vlp, d435, ouster = ids_with("VLP-16"), ids_with("D435"), [x["record_id"] for x in rows
                                                              if any(s[0] == "Ouster" and named(s) for s in x.get("sensors", []))]
    early = {sid for sid in r.index if int(r.loc[sid, "Year"]) < 2024}
    nums.update({
        "SPVlpAnymal": sum(maker.get(i) == "ANYbotics" for i in vlp),
        "SPVlpEarly": sum(i in early for i in vlp), "SPVlpLate": sum(i not in early for i in vlp),
        "SPDFourEarly": sum(i in early for i in d435), "SPDFourLate": sum(i not in early for i in d435),
        "SPOusterEarly": sum(i in early for i in ouster), "SPOusterLate": sum(i not in early for i in ouster),
        "SPOusterSpot": sum(maker.get(i) == "Boston Dynamics" for i in ouster),
        # studies whose named sensors include Intel, Velodyne or Ouster
        "SPCoreMakers": sum(any(s[0] in ("Intel", "Velodyne", "Ouster") and named(s) for s in x.get("sensors", []))
                            for x in rows),
    })

    # citation lists behind the small product counts in the text, as CiteInstrument
    # in 50_results.py, so the text never types record identifiers
    def cites(ids) -> str:
        ids = sorted(set(ids))
        if not ids:
            raise SystemExit("ERROR: empty citation list")
        return "\\cite{" + ",".join(f"inc:{s}" for s in ids) + "}"

    def comp_ids(product: tuple[str, str]) -> list[str]:
        return [x["record_id"] for x in rows if x.get("computer") == product]
    nums.update({
        "CiteTls": cites(tls),
        "CiteTlsConstr": cites(i for i in tls if "construction" in sectors[i]),
        "CiteTwoD": cites(group_ids.get("2D laser scanner", set())),
        "CiteStereoNamed": cites(named_cls["stereo"]),
        "CiteThermalNamed": cites(named_cls["thermal_ir"]),
        "CiteKinect": cites(ids_with("Azure Kinect")),
        "CiteZivid": cites(x["record_id"] for x in rows if any(s[0] == "Zivid" for s in x.get("sensors", []))),
        "CitePmd": cites(ids_with("pico flexx")),
        "CiteRicoh": cites(ids_with("Theta")),
        "CiteSpotCore": cites(comp_ids(("Boston Dynamics", "Spot CORE"))),
        "CiteNUC": cites(comp_ids(("Intel", "NUC"))),
    })
    pd.Series({k: str(v) for k, v in nums.items()}, name="value").to_csv(WORK_DIR / "products_numbers.csv")

    def block(title: str, c: Counter, maker_counts: Counter) -> list[str]:
        lines = [rf"\multicolumn{{3}}{{l}}{{\textit{{{title}}}}}\\"]
        makers = sorted(maker_counts, key=lambda m: (-maker_counts[m], m))
        for maker in makers:
            models = sorted([k for k in c if k[0] == maker], key=lambda k: (-c[k], k[1]))
            text = "; ".join(f"{k[1]} ({c[k]})" for k in models).replace("_", r"\_")
            lines.append(f"{maker} & {maker_counts[maker]} & {text}\\\\")
        return lines

    # longtable: the list runs over a page in the supplement
    lines = [r"\begin{longtable}{p{3.6cm}cp{11.2cm}}", r"\toprule",
             r"\textbf{Manufacturer} & \textbf{Studies} & \textbf{Products (studies)}\\", r"\midrule",
             r"\endhead", r"\bottomrule", r"\endfoot"]
    lines += block(f"Platforms ({nums['ProdPlatNamed']} studies, item S1)", plat, plat_m)
    lines += [r"\midrule"]
    lines += block(f"Optical sensors ({sum(1 for x in rows if x.get('sensors'))} studies, item S2)", sens, sens_m)
    lines += [r"\midrule"]
    lines += block(f"Onboard computers ({sum(comp.values())} studies, item S3)", comp, comp_m)
    lines += [r"\end{longtable}"]
    (OUT / "tab_products.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"platforms {sum(plat.values())}, sensor studies {sum(1 for x in rows if x.get('sensors'))}, "
          f"computers {sum(comp.values())}; {len(sens_models)} sensor models from {nums['ProdSensMakers']} makers")


if __name__ == "__main__":
    main()
