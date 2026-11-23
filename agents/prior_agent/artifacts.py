from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

STAGE_PRODUCTS: dict[int, tuple[str, ...]] = {
    1: ("unwrapped.csv",),
    2: ("denoised.csv",),
    3: ("enhanced.csv", "depth_map.npy"),
    4: ("initial_points.csv",),
    5: ("final.csv",),
}

LABEL_NAMES = {
    0: "background",
    1: "K",
    2: "B1",
    3: "A1",
    4: "A2",
    5: "A3",
    6: "B2",
}


def _file_digest(path: Path) -> str | None:
    if not path.is_file():
        return None
    import hashlib

    h = hashlib.sha256()
    with path.open("rb") as fp:
        while True:
            block = fp.read(1 << 20)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def _summary_numeric(series: pd.Series) -> dict:
    values = pd.to_numeric(series, errors="coerce").dropna().to_numpy()
    if values.size == 0:
        return {"count": 0}
    return {
        "count": int(values.size),
        "p50": float(np.median(values)),
        "p10": float(np.percentile(values, 10)),
        "p90": float(np.percentile(values, 90)),
    }


def _csv_diff(parent: Path, child: Path) -> dict:
    if not parent.is_file() or not child.is_file():
        return {
            "match": False,
            "reason": "missing_file",
            "parent_exists": parent.is_file(),
            "child_exists": child.is_file(),
        }
    if _file_digest(parent) == _file_digest(child):
        with parent.open() as fp:
            rows = sum(1 for _ in fp) - 1
        return {"match": True, "rows": int(rows)}
    parent_df = pd.read_csv(parent)
    child_df = pd.read_csv(child)
    out: dict = {
        "match": False,
        "parent_rows": int(len(parent_df)),
        "child_rows": int(len(child_df)),
        "aligned": len(parent_df) == len(child_df),
    }
    if len(parent_df) != len(child_df):
        if "pred" in parent_df.columns and "pred" in child_df.columns:
            out["parent_class_counts"] = {
                LABEL_NAMES.get(int(k), str(k)): int(v)
                for k, v in parent_df["pred"].value_counts().items()
            }
            out["child_class_counts"] = {
                LABEL_NAMES.get(int(k), str(k)): int(v)
                for k, v in child_df["pred"].value_counts().items()
            }
        return out
    changed = None
    for col in parent_df.columns.intersection(child_df.columns):
        left = parent_df[col]
        right = child_df[col]
        if left.equals(right):
            continue
        if changed is None:
            try:
                changed = ~(left.fillna("__na__") == right.fillna("__na__"))
            except Exception:
                changed = left.astype(str) != right.astype(str)
        else:
            try:
                changed = changed | ~(left.fillna("__na__") == right.fillna("__na__"))
            except Exception:
                changed = changed | (left.astype(str) != right.astype(str))
    if changed is None:
        out["match"] = True
        return out
    n_changed = int(changed.sum())
    out["changed_rows"] = n_changed
    if "pred" in parent_df.columns and "pred" in child_df.columns:
        transitions: dict[str, int] = {}
        for before, after in zip(
            parent_df.loc[changed, "pred"].to_numpy(),
            child_df.loc[changed, "pred"].to_numpy(),
        ):
            key = f"{LABEL_NAMES.get(int(before), before)}->{LABEL_NAMES.get(int(after), after)}"
            transitions[key] = transitions.get(key, 0) + 1
        out["label_transitions"] = dict(
            sorted(transitions.items(), key=lambda item: (-item[1], item[0]))[:20]
        )
        if "pred_ring" in child_df.columns:
            rings = child_df.loc[changed, "pred_ring"].value_counts()
            out["changed_pred_rings"] = {str(int(k)): int(v) for k, v in rings.items()}
        for col in ("r", "theta", "intensity"):
            if col in child_df.columns:
                out[f"changed_{col}"] = _summary_numeric(child_df.loc[changed, col])
    return out


def _npy_diff(parent: Path, child: Path) -> dict:
    if not parent.is_file() or not child.is_file():
        return {
            "match": False,
            "reason": "missing_file",
            "parent_exists": parent.is_file(),
            "child_exists": child.is_file(),
        }
    if _file_digest(parent) == _file_digest(child):
        return {"match": True}
    left = np.load(parent)
    right = np.load(child)
    if left.shape != right.shape:
        return {
            "match": False,
            "parent_shape": list(left.shape),
            "child_shape": list(right.shape),
        }
    changed = int(np.sum(left != right))
    return {
        "match": changed == 0,
        "changed_cells": changed,
        "shape": list(left.shape),
    }


def diff_stage_products(parent_dir: Path | None, child_dir: Path) -> dict:
    stages: dict[str, dict] = {}
    first_changed: int | None = None
    for stage, names in STAGE_PRODUCTS.items():
        stage_report: dict[str, dict] = {}
        stage_match = True
        for name in names:
            parent_path = (parent_dir / name) if parent_dir is not None else None
            child_path = child_dir / name
            if name.endswith(".npy"):
                report = (
                    _npy_diff(parent_path, child_path)
                    if parent_path is not None
                    else {"match": False, "reason": "no_parent"}
                )
            else:
                report = (
                    _csv_diff(parent_path, child_path)
                    if parent_path is not None
                    else {"match": False, "reason": "no_parent"}
                )
            stage_report[name] = report
            if not report.get("match"):
                stage_match = False
        stages[str(stage)] = {"match": stage_match, "files": stage_report}
        if not stage_match and first_changed is None:
            first_changed = stage
    return {
        "parent": None if parent_dir is None else parent_dir.name,
        "child": child_dir.name,
        "first_changed_stage": first_changed,
        "stages": stages,
    }


def write_arm_diff(
    tune_root: Path,
    arm_name: str,
    parent_name: str | None,
) -> Path:
    child_dir = tune_root / arm_name
    parent_dir = tune_root / parent_name if parent_name else None
    if parent_dir is not None and not parent_dir.is_dir():
        parent_dir = None
    report = diff_stage_products(parent_dir, child_dir)
    out = tune_root / f"{arm_name}_diff.json"
    out.write_text(json.dumps(report, indent=2) + "\n")
    return out
