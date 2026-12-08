"""End a proxy refinement campaign: distill, prune, conflicts, architecture."""
from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from prior_agent.close_plan import (
    architecture_audit_path,
    merge_conflicts,
    repair_architecture_findings,
    scan_architecture_audit as scan_prior_architecture,
    scan_tune_conflicts as scan_prior_tune_conflicts,
    tune_conflicts_path,
    write_architecture_audit,
    write_tune_conflicts,
)
from prior_agent.runner import parse_performance

FAMILIES = ("staggered", "continuous", "complex")
ARM_NAME_RE = re.compile(r"arm=`([^`]+)`")
NEAR_TIE = 0.001
MIN_DELTA = 0.001


def proxy_audit_dir(root: Path) -> Path:
    return Path(root) / "dikw" / "wisdom" / "proxy"


def proxy_best_path(root: Path) -> Path:
    return proxy_audit_dir(root) / "proxy_best.md"


def proxy_experience_path(root: Path, family: str) -> Path:
    return proxy_audit_dir(root) / f"proxy_{family}_tune_experience.md"


def traps_path(root: Path) -> Path:
    return proxy_audit_dir(root) / "traps.md"


def family_experience_path(root: Path, family: str) -> Path:
    return Path(root) / "dikw" / "wisdom" / f"{family}_tune_experience.md"


def refinement_root(root: Path, model: str = "opus") -> Path:
    return Path(root) / "data" / "refinement" / model


def _conflict(
    conflict_id: str,
    inconsistency: str,
    trying_to_do: list[str],
    stops_making_sense: list[str],
    *,
    status: str = "open",
) -> dict:
    return {
        "id": conflict_id,
        "status": status,
        "inconsistency": inconsistency.strip(),
        "trying_to_do": [line.strip() for line in trying_to_do if line.strip()],
        "stops_making_sense": [
            line.strip() for line in stops_making_sense if line.strip()
        ],
    }


def load_subset_results(tune_root: Path) -> list[dict]:
    rows: list[dict] = []
    for path in sorted(tune_root.glob("*_result.json")):
        entry = json.loads(path.read_text())
        if not entry.get("arm"):
            entry["arm"] = path.name[: -len("_result.json")]
        entry["_path"] = str(path)
        rows.append(entry)
    return rows


def list_refined_subsets(root: Path, *, family: str | None = None) -> list[dict]:
    """Return subset dirs under data/refinement/<model>, optionally filtered by family."""
    base = refinement_root(root)
    if not base.is_dir():
        return []
    rows: list[dict] = []
    for subset_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        if not re.fullmatch(r"\d+-\d+", subset_dir.name):
            continue
        results = load_subset_results(subset_dir)
        if not results:
            continue
        fam = None
        for entry in results:
            if entry.get("family"):
                fam = str(entry["family"]).strip().lower()
                break
        if family is not None and fam != family:
            continue
        rows.append(
            {
                "subset": subset_dir.name,
                "family": fam,
                "tune_root": subset_dir,
                "results": results,
            }
        )
    return rows


def stage6_miou(tune_root: Path, arm: str) -> float | None:
    perf = Path(tune_root) / arm / "evaluation" / "performance.md"
    if not perf.is_file():
        return None
    try:
        return float(parse_performance(perf)["mIoU"])
    except Exception:
        return None


def deployment_miou(root: Path, subset: str) -> float | None:
    perf = (
        Path(root)
        / "data"
        / "deployment"
        / subset
        / "evaluation"
        / "performance.md"
    )
    if not perf.is_file():
        return None
    try:
        return float(parse_performance(perf)["mIoU"])
    except Exception:
        return None


def _format_overrides(overrides: dict) -> str:
    flat: list[str] = []
    for _fname, keys in sorted((overrides or {}).items()):
        if not isinstance(keys, dict):
            continue
        for key, value in sorted(keys.items()):
            flat.append(f"{key}={value}")
    return "; ".join(flat) if flat else "(none)"


