from dataclasses import asdict, is_dataclass
from hashlib import sha256
import json
import math
from pathlib import Path
from typing import Any


OBJECTIVE = "final_3d_semantic_miou"


def canonical(value: Any) -> bytes:
    def convert(item):
        if is_dataclass(item):
            return asdict(item)
        if isinstance(item, Path):
            return str(item)
        raise TypeError(type(item).__name__)
    return json.dumps(value, default=convert, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value: Any) -> str:
    return sha256(canonical(value)).hexdigest()


def finite(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError("non_finite_measurement")
    return float(value)
