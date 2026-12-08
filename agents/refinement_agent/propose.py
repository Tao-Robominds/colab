"""LLM proposal for one refinement try."""
from __future__ import annotations

import json
import os
import re
import socket
import ssl
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from prior_agent.runner import ALLOWED_FILES, filter_overrides


def _ssl_context() -> ssl.SSLContext:
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()

MODEL_ENV = {
    "opus": "LLM_MODEL_OPUS",
    "gpt": "LLM_MODEL_GPT",
    "gemini": "LLM_MODEL_GEMINI",
}

ENV_KEYS = (
    "LLM_BASE_URL",
    "LLM_API_KEY",
    "LLM_MAX_OUTPUT_TOKENS",
    "LLM_TOKEN_FIELD",
    "LLM_TIMEOUT_SECONDS",
    "LLM_MODEL_OPUS",
    "LLM_MODEL_GPT",
    "LLM_MODEL_GEMINI",
)


def load_env_file(root: Path) -> dict[str, str]:
    """Load KEY=VALUE pairs from .env without printing secrets."""
    path = Path(root) / ".env"
    loaded: dict[str, str] = {}
    if not path.is_file():
        return loaded
    for line in path.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if not text or text.startswith("#") or "=" not in text:
            continue
        key, value = text.split("=", 1)
        key = key.strip()
        value = value.strip().strip("'").strip('"')
        loaded[key] = value
        if key in ENV_KEYS or key.startswith("LLM_"):
            os.environ.setdefault(key, value)
    return loaded


def resolve_model(model: str) -> str:
    key = (model or "").strip().lower()
    if key not in MODEL_ENV:
        raise ValueError(f"unknown_model:{model}")
    env_name = MODEL_ENV[key]
    value = (os.environ.get(env_name) or "").strip()
    if not value:
        raise RuntimeError(f"missing_env:{env_name}")
    return value


def family_experience_path(
    root: Path,
    family: str,
    *,
    wisdom_dir: Path | None = None,
) -> Path:
    base = Path(wisdom_dir) if wisdom_dir is not None else Path(root) / "dikw" / "wisdom"
    return base / f"{family}_tune_experience.md"


def traps_path(root: Path) -> Path:
    return Path(root) / "dikw" / "wisdom" / "proxy" / "traps.md"


DEFAULT_OBJECTIVE = (
    "raise the SC+PQ regulation proxy score "
    "(SC base + pq_ret retention correction)."
)


def _read_family_section(path: Path, family: str, *, missing: str) -> str:
    if not path.is_file():
        return ""
    text = path.read_text(encoding="utf-8")
    marker = f"## {family}"
    start = text.find(marker)
    if start < 0:
        if missing == "empty":
            return ""
        raise RuntimeError(f"{missing}:{family}")
    rest = text[start + len(marker) :]
    nxt = rest.find("\n## ")
    section = rest if nxt < 0 else rest[:nxt]
    return marker + section.strip("\n") + "\n"


def read_family_best_section(
    root: Path,
    family: str,
    *,
    best_path: Path | None = None,
) -> str:
    path = (
        Path(best_path)
        if best_path is not None
        else Path(root) / "dikw" / "wisdom" / "best.md"
    )
    return _read_family_section(path, family, missing="best_section_missing")


def read_family_traps_section(root: Path, family: str) -> str:
    """Family section of dikw/wisdom/proxy/traps.md. Missing → empty string."""
    return _read_family_section(traps_path(root), family, missing="empty")


def _allowed_keys_text() -> str:
    lines = []
    for fname, keys in ALLOWED_FILES.items():
        joined = ", ".join(sorted(keys))
        lines.append(f"- `{fname}`: {joined}")
    return "\n".join(lines)


ALLOWED_K_LAYOUTS = ("repeating_pattern", "fixed_order", "irregular")
SC_EDGE_WEAK = 0.85


def load_k_layout(root: Path, subset_id: str) -> str:
    """Read k_layout for one subset from tunnel_meta.json."""
    path = Path(root) / "configs" / "meta" / "tunnel_meta.json"
    meta = json.loads(path.read_text(encoding="utf-8"))
    entry = meta.get(subset_id)
    if not isinstance(entry, dict):
        raise ValueError(f"tunnel_meta_missing:{subset_id}")
    layout = str(entry.get("k_layout") or "").strip()
    if layout not in ALLOWED_K_LAYOUTS:
        raise ValueError(f"unknown_k_layout:{subset_id}:{layout}")
    return layout