def _override_keys(overrides: dict) -> tuple[str, ...]:
    keys: list[str] = []
    for _fname, kv in sorted((overrides or {}).items()):
        if not isinstance(kv, dict):
            continue
        for key in sorted(kv):
            keys.append(str(key))
    return tuple(keys)


def _override_values(overrides: dict) -> tuple:
    values: list = []
    for _fname, kv in sorted((overrides or {}).items()):
        if not isinstance(kv, dict):
            continue
        for key in sorted(kv):
            values.append(kv[key])
    return tuple(values)


def subset_gain_pain(results: list[dict]) -> tuple[list[dict], list[dict], dict | None]:
    """Return (gains, pains, tip) for one subset. Tip is highest kept by proxy."""
    kept = [r for r in results if r.get("kept") is not False and "proxy" in r]
    tip = max(kept, key=lambda r: float(r["proxy"])) if kept else None
    gains: list[dict] = []
    pains: list[dict] = []
    for row in results:
        arm = str(row.get("arm") or "")
        if arm == "baseline":
            continue
        if "proxy" not in row:
            continue
        proxy = float(row["proxy"])
        parent = row.get("parent_proxy")
        parent_proxy = None if parent is None else float(parent)
        if row.get("kept") is not False and parent_proxy is not None:
            if proxy > parent_proxy + 1e-12:
                gains.append(row)
        elif row.get("kept") is False:
            pains.append(row)
    gains.sort(key=lambda r: float(r["proxy"]))
    return gains, pains, tip


def consolidate_rules(results: list[dict], *, min_delta: float = MIN_DELTA) -> list[str]:
    """One short rule per override-key ladder. No rationales."""
    by_keys: dict[tuple[str, ...], list[dict]] = {}
    for row in results:
        arm = str(row.get("arm") or "")
        if arm == "baseline" or "proxy" not in row:
            continue
        keys = _override_keys(row.get("overrides") or {})
        if not keys:
            continue
        by_keys.setdefault(keys, []).append(row)

    rules: list[str] = []
    for keys, rows in sorted(by_keys.items()):
        def _sort_key(r: dict):
            vals = _override_values(r.get("overrides") or {})
            # Values may include nested dicts; stringify for a total order.
            return (json.dumps(vals, sort_keys=True, default=str), float(r.get("proxy") or 0.0))

        rows = sorted(rows, key=_sort_key)
        kept_vals: list = []
        first_miss = None
        for row in rows:
            vals = _override_values(row.get("overrides") or {})
            parent = row.get("parent_proxy")
            parent_proxy = None if parent is None else float(parent)
            proxy = float(row["proxy"])
            if row.get("kept") is not False and parent_proxy is not None:
                if proxy > parent_proxy + float(min_delta) - 1e-15:
                    kept_vals.append(vals)
                continue
            if row.get("kept") is False:
                delta = (
                    0.0
                    if parent_proxy is None
                    else abs(proxy - parent_proxy)
                )
                if delta < NEAR_TIE:
                    continue
                if first_miss is None:
                    first_miss = vals
        if not kept_vals and first_miss is None:
            continue
        key_label = "+".join(keys)
        if kept_vals and first_miss is not None:
            last_kept = kept_vals[-1]
            last_s = ", ".join(str(v) for v in last_kept)
            miss_s = ", ".join(str(v) for v in first_miss)
            rules.append(
                f"{key_label}: kept through {last_s}, {miss_s} did not rise; "
                "do not step further."
            )
        elif kept_vals:
            last_s = ", ".join(str(v) for v in kept_vals[-1])
            rules.append(f"{key_label}: kept through {last_s}.")
        elif first_miss is not None:
            miss_s = ", ".join(str(v) for v in first_miss)
            rules.append(f"{key_label}: {miss_s} did not rise.")
    return rules


