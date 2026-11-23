from dataclasses import dataclass
from statistics import mean
from typing import Mapping

from rsi4tun.contracts import OBJECTIVE, digest, finite


@dataclass(frozen=True)
class FrozenProxy:
    proxy_id: str
    feature_ids: tuple[str, ...]
    centres: tuple[float, ...]
    scales: tuple[float, ...]
    weights: tuple[float, ...]
    intercept: float
    evidence_contract_digest: str
    validation_receipt: str
    backend: str
    target: str = OBJECTIVE
    fit_rows_digest: str = ""
    fit_case_ids: tuple[str, ...] = ()
    fit_group_ids: tuple[str, ...] = ()

    def score(self, features: Mapping[str, float], contract_digest: str, backend: str) -> float:
        if self.validation_receipt in ("", "development_fit_pending"):
            raise ValueError("unvalidated_proxy")
        return self.predict(features, contract_digest, backend)

    def predict(self, features: Mapping[str, float], contract_digest: str, backend: str) -> float:
        if self.target != OBJECTIVE:
            raise ValueError("invalid_proxy_target")
        if self.evidence_contract_digest != contract_digest or self.backend != backend:
            raise ValueError("proxy_contract_mismatch")
        if not self.feature_ids or len(set(self.feature_ids)) != len(self.feature_ids):
            raise ValueError("invalid_proxy_features")
        if len({len(self.feature_ids), len(self.centres), len(self.scales), len(self.weights)}) != 1:
            raise ValueError("invalid_proxy_shape")
        result = finite(self.intercept)
        for key, centre, scale, weight in zip(self.feature_ids, self.centres, self.scales, self.weights):
            if key not in features or finite(scale) <= 0:
                raise ValueError("proxy_feature_unavailable")
            result = finite(result + finite(weight) * (finite(features[key]) - finite(centre)) / scale)
        return max(0.0, min(1.0, finite(result)))


@dataclass(frozen=True)
class DevelopmentRow:
    case_id: str
    group_id: str
    run_id: str
    features: tuple[tuple[str, float], ...]
    final_miou: float
    is_baseline: bool = False


def _validate_rows(rows: tuple[DevelopmentRow, ...]) -> None:
    run_ids = set()
    groups_by_case = {}
    for row in rows:
        if any(not isinstance(value, str) or not value.strip() for value in (row.case_id, row.group_id, row.run_id)):
            raise ValueError("missing_development_identity")
        if row.run_id in run_ids:
            raise ValueError("duplicate_development_run")
        run_ids.add(row.run_id)
        if row.case_id in groups_by_case and groups_by_case[row.case_id] != row.group_id:
            raise ValueError("inconsistent_case_group")
        groups_by_case[row.case_id] = row.group_id
        keys = [key for key, _ in row.features]
        if not keys or len(keys) != len(set(keys)) or any(not isinstance(key, str) or not key for key in keys):
            raise ValueError("invalid_development_features")
        for _, value in row.features:
            finite(value)
        if not 0 <= finite(row.final_miou) <= 1:
            raise ValueError("invalid_miou")
        if type(row.is_baseline) is not bool:
            raise ValueError("invalid_baseline_flag")


def _solve(matrix: list[list[float]], target: list[float]) -> list[float]:
    augmented = [row[:] + [value] for row, value in zip(matrix, target)]
    size = len(target)
    for col in range(size):
        pivot = max(range(col, size), key=lambda row: abs(augmented[row][col]))
        if abs(augmented[pivot][col]) < 1e-12:
            raise ValueError("singular_development_design")
        augmented[col], augmented[pivot] = augmented[pivot], augmented[col]
        scale = augmented[col][col]
        augmented[col] = [value / scale for value in augmented[col]]
        for row in range(size):
            if row != col:
                scale = augmented[row][col]
                augmented[row] = [a - scale * b for a, b in zip(augmented[row], augmented[col])]
    return [row[-1] for row in augmented]


def fit_proxy(rows: tuple[DevelopmentRow, ...], feature_ids: tuple[str, ...], *, proxy_id: str,
              evidence_contract_digest: str, backend: str, ridge: float = 1e-3) -> FrozenProxy:
    if not rows or not feature_ids or len(set(feature_ids)) != len(feature_ids) or finite(ridge) <= 0:
        raise ValueError("invalid_fit_request")
    _validate_rows(rows)
    if any(not isinstance(key, str) or not key for key in feature_ids):
        raise ValueError("invalid_fit_features")
    if any(key not in dict(row.features) for row in rows for key in feature_ids):
        raise ValueError("missing_fit_feature")
    if not proxy_id or not evidence_contract_digest or not backend:
        raise ValueError("missing_fit_provenance")
    columns = [[finite(dict(row.features)[key]) for row in rows] for key in feature_ids]
    targets = [finite(row.final_miou) for row in rows]
    if any(value < 0 or value > 1 for value in targets):
        raise ValueError("invalid_miou")
    centres = tuple(finite(mean(column)) for column in columns)
    scales = tuple(max(finite(mean(finite((value - centre) * (value - centre)) for value in column)) ** 0.5, 1e-8)
                   for column, centre in zip(columns, centres))
    design = [[1.0] + [(column[i] - centre) / scale for column, centre, scale in zip(columns, centres, scales)]
              for i in range(len(rows))]
    size = len(feature_ids) + 1
    matrix = [[sum(row[i] * row[j] for row in design) + (ridge if i == j and i else 0.0)
               for j in range(size)] for i in range(size)]
    target = [sum(row[i] * value for row, value in zip(design, targets)) for i in range(size)]
    solution = _solve(matrix, target)
    return FrozenProxy(proxy_id, feature_ids, centres, scales, tuple(finite(value) for value in solution[1:]), finite(solution[0]),
                       evidence_contract_digest, "development_fit_pending", backend, fit_rows_digest=digest(rows),
                       fit_case_ids=tuple(sorted({row.case_id for row in rows})),
                       fit_group_ids=tuple(sorted({row.group_id for row in rows})))