def layout_guidance(
    k_layout: str,
    *,
    sc_edge: float | None = None,
) -> str:
    """Short search prior from k_layout for the propose prompt."""
    layout = (k_layout or "").strip()
    if layout not in ALLOWED_K_LAYOUTS:
        raise ValueError(f"unknown_k_layout:{layout}")
    lines = [
        "## K layout prior",
        f"k_layout={layout}",
    ]
    if layout == "repeating_pattern":
        lines.append(
            "K steps by a fixed phase from ring to ring (repeating pattern)."
        )
        edge = None if sc_edge is None else float(sc_edge)
        if edge is not None and edge < SC_EDGE_WEAK:
            lines.extend(
                [
                    f"Parent sc_edge={edge:.6f} is below {SC_EDGE_WEAK:.2f}.",
                    "Prefer ring_theta_split, ring_label_shifts, mirror_k_geometry, "
                    "angle, or a stage 1-4 file "
                    "(parameters_unfolding.json, parameters_denoising.json, "
                    "parameters_enhancing.json, parameters_detecting.json).",
                    "Do not propose another dark_lining_below / proud_radius_m / "
                    "proud_residual_mm ladder; those only raise sc_fill.",
                ]
            )
        else:
            lines.append(
                "Prefer identity keys (ring_theta_split, ring_label_shifts, "
                "mirror_k_geometry, angle) when lining phase is wrong."
            )
    elif layout == "fixed_order":
        lines.extend(
            [
                "K stays in the same place on every ring (fixed order).",
                "Do not use ring_label_shifts or ring_theta_split.",
            ]
        )
    else:
        lines.extend(
            [
                "K placement is irregular across rings.",
                "Do not copy a staggered ring-2 split from family best.md.",
                "Prefer detection or SAM structure keys.",
            ]
        )
    return "\n".join(lines)


def build_prompt(
    *,
    family: str,
    subset_id: str,
    experience_text: str,
    best_section: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict[str, float],
    tried: list[dict],
    k_layout: str,
    traps_section: str = "",
    objective: str | None = None,
    include_traps: bool = True,
) -> str:
    tried_lines = []
    for row in tried:
        kept = "kept" if row.get("kept") else "rejected"
        tried_lines.append(
            f"- {row.get('arm')}: proxy={row.get('proxy')} ({kept}); "
            f"overrides={json.dumps(row.get('overrides') or {}, sort_keys=True)}"
        )
    if not tried_lines:
        tried_lines = ["- none yet"]
    sc_edge = parent_features.get("sc_edge")
    edge = None if sc_edge is None else float(sc_edge)
    obj = (objective or DEFAULT_OBJECTIVE).strip()
    if not obj.lower().startswith("raise "):
        obj = f"raise {obj}"
    if obj.endswith("."):
        obj_line = f"Objective: {obj}"
    else:
        obj_line = f"Objective: {obj}."
    lines = [
        "You refine tunnel lining segmentation parameters without ground truth.",
        f"Family: {family}. Subset: {subset_id}.",
        obj_line,
        "Return one JSON object only, no markdown fences:",
        '{"name":"short_arm_name","overrides":{"parameters_sam.json":{"key":value}},'
        '"rationale":"one paragraph"}',
        "Overrides must use only these files and keys:",
        _allowed_keys_text(),
        "",
        layout_guidance(k_layout, sc_edge=edge),
        "",
        "## Family gain and pain",
        best_section.strip(),
        "",
        "## Family tune experience",
        experience_text.strip(),
        "",
    ]
    if include_traps:
        traps_block = (traps_section or "").strip() or "(none yet)"
        lines.extend(
            [
                "## Proxy traps",
                "Proxy rises that did not beat deployment mIoU. Avoid repeating them.",
                traps_block,
                "",
            ]
        )
    lines.extend(
        [
            "## Current parent",
            f"proxy={parent_proxy:.6f}",
            f"features={json.dumps(parent_features, sort_keys=True)}",
            "parameters=",
            json.dumps(parent_params, indent=2, sort_keys=True),
            "",
            "## Tries already run on this subset",
            *tried_lines,
            "",
            "Propose one new legal override set that can raise the proxy.",
        ]
    )
    return "\n".join(lines)


def _extract_json(text: str) -> dict:
    raw = (text or "").strip()
    if not raw:
        raise ValueError("empty_llm_response")
    fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.DOTALL)
    if fence:
        raw = fence.group(1)
    else:
        start = raw.find("{")
        end = raw.rfind("}")
        if start < 0 or end < start:
            raise ValueError("llm_json_missing")
        raw = raw[start : end + 1]
    data = json.loads(raw)
    if not isinstance(data, dict):
        raise ValueError("llm_json_not_object")
    return data