def relocate_legacy_proxy_files(root: Path) -> list[str]:
    """Move root-level proxy_*.md into dikw/wisdom/proxy/ once."""
    wisdom = Path(root) / "dikw" / "wisdom"
    dest_dir = proxy_audit_dir(root)
    dest_dir.mkdir(parents=True, exist_ok=True)
    moved: list[str] = []
    names = ["proxy_best.md"] + [f"proxy_{fam}_tune_experience.md" for fam in FAMILIES]
    for name in names:
        src = wisdom / name
        if not src.is_file():
            continue
        dest = dest_dir / name
        if dest.resolve() == src.resolve():
            continue
        if dest.exists():
            dest.unlink()
        shutil.move(str(src), str(dest))
        moved.append(name)
    return moved


def classify_subset(root: Path, row: dict) -> dict:
    """Dream against stage-6 mIoU: trap vs confirmed gain vs neither."""
    gains, pains, tip = subset_gain_pain(row["results"])
    baseline = next(
        (r for r in row["results"] if str(r.get("arm")) == "baseline"), None
    )
    tip_miou = (
        None if tip is None else stage6_miou(row["tune_root"], str(tip.get("arm")))
    )
    dep_miou = deployment_miou(root, row["subset"])
    rules = consolidate_rules(row["results"])
    proxy_rose = (
        tip is not None
        and baseline is not None
        and float(tip["proxy"]) > float(baseline["proxy"]) + 1e-12
    )
    miou_rose = (
        tip_miou is not None
        and dep_miou is not None
        and tip_miou > dep_miou + 1e-12
    )
    is_trap = bool(
        proxy_rose
        and tip_miou is not None
        and dep_miou is not None
        and tip_miou <= dep_miou + 1e-12
    )
    return {
        "subset": row["subset"],
        "family": row.get("family"),
        "gains": gains,
        "pains": pains,
        "tip": tip,
        "baseline": baseline,
        "tip_miou": tip_miou,
        "dep_miou": dep_miou,
        "rules": rules,
        "proxy_rose": proxy_rose,
        "miou_rose": miou_rose,
        "is_trap": is_trap,
    }


def write_proxy_best(root: Path, subsets: list[dict]) -> Path:
    """Distilled proxy audit under dikw/wisdom/proxy/. No rationales."""
    by_family: dict[str, list[dict]] = {fam: [] for fam in FAMILIES}
    for row in subsets:
        fam = row.get("family")
        if fam in by_family:
            by_family[fam].append(row)

    lines = [
        "# Proxy best (audit)",
        "",
        "Audit of compact-proxy search. Not loaded by propose.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "Loaded advice lives in `traps.md` and GT `best.md` / `*_tune_experience.md`.",
        "",
    ]
    for family in FAMILIES:
        lines.append(f"## {family}")
        lines.append("")
        rows = by_family[family]
        if not rows:
            lines.extend(["- none yet", ""])
            continue
        for row in rows:
            info = classify_subset(root, row)
            tip = info["tip"]
            baseline = info["baseline"]
            lines.append(f"### subset `{row['subset']}`")
            lines.append("")
            if baseline is not None:
                lines.append(f"- floor_proxy: {float(baseline['proxy']):.3f}")
            if tip is not None:
                lines.append(f"- best_proxy: {float(tip['proxy']):.3f}")
                lines.append(f"- arm: `{tip.get('arm')}`")
            if info["tip_miou"] is not None:
                lines.append(f"- stage6_mIoU: {info['tip_miou']:.3f}")
            if info["dep_miou"] is not None:
                lines.append(f"- deployment_mIoU: {info['dep_miou']:.3f}")
            if info["is_trap"]:
                lines.append("- verdict: trap (proxy rose, mIoU did not beat deployment)")
            elif info["miou_rose"]:
                lines.append("- verdict: mIoU rise")
            else:
                lines.append("- verdict: no confirmed mIoU rise")
            lines.append("")
            if info["rules"]:
                lines.append("Rules:")
                lines.append("")
                for rule in info["rules"]:
                    lines.append(f"- {rule}")
                lines.append("")
        lines.append("")
    path = proxy_best_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")
    return path


