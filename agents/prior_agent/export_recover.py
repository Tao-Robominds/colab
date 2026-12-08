"""Export small parameter kits into recover/ for remote rebuild without data/."""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

from prior_agent.deployment_best import DONORS, PACK_REL

PARAM_FILES = (
    "parameters_denoising.json",
    "parameters_detecting.json",
    "parameters_enhancing.json",
    "parameters_family.json",
    "parameters_sam.json",
    "parameters_unfolding.json",
)

FAMILY_SCAN = {
    "staggered": "1-1",
    "complex": "5-1",
    "continuous": "3-1",
}


def find_params_dir(root: Path, arm: str) -> Path | None:
    name = Path(arm).name
    hits = sorted(root.glob(f"data/development/**/tune/params/{name}"))
    if hits:
        return hits[0]
    direct = root / arm
    if (direct / "parameters_sam.json").is_file():
        return direct
    return None


def copy_pack(src: Path, dest: Path) -> list[str]:
    dest.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for name in PARAM_FILES:
        path = src / name
        if path.is_file():
            shutil.copy2(path, dest / name)
            copied.append(name)
    if "parameters_sam.json" not in copied:
        raise FileNotFoundError(f"pack_missing_sam:{src}")
    return copied


def parse_best_md(text: str) -> dict[str, dict]:
    """Family -> {tip_arm, gain_arms, best_miou, scan}."""
    families: dict[str, dict] = {}
    sections = re.split(r"^## (\w+)\s*$", text, flags=re.M)
    # sections[0]=preamble, then name, body, name, body...
    for i in range(1, len(sections), 2):
        family = sections[i].strip().lower()
        body = sections[i + 1]
        tip_match = re.search(r"^- arm: `([^`]+)`", body, flags=re.M)
        best_match = re.search(r"^- best: ([0-9.]+)", body, flags=re.M)
        scan_match = re.search(r"^- scan: (\S+)", body, flags=re.M)
        gain_arms: list[str] = []
        gain = re.search(r"### Gain\n(.*?)(?=\n### |\Z)", body, flags=re.S)
        if gain:
            gain_arms = re.findall(r"arm=`([^`]+)`", gain.group(1))
        families[family] = {
            "tip_arm": Path(tip_match.group(1)).name if tip_match else None,
            "gain_arms": [Path(a).name for a in gain_arms],
            "best_miou": float(best_match.group(1)) if best_match else None,
            "scan": scan_match.group(1) if scan_match else FAMILY_SCAN.get(family),
        }
    return families


def export_development(root: Path, out: Path, families: dict[str, dict]) -> list[dict]:
    rows: list[dict] = []
    for family, info in families.items():
        tip = info["tip_arm"]
        # Dedup while preserving gain order; tip marked even if outside Gain.
        seen: set[str] = set()
        ordered: list[tuple[str, str]] = []
        for arm in info["gain_arms"]:
            if arm not in seen:
                role = "tip" if arm == tip else "gain"
                ordered.append((role, arm))
                seen.add(arm)
        if tip and tip not in seen:
            ordered.append(("tip", tip))
            seen.add(tip)

        for role, arm in ordered:
            src = find_params_dir(root, arm)
            if src is None:
                raise FileNotFoundError(f"missing_dev_pack:{family}:{arm}")
            dest = out / "development" / family / arm
            files = copy_pack(src, dest)
            rows.append(
                {
                    "kind": "development",
                    "family": family,
                    "role": role,
                    "arm": arm,
                    "mIoU": info["best_miou"] if role == "tip" else None,
                    "source": str(src.relative_to(root)),
                    "recover": str(dest.relative_to(out.parent)),
                    "files": files,
                }
            )
    return rows


def export_deployment_tips(root: Path, out: Path) -> list[dict]:
    rows: list[dict] = []
    for family, rel in PACK_REL.items():
        src = root / rel
        if not src.is_dir():
            raise FileNotFoundError(f"missing_pack_rel:{family}:{src}")
        arm = src.name
        dest = out / "deployment" / family / arm
        files = copy_pack(src, dest)
        donor_id = next(
            (k for k, v in DONORS.items() if v["family"] == family), None
        )
        rows.append(
            {
                "kind": "deployment",
                "family": family,
                "role": "tip",
                "arm": arm,
                "donor": donor_id,
                "mIoU": DONORS[donor_id]["mIoU"] if donor_id else None,
                "source": rel,
                "recover": str(dest.relative_to(out.parent)),
                "files": files,
            }
        )
    return rows


