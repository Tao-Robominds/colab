from __future__ import annotations

import numpy as np


def normalize_ring_theta_splits(value):
    """Accept one split object or a list of them. Empty/None yields []."""
    if value is None or value == {} or value == []:
        return []
    if isinstance(value, dict):
        return [dict(value)]
    if isinstance(value, list):
        out = []
        for item in value:
            if not isinstance(item, dict):
                raise ValueError("ring_theta_split_entry_not_object")
            out.append(dict(item))
        return out
    raise ValueError("ring_theta_split_not_object_or_list")


def split_ring_source_by_theta(
    labels,
    source_labels,
    rings,
    theta,
    *,
    ring,
    source_label,
    theta_cut,
    below_label,
    at_or_above_label,
):
    out = np.array(labels, copy=True)
    selected = (np.asarray(rings) == int(ring)) & (np.asarray(source_labels) == int(source_label))
    theta = np.asarray(theta, dtype=float)
    out[selected & (theta < float(theta_cut))] = int(below_label)
    out[selected & (theta >= float(theta_cut))] = int(at_or_above_label)
    return out


def apply_ring_theta_splits(labels, source_labels, rings, theta, value):
    out = np.array(labels, copy=True)
    for entry in normalize_ring_theta_splits(value):
        out = split_ring_source_by_theta(
            out,
            source_labels,
            rings,
            theta,
            ring=int(entry["ring"]),
            source_label=int(entry["source_label"]),
            theta_cut=float(entry["theta"]),
            below_label=int(entry["below_label"]),
            at_or_above_label=int(entry["at_or_above_label"]),
        )
    return out