def write_proxy_experience(root: Path, family: str, subsets: list[dict]) -> Path:
    """Distilled proxy family audit under dikw/wisdom/proxy/. No rationales."""
    path = proxy_experience_path(root, family)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# Proxy {family} tune experience (audit)",
        "",
        f"Status: distilled proxy audit for family {family}. Not loaded by propose.",
        "Scores are compact proxy, not ground-truth mIoU.",
        "",
    ]
    for row in subsets:
        if row.get("family") != family:
            continue
        info = classify_subset(root, row)
        lines.append(f"## subset `{row['subset']}`")
        lines.append("")
        tip = info["tip"]
        if tip is not None:
            lines.append(
                f"- tip arm=`{tip.get('arm')}` proxy={float(tip['proxy']):.3f}"
            )
        if info["tip_miou"] is not None and info["dep_miou"] is not None:
            lines.append(
                f"- stage6_mIoU={info['tip_miou']:.3f} "
                f"deployment_mIoU={info['dep_miou']:.3f}"
            )
        if info["is_trap"]:
            lines.append("- trap: proxy rose without mIoU rise")
        elif info["miou_rose"]:
            lines.append("- confirmed: stage-6 mIoU beat deployment")
        for rule in info["rules"]:
            lines.append(f"- rule: {rule}")
        lines.append("")
    path.write_text("\n".join(lines).rstrip() + "\n")
    return path


def write_traps(root: Path, subsets: list[dict]) -> Path:
    """Short trap note per family: proxy rose and stage-6 mIoU did not beat deployment."""
    by_family: dict[str, list[str]] = {fam: [] for fam in FAMILIES}
    for row in subsets:
        fam = row.get("family")
        if fam not in by_family:
            continue
        info = classify_subset(root, row)
        if not info["is_trap"]:
            continue
        tip = info["tip"]
        rule = info["rules"][0] if info["rules"] else _format_overrides(
            (tip or {}).get("overrides") or {}
        )
        # Keep only the knob sequence part before the trailing advice when present.
        knob = rule.split(";")[0].strip().rstrip(".") if rule else "(unknown)"
        dep = info["dep_miou"]
        tip_m = info["tip_miou"]
        by_family[fam].append(
            f"- `{row['subset']}` {knob}; proxy rose, mIoU did not beat deployment "
            f"({dep:.3f} -> {tip_m:.3f})"
        )

    lines = [
        "# Proxy traps",
        "",
        "Proxy rises whose stage-6 mIoU did not beat deployment.",
        "Loaded by propose as warnings. No rationales.",
        "",
    ]
    for family in FAMILIES:
        lines.append(f"## {family}")
        lines.append("")
        entries = by_family[family]
        if not entries:
            lines.append("- none yet")
        else:
            lines.extend(entries)
        lines.append("")
    path = traps_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines).rstrip() + "\n")
    return path


def _append_family_experience_rule(
    root: Path, family: str, *, arm: str, subset: str, miou: float, overrides: dict
) -> None:
    path = family_experience_path(root, family)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file():
        text = path.read_text()
        if f"## {arm}" in text and f"Subset: `{subset}`" in text:
            return
    else:
        text = f"# {family.capitalize()} tune experience\n\n"
    block = "\n".join(
        [
            f"## {arm}",
            "",
            f"Subset: `{subset}`.",
            f"Mean IoU: **{miou:.3f}**.",
            f"Intervention: overrides `{json.dumps(overrides or {}, sort_keys=True)}`.",
            "Applicability: Stage-6 mIoU beat deployment on this subset.",
            "Falsifier: Stage-6 mIoU does not beat deployment mIoU.",
            "",
        ]
    )
    path.write_text(text.rstrip() + "\n\n" + block)