def parse_proposal(text: str, *, family: str) -> dict:
    data = _extract_json(text)
    name = str(data.get("name") or "").strip()
    if not name:
        raise ValueError("proposal_name_missing")
    overrides = filter_overrides(data.get("overrides") or {}, family=family)
    if not overrides:
        raise ValueError("proposal_overrides_empty")
    rationale = str(data.get("rationale") or "").strip()
    return {"name": name, "overrides": overrides, "rationale": rationale}


def _dig_a_record(hostname: str, nameserver: str = "8.8.8.8") -> str | None:
    try:
        proc = subprocess.run(
            ["dig", "+short", "A", hostname, f"@{nameserver}"],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    for line in (proc.stdout or "").splitlines():
        text = line.strip()
        if re.fullmatch(r"\d+\.\d+\.\d+\.\d+", text):
            return text
    return None


def _force_host_ip(hostname: str, ip: str):
    """Temporarily map hostname to ip for urllib DNS lookups."""
    original = socket.getaddrinfo

    def patched(host, port, family=0, type=0, proto=0, flags=0):
        if host == hostname:
            host = ip
        return original(host, port, family, type, proto, flags)

    socket.getaddrinfo = patched
    return original


def chat_completion(
    *,
    model: str,
    prompt: str,
    base_url: str | None = None,
    api_key: str | None = None,
    timeout: float | None = None,
) -> str:
    url_base = (base_url or os.environ.get("LLM_BASE_URL") or "").rstrip("/")
    key = api_key if api_key is not None else (os.environ.get("LLM_API_KEY") or "")
    if not url_base:
        raise RuntimeError("missing_env:LLM_BASE_URL")
    if not key:
        raise RuntimeError("missing_env:LLM_API_KEY")
    model_name = resolve_model(model) if model in MODEL_ENV else model
    token_field = (os.environ.get("LLM_TOKEN_FIELD") or "max_tokens").strip()
    # Cap request size: some gateways reject multi-million token fields.
    max_tokens = min(int(os.environ.get("LLM_MAX_OUTPUT_TOKENS") or "4096"), 8192)
    if timeout is None:
        timeout = float(os.environ.get("LLM_TIMEOUT_SECONDS") or "300")
    body = {
        "model": model_name,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You propose parameter overrides for a tunnel lining pipeline. "
                    "Reply with one JSON object only."
                ),
            },
            {"role": "user", "content": prompt},
        ],
        token_field: max_tokens,
        "temperature": 0.2,
    }
    request = urllib.request.Request(
        f"{url_base}/chat/completions",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {key}",
        },
        method="POST",
    )
    host = urlparse(url_base).hostname
    original_getaddrinfo = None
    payload: dict
    try:
        if host:
            try:
                socket.getaddrinfo(host, 443)
            except OSError:
                ip = _dig_a_record(host)
                if ip:
                    original_getaddrinfo = _force_host_ip(host, ip)
        with urllib.request.urlopen(
            request, timeout=timeout, context=_ssl_context()
        ) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"llm_http_{exc.code}:{detail[:500]}") from exc
    finally:
        if original_getaddrinfo is not None:
            socket.getaddrinfo = original_getaddrinfo
    choices = payload.get("choices") or []
    if not choices:
        raise RuntimeError("llm_empty_choices")
    message = choices[0].get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text") or ""))
            else:
                parts.append(str(item))
        content = "".join(parts)
    if not isinstance(content, str) or not content.strip():
        raise RuntimeError("llm_empty_content")
    return content


def propose_try(
    root: Path,
    *,
    family: str,
    subset_id: str,
    model: str,
    parent_params: dict,
    parent_proxy: float,
    parent_features: dict[str, float],
    tried: list[dict],
    wisdom_dir: Path | None = None,
    best_path: Path | None = None,
    objective: str | None = None,
    include_traps: bool = True,
) -> dict:
    load_env_file(root)
    experience_path = family_experience_path(root, family, wisdom_dir=wisdom_dir)
    experience_text = experience_path.read_text(encoding="utf-8")
    best_section = read_family_best_section(root, family, best_path=best_path)
    traps_section = (
        read_family_traps_section(root, family) if include_traps else ""
    )
    k_layout = load_k_layout(root, subset_id)
    prompt = build_prompt(
        family=family,
        subset_id=subset_id,
        experience_text=experience_text,
        best_section=best_section,
        parent_params=parent_params,
        parent_proxy=parent_proxy,
        parent_features=parent_features,
        tried=tried,
        k_layout=k_layout,
        traps_section=traps_section,
        objective=objective,
        include_traps=include_traps,
    )
    raw = chat_completion(model=model, prompt=prompt)
    proposal = parse_proposal(raw, family=family)
    proposal["prompt"] = prompt
    proposal["raw"] = raw
    return proposal