def export_calibration(root: Path, out: Path) -> list[dict]:
    rows: list[dict] = []
    cal_out = out / "calibration"
    cal_out.mkdir(parents=True, exist_ok=True)
    for family in ("staggered", "complex", "continuous"):
        trials = root / "data" / "calibration" / family / "trials.jsonl"
        if not trials.is_file():
            raise FileNotFoundError(f"missing_trials:{trials}")
        kept: list[dict] = []
        for line in trials.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("status") != "ok":
                continue
            if row.get("phase") not in {"anchor", "sobol", "explore"}:
                continue
            kept.append(
                {
                    "arm": row.get("arm"),
                    "phase": row.get("phase"),
                    "theta": row.get("theta") or {},
                    "mIoU": row.get("mIoU"),
                }
            )
        dest = cal_out / f"{family}.jsonl"
        dest.write_text(
            "".join(json.dumps(item, sort_keys=True) + "\n" for item in kept)
        )
        rows.append(
            {
                "kind": "calibration",
                "family": family,
                "arms": len(kept),
                "source": str(trials.relative_to(root)),
                "recover": str(dest.relative_to(out.parent)),
            }
        )
    return rows


def export_refinement(root: Path, out: Path) -> list[dict]:
    rows: list[dict] = []
    base = root / "data" / "refinement" / "opus"
    if not base.is_dir():
        return rows
    for subset_dir in sorted(p for p in base.iterdir() if p.is_dir()):
        subset = subset_dir.name
        if not re.fullmatch(r"\d+-\d+", subset):
            continue
        results = sorted(subset_dir.glob("*_result.json"))
        by_arm: dict[str, dict] = {}
        for path in results:
            entry = json.loads(path.read_text())
            if not entry.get("kept"):
                continue
            arm = str(entry.get("arm") or path.name[: -len("_result.json")])
            by_arm[arm] = entry
        if not by_arm:
            continue

        # Parent-order chain from roots (parent missing or not kept).
        children: dict[str, list[str]] = {arm: [] for arm in by_arm}
        roots: list[str] = []
        for arm, entry in by_arm.items():
            parent = entry.get("parent")
            if parent in by_arm:
                children[str(parent)].append(arm)
            else:
                roots.append(arm)
        ordered: list[str] = []

        def walk(arm: str) -> None:
            if arm in ordered:
                return
            ordered.append(arm)
            for child in sorted(children.get(arm) or []):
                walk(child)

        for root_arm in sorted(roots):
            walk(root_arm)
        for arm in sorted(by_arm):
            if arm not in ordered:
                walk(arm)

        chain: list[dict] = []
        for arm in ordered:
            entry = by_arm[arm]
            src = subset_dir / "params" / arm
            dest = out / "refinement" / subset / "params" / arm
            if src.is_dir():
                files = copy_pack(src, dest)
            else:
                files = []
            chain.append(
                {
                    "arm": arm,
                    "parent": entry.get("parent"),
                    "overrides": entry.get("overrides") or {},
                    "proxy": entry.get("proxy"),
                    "parent_proxy": entry.get("parent_proxy"),
                    "action": entry.get("action"),
                    "family": entry.get("family"),
                    "params": str(dest.relative_to(out.parent)) if files else None,
                    "files": files,
                }
            )
        summary = {
            "subset": subset,
            "family": chain[0].get("family") if chain else None,
            "kept": chain,
        }
        dest_summary = out / "refinement" / f"{subset}.json"
        dest_summary.parent.mkdir(parents=True, exist_ok=True)
        dest_summary.write_text(json.dumps(summary, indent=2) + "\n")
        rows.append(
            {
                "kind": "refinement",
                "subset": subset,
                "family": summary["family"],
                "kept_arms": len(chain),
                "recover": str(dest_summary.relative_to(out.parent)),
            }
        )
    return rows


def export_all(root: Path) -> dict:
    root = Path(root).resolve()
    out = root / "recover"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    best = parse_best_md((root / "dikw/wisdom/best.md").read_text())
    manifest_rows: list[dict] = []
    manifest_rows.extend(export_development(root, out, best))
    manifest_rows.extend(export_deployment_tips(root, out))
    manifest_rows.extend(export_calibration(root, out))
    manifest_rows.extend(export_refinement(root, out))

    manifest = {
        "python": "3.12",
        "requirements": "requirements.txt",
        "scans": "data/scans",
        "sam_checkpoint": "sam4tun/segment-anything/sam_vit_h_4b8939.pth",
        "donors": DONORS,
        "pack_rel": PACK_REL,
        "entries": manifest_rows,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="prior_agent.export_recover")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
    )
    args = parser.parse_args(argv)
    manifest = export_all(args.root)
    print(
        json.dumps(
            {
                "recover": str(Path(args.root).resolve() / "recover"),
                "entries": len(manifest["entries"]),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