def _append_best_gain(
    root: Path,
    family: str,
    *,
    arm: str,
    subset: str,
    miou: float,
    dep_miou: float,
    overrides: dict,
) -> None:
    path = Path(root) / "dikw" / "wisdom" / "best.md"
    if not path.is_file():
        return
    text = path.read_text()
    marker = f"arm=`{arm}`"
    if marker in text and subset in text:
        return
    section = f"## {family}"
    start = text.find(section)
    if start < 0:
        return
    rest = text[start + len(section) :]
    nxt = rest.find("\n## ")
    section_end = len(text) if nxt < 0 else start + len(section) + nxt
    body = text[start:section_end]
    ov = _format_overrides(overrides)
    gain_line = (
        f"- {dep_miou:.3f} -> {miou:.3f} | {ov} | "
        f"refinement stage-6 on `{subset}` | {marker}"
    )
    if "### Gain" in body:
        # Insert after Gain header's blank line block, before ### Pain if present.
        gain_idx = body.find("### Gain")
        after = body[gain_idx:]
        pain_idx = after.find("\n### Pain")
        if pain_idx < 0:
            insert_at = len(body)
            new_body = body.rstrip() + "\n" + gain_line + "\n"
        else:
            abs_pain = gain_idx + pain_idx
            # If Gain says "- none yet", replace it.
            gain_block = body[gain_idx:abs_pain]
            if "- none yet" in gain_block:
                gain_block = re.sub(
                    r"- none yet\n?",
                    gain_line + "\n",
                    gain_block,
                    count=1,
                )
                new_body = body[:gain_idx] + gain_block + body[abs_pain:]
            else:
                new_body = (
                    body[:abs_pain].rstrip() + "\n" + gain_line + "\n" + body[abs_pain:]
                )
    else:
        new_body = body.rstrip() + "\n\n### Gain\n\n" + gain_line + "\n"
    path.write_text(text[:start] + new_body + text[section_end:])


def append_miou_confirmed(root: Path, subsets: list[dict]) -> list[str]:
    """Append short mIoU rules only where stage-6 beat deployment."""
    written: list[str] = []
    for row in subsets:
        fam = row.get("family")
        if fam not in FAMILIES:
            continue
        info = classify_subset(root, row)
        if not info["miou_rose"] or info["tip"] is None:
            continue
        tip = info["tip"]
        arm = str(tip.get("arm") or "")
        overrides = tip.get("overrides") or {}
        _append_family_experience_rule(
            root,
            fam,
            arm=arm,
            subset=row["subset"],
            miou=float(info["tip_miou"]),
            overrides=overrides,
        )
        _append_best_gain(
            root,
            fam,
            arm=arm,
            subset=row["subset"],
            miou=float(info["tip_miou"]),
            dep_miou=float(info["dep_miou"]),
            overrides=overrides,
        )
        written.append(f"{row['subset']}:{arm}")
    return written


def cited_kept_arms(results: list[dict]) -> set[str]:
    names = {"baseline"}
    for row in results:
        if row.get("kept") is False:
            continue
        arm = str(row.get("arm") or "").strip()
        if arm:
            names.add(arm)
    return names


def delete_no_progress(
    root: Path, subsets: list[dict], *, dry_run: bool = False
) -> list[str]:
    """Delete unkept stage trees. Keep *_result.json and kept/baseline arms."""
    deleted: list[str] = []
    root = Path(root).resolve()
    for row in subsets:
        tune_root = Path(row["tune_root"])
        keep = cited_kept_arms(row["results"])
        for result in sorted(tune_root.glob("*_result.json")):
            arm = result.name[: -len("_result.json")]
            if arm in keep:
                continue
            for path in (
                tune_root / arm,
                tune_root / "params" / arm,
                tune_root / f"{arm}_stages.log",
            ):
                if not path.exists():
                    continue
                rel = str(path.relative_to(root))
                if dry_run:
                    deleted.append(rel)
                    continue
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink()
                deleted.append(rel)
    return deleted


def scan_refinement_tune_conflicts(root: Path, subsets: list[dict]) -> list[dict]:
    """Prior tune conflicts plus proxy-vs-mIoU disagreement when observed."""
    conflicts = list(scan_prior_tune_conflicts(root))
    worse: list[str] = []
    for row in subsets:
        info = classify_subset(root, row)
        if not info["is_trap"] or info["tip"] is None or info["baseline"] is None:
            continue
        tip = info["tip"]
        baseline = info["baseline"]
        worse.append(
            f"{row['subset']} proxy {float(baseline['proxy']):.3f}->{float(tip['proxy']):.3f} "
            f"mIoU {info['dep_miou']:.3f}->{info['tip_miou']:.3f}"
        )
    if worse:
        conflicts.append(
            _conflict(
                "proxy_rise_not_miou_rise",
                "A kept compact-proxy rise on a deployment subset does not raise ground-truth mIoU.",
                [
                    "Raise the compact proxy without labels, then score the tip with stage 6.",
                    "Replace deployment only when stage-6 mIoU is strictly higher.",
                    "Record the chain as a trap in dikw/wisdom/proxy/traps.md.",
                ],
                [
                    "Proxy and mIoU can move in opposite directions.",
                    *worse,
                ],
            )
        )
    return conflicts


def scan_refinement_architecture(
    root: Path, *, best_before: str | None, subsets: list[dict]
) -> list[dict]:
    """Refinement close contracts, plus prior audit when this is a full repo tree."""
    findings: list[dict] = []
    if (Path(root) / "agents" / "prior_agent").is_dir():
        findings.extend(scan_prior_architecture(root))
    wisdom = Path(root) / "dikw" / "wisdom"
    leftover = [
        p.name
        for p in (
            wisdom / "proxy_best.md",
            *(wisdom / f"proxy_{fam}_tune_experience.md" for fam in FAMILIES),
        )
        if p.is_file()
    ]
    if leftover:
        findings.append(
            _conflict(
                "proxy_wisdom_at_root",
                "Proxy audit files still sit at dikw/wisdom/ root.",
                [
                    "Move proxy_*.md under dikw/wisdom/proxy/.",
                    "Propose loads traps.md, not proxy ledgers.",
                ],
                leftover,
            )
        )
    proxy_best = proxy_best_path(root)
    if proxy_best.is_file():
        text = proxy_best.read_text()
        if "Mean IoU:" in text and "stage6_mIoU" not in text:
            findings.append(
                _conflict(
                    "proxy_best_labelled_as_miou",
                    "`proxy_best.md` labels proxy scores as Mean IoU.",
                    ["Record compact proxy as proxy."],
                    ["Ground-truth mIoU belongs only in stage6_mIoU lines or GT best.md."],
                )
            )
    for row in subsets:
        keep = cited_kept_arms(row["results"])
        tune_root = Path(row["tune_root"])
        for arm in sorted(keep):
            result = tune_root / f"{arm}_result.json"
            if not result.is_file():
                findings.append(
                    _conflict(
                        "refinement_prune_deleted_kept_result",
                        f"Kept arm `{arm}` lost its `*_result.json` on subset {row['subset']}.",
                        ["Keep every kept and baseline result json."],
                        ["Prune deletes stage trees for unkept arms only."],
                    )
                )
    return findings


def close_plan(
    root: Path,
    family: str | None = None,
    *,
    dry_run: bool = False,
    model: str = "opus",
) -> dict:
    """End proxy refinement (sleep / dream).

    1. Relocate legacy proxy ledgers under dikw/wisdom/proxy/.
    2. Consolidate ladders; write distilled audit + traps.md.
    3. Append short mIoU rules only where stage-6 beat deployment.
    4. Delete unkept stage trees (keep *_result.json).
    5. Merge tune_conflicts.md and architecture audit.
    """
    root = Path(root).resolve()
    fam = None if family is None else family.strip().lower()
    if fam is not None and fam not in FAMILIES:
        raise ValueError(f"unknown_family:{family}")

    best_path = root / "dikw" / "wisdom" / "best.md"
    best_before = best_path.read_text() if best_path.is_file() else None

    all_subsets = list_refined_subsets(root)
    for row in all_subsets:
        row["tune_root"] = refinement_root(root, model) / row["subset"]
        row["results"] = load_subset_results(row["tune_root"])

    target = (
        all_subsets
        if fam is None
        else [row for row in all_subsets if row.get("family") == fam]
    )

    experience_paths: list[str] = []
    proxy_best = None
    traps = None
    leftovers: list[str] = []
    relocated: list[str] = []
    miou_appended: list[str] = []
    if not dry_run:
        relocated = relocate_legacy_proxy_files(root)
        proxy_best = write_proxy_best(root, all_subsets)
        families_to_write = FAMILIES if fam is None else (fam,)
        for name in families_to_write:
            path = write_proxy_experience(root, name, all_subsets)
            experience_paths.append(str(path))
        traps = write_traps(root, all_subsets)
        miou_appended = append_miou_confirmed(root, target if fam else all_subsets)
        leftovers = delete_no_progress(root, target if fam else all_subsets, dry_run=False)
        all_subsets = list_refined_subsets(root)
        for row in all_subsets:
            row["tune_root"] = refinement_root(root, model) / row["subset"]
            row["results"] = load_subset_results(row["tune_root"])
    else:
        leftovers = delete_no_progress(
            root, target if fam else all_subsets, dry_run=True
        )

    tune = scan_refinement_tune_conflicts(root, all_subsets)
    architecture_open = scan_refinement_architecture(
        root, best_before=best_before, subsets=all_subsets
    )
    architecture_repaired: list[str] = []
    tune_file = None if dry_run else write_tune_conflicts(root, tune)
    architecture_file = None
    if not dry_run:
        architecture_file = write_architecture_audit(root, architecture_open)
        if architecture_open:
            architecture_repaired = repair_architecture_findings(root, architecture_open)
            architecture_open = scan_refinement_architecture(
                root, best_before=best_before, subsets=all_subsets
            )
            architecture_file = write_architecture_audit(root, architecture_open)

    return {
        "family": fam,
        "model": model,
        "proxy_best": str(proxy_best) if proxy_best else None,
        "traps": str(traps) if traps else None,
        "experience": experience_paths,
        "relocated": relocated,
        "miou_appended": miou_appended,
        "leftovers": leftovers,
        "tune_conflicts": tune,
        "tune_conflicts_path": str(tune_file) if tune_file else None,
        "architecture_audit": architecture_open,
        "architecture_audit_path": str(architecture_file) if architecture_file else None,
        "architecture_repaired": architecture_repaired,
        "architecture_ok": not architecture_open,
        "best_md_changed": (
            best_before is not None
            and best_path.is_file()
            and best_path.read_text() != best_before
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="refinement_agent.close_plan")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument(
        "--family",
        default=None,
        choices=sorted(FAMILIES),
        help="Limit prune/experience rewrite to one family (default: all)",
    )
    parser.add_argument("--model", default="opus")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    summary = close_plan(
        args.root, family=args.family, dry_run=args.dry_run, model=args.model
    )
    print(json.dumps(summary, indent=2), flush=True)
    if not summary.get("architecture_ok", True):
        print(
            "ARCHITECTURE_AUDIT_OPEN: auto-repair exhausted; "
            "fix every remaining open finding now, then re-run close_plan.",
            flush=True,
        )
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
