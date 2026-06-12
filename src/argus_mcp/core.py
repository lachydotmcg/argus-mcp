"""Core Argus MCP tool implementations.

This module deliberately avoids importing the MCP SDK so the behavior can be
tested without a live MCP runtime. The server module is the only protocol layer.
"""

from __future__ import annotations

import os
import sys
from dataclasses import asdict, is_dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


IDENTITY_FIELDS = ("username", "name", "email", "phone", "location")


class ArgusUnavailableError(RuntimeError):
    """Raised when the Argus package cannot be imported."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _ensure_argus_importable() -> None:
    source_path = os.environ.get("ARGUS_SOURCE_PATH", "").strip()
    if source_path and source_path not in sys.path:
        sys.path.insert(0, source_path)

    try:
        __import__("argus")
    except ImportError as exc:
        raise ArgusUnavailableError(
            "Argus is not importable. Install it with `pip install -e ../argus` "
            "or set ARGUS_SOURCE_PATH to the Argus source checkout."
        ) from exc


def _check_username(username: str, timeout: float, concurrency: int) -> list[Any]:
    _ensure_argus_importable()
    from argus.enumerate import check_username

    return check_username(username, timeout=timeout, concurrency=concurrency)


def _clean_identity(identity: dict[str, str]) -> tuple[dict[str, str], list[str]]:
    _ensure_argus_importable()
    from argus.identity import clean_identity

    return clean_identity(identity)


def _generate_variants(base: str, context: str, max_variants: int) -> list[str]:
    _ensure_argus_importable()
    from argus.identity import generate_variants

    return generate_variants(base, context, max_variants=max_variants)


def _build_dorks(identity: dict[str, str]) -> list[tuple[str, str, str]]:
    _ensure_argus_importable()
    from argus.dorks import build_dorks

    return build_dorks(identity)


def _gemini_searcher(api_key: str) -> Any:
    _ensure_argus_importable()
    from argus.gemini import GeminiSearcher

    return GeminiSearcher(api_key)


def _grounded_result_class() -> Any:
    _ensure_argus_importable()
    from argus.gemini import GroundedResult

    return GroundedResult


def _site_result_class() -> Any:
    _ensure_argus_importable()
    from argus.enumerate import SiteResult

    return SiteResult


def _cse_search(query: str, api_key: str, cx: str) -> list[Any]:
    _ensure_argus_importable()
    from argus.search import cse_search

    return cse_search(query, api_key, cx)


def _summarise_hits(hits: list[Any], category: str, query: str, searcher: Any) -> str:
    _ensure_argus_importable()
    from argus.search import summarise_hits

    return summarise_hits(hits, category, query, searcher)


def _check_email_breaches(email: str, api_key: str) -> tuple[list[Any], str | None]:
    _ensure_argus_importable()
    from argus.hibp import check_email_breaches

    return check_email_breaches(email, api_key)


def _breaches_to_finding(email: str, breaches: list[Any]) -> dict[str, Any]:
    _ensure_argus_importable()
    from argus.hibp import breaches_to_finding

    return breaches_to_finding(email, breaches)


def _write_reports(subject: str, sites: list[Any], grounded: list[Any], out_dir: Path) -> dict[str, Path]:
    _ensure_argus_importable()
    from argus.report import write_reports

    return write_reports(subject, sites, grounded, out_dir)


def _dictify(value: Any) -> dict[str, Any]:
    if is_dataclass(value):
        return asdict(value)
    if isinstance(value, dict):
        return dict(value)
    return dict(getattr(value, "__dict__", {}))


def _site_to_dict(site: Any, fallback_username: str = "") -> dict[str, Any]:
    data = _dictify(site)
    status = data.get("status")
    try:
        status = int(status) if status is not None else None
    except (TypeError, ValueError):
        status = None

    return {
        "name": str(data.get("name", "")),
        "url": str(data.get("url", "")),
        "found": bool(data.get("found", False)),
        "status": status,
        "error": data.get("error"),
        "username": str(data.get("username") or fallback_username),
        **({"match_confidence": data["match_confidence"]} if "match_confidence" in data else {}),
    }


def _grounded_to_dict(result: Any) -> dict[str, Any]:
    data = _dictify(result)
    sources = data.get("sources") or []
    return {
        "category": str(data.get("category", "")),
        "query": str(data.get("query", "")),
        "summary": str(data.get("summary", "")),
        "sources": [dict(source) for source in sources],
        "error": data.get("error"),
    }


def _hit_to_dict(hit: Any) -> dict[str, Any]:
    data = _dictify(hit)
    return {
        "title": str(data.get("title", "")),
        "url": str(data.get("url", "")),
        "snippet": str(data.get("snippet", "")),
    }


def _positive_float(value: float, name: str) -> float:
    out = float(value)
    if out <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return out


def _positive_int(value: int, name: str) -> int:
    out = int(value)
    if out <= 0:
        raise ValueError(f"{name} must be greater than zero")
    return out


def _authorization_error(tool: str) -> dict[str, Any]:
    return {
        "ok": False,
        "tool": tool,
        "error": (
            "Set authorized=true only when scanning your own footprint or a "
            "target you are explicitly allowed to investigate."
        ),
    }


def _identity_from_fields(
    username: str = "",
    name: str = "",
    email: str = "",
    phone: str = "",
    location: str = "",
) -> tuple[dict[str, str], list[str]]:
    raw = {
        "username": (username or "").strip(),
        "name": (name or "").strip(),
        "email": (email or "").strip(),
        "phone": (phone or "").strip(),
        "location": (location or "").strip(),
    }
    return _clean_identity(raw)


def _gemini_key(explicit_key: str | None = None) -> str:
    return (
        (explicit_key or "").strip()
        or os.environ.get("GEMINI_API_KEY", "").strip()
        or os.environ.get("GOOGLE_API_KEY", "").strip()
    )


def _cse_credentials(
    explicit_key: str | None = None,
    explicit_cx: str | None = None,
) -> tuple[str, str]:
    key = (explicit_key or "").strip() or os.environ.get("GOOGLE_CSE_KEY", "").strip()
    cx = (explicit_cx or "").strip() or os.environ.get("GOOGLE_CSE_CX", "").strip()
    return key, cx


def _hibp_key(explicit_key: str | None = None) -> str:
    return (explicit_key or "").strip() or os.environ.get("HIBP_API_KEY", "").strip()


def _risk_summary(site_results: list[dict[str, Any]], grounded_results: list[dict[str, Any]]) -> dict[str, Any]:
    found_sites = [r for r in site_results if r.get("found")]
    errors = [r for r in grounded_results if r.get("error")]
    findings = [
        r
        for r in grounded_results
        if not r.get("error")
        and r.get("summary")
        and "nothing notable" not in r["summary"].lower()
        and "no notable" not in r["summary"].lower()
        and "not found" not in r["summary"].lower()[:60]
    ]
    score = len(found_sites) * 2 + len(findings) * 5
    if score == 0:
        level = "LOW"
    elif score < 20:
        level = "MODERATE"
    elif score < 40:
        level = "HIGH"
    else:
        level = "SEVERE"

    return {
        "level": level,
        "score": score,
        "profiles_found": len(found_sites),
        "intel_findings": len(findings),
        "intel_errors": len(errors),
    }


def enumerate_username(
    username: str,
    *,
    authorized: bool = False,
    include_not_found: bool = False,
    timeout: float = 10.0,
    concurrency: int = 20,
) -> dict[str, Any]:
    """Check a username across Argus's platform list and return found profiles."""
    if not authorized:
        return _authorization_error("enumerate_username")

    identity, warnings = _identity_from_fields(username=username)
    clean_username = identity["username"]
    if not clean_username:
        raise ValueError("username is required")

    timeout = _positive_float(timeout, "timeout")
    concurrency = _positive_int(concurrency, "concurrency")
    sites = [_site_to_dict(site, clean_username) for site in _check_username(clean_username, timeout, concurrency)]
    hits = [site for site in sites if site["found"]]
    errors = [site for site in sites if site.get("error")]

    return {
        "ok": True,
        "tool": "enumerate_username",
        "generated_at": _utc_now(),
        "username": clean_username,
        "warnings": warnings,
        "platforms_checked": len(sites),
        "found_count": len(hits),
        "not_found_count": len(sites) - len(hits),
        "error_count": len(errors),
        "hits": hits,
        "sites": sites if include_not_found else hits,
    }


def _run_enumeration(
    usernames: list[str],
    timeout: float,
    concurrency: int,
) -> list[dict[str, Any]]:
    sites: list[dict[str, Any]] = []
    for username in usernames:
        sites.extend(
            _site_to_dict(site, username)
            for site in _check_username(username, timeout, concurrency)
        )
    return sites


def _run_grounded_searches(
    identity: dict[str, str],
    api_key: str,
    cse_key: str,
    cse_cx: str,
) -> tuple[list[dict[str, Any]], str]:
    dorks = _build_dorks(identity)
    if not dorks:
        return [], "none"

    searcher = _gemini_searcher(api_key)
    grounded: list[dict[str, Any]] = []
    backend = "google_cse" if cse_key and cse_cx else "gemini_grounding"

    if backend == "google_cse":
        GroundedResult = _grounded_result_class()
        for category, _description, query in dorks:
            hits = _cse_search(query, cse_key, cse_cx)
            summary = _summarise_hits(hits, category, query, searcher)
            sources = [{"title": h["title"], "url": h["url"]} for h in map(_hit_to_dict, hits)]
            grounded.append(
                _grounded_to_dict(
                    GroundedResult(
                        category=category,
                        query=query,
                        summary=summary,
                        sources=sources,
                    )
                )
            )
    else:
        for category, description, query in dorks:
            grounded.append(_grounded_to_dict(searcher.search(category, description, query)))

    return grounded, backend


def _run_profile_matching(
    sites: list[dict[str, Any]],
    context: str,
    api_key: str,
) -> list[dict[str, Any]]:
    if not context or not api_key:
        return []

    searcher = _gemini_searcher(api_key)
    matches: list[dict[str, Any]] = []
    for site in sites:
        if not site["found"]:
            continue
        confidence = searcher.match_profile(
            site["name"],
            site["url"],
            site["username"],
            context,
        )
        site["match_confidence"] = confidence
        matches.append(
            {
                "site": site["name"],
                "username": site["username"],
                "url": site["url"],
                "confidence": confidence,
            }
        )
    return matches


def run_full_scan(
    *,
    authorized: bool = False,
    username: str = "",
    name: str = "",
    email: str = "",
    phone: str = "",
    location: str = "",
    context: str = "",
    include_username_variants: bool = True,
    max_variants: int = 25,
    include_not_found: bool = False,
    timeout: float = 10.0,
    concurrency: int = 20,
    gemini_api_key: str | None = None,
    google_cse_api_key: str | None = None,
    google_cse_cx: str | None = None,
    hibp_api_key: str | None = None,
    use_hibp: bool = True,
) -> dict[str, Any]:
    """Run Argus enumeration plus Gemini-grounded web intelligence."""
    if not authorized:
        return _authorization_error("run_full_scan")

    identity, warnings = _identity_from_fields(
        username=username,
        name=name,
        email=email,
        phone=phone,
        location=location,
    )
    if not any(identity.values()):
        raise ValueError("provide at least one identity field")

    timeout = _positive_float(timeout, "timeout")
    concurrency = _positive_int(concurrency, "concurrency")
    max_variants = _positive_int(max_variants, "max_variants")

    usernames: list[str] = []
    if identity["username"]:
        usernames = (
            _generate_variants(identity["username"], context, max_variants)
            if include_username_variants
            else [identity["username"]]
        )

    sites = _run_enumeration(usernames, timeout, concurrency) if usernames else []
    api_key = _gemini_key(gemini_api_key)
    profile_matches = _run_profile_matching(sites, context, api_key) if api_key else []

    grounded: list[dict[str, Any]] = []
    search_backend = "skipped"
    if api_key:
        cse_key, cse_cx = _cse_credentials(google_cse_api_key, google_cse_cx)
        grounded, search_backend = _run_grounded_searches(identity, api_key, cse_key, cse_cx)
    else:
        warnings.append("No Gemini API key found; skipped live web intelligence.")

    hibp_key = _hibp_key(hibp_api_key)
    if use_hibp and identity["email"] and hibp_key:
        breaches, error = _check_email_breaches(identity["email"], hibp_key)
        if error:
            warnings.append(f"HIBP skipped: {error}")
        else:
            grounded.insert(0, _grounded_to_dict(_breaches_to_finding(identity["email"], breaches)))

    hits = [site for site in sites if site["found"]]
    errors = [site for site in sites if site.get("error")]
    subject = identity["username"] or identity["name"] or identity["email"] or "subject"

    return {
        "ok": True,
        "tool": "run_full_scan",
        "generated_at": _utc_now(),
        "subject": subject,
        "identity": identity,
        "context": context,
        "warnings": warnings,
        "username_variants": usernames,
        "search_backend": search_backend,
        "enumeration": {
            "platforms_checked": len(sites),
            "found_count": len(hits),
            "not_found_count": len(sites) - len(hits),
            "error_count": len(errors),
            "hits": hits,
            "sites": sites if include_not_found else hits,
        },
        "profile_matches": profile_matches,
        "grounded": grounded,
        "risk": _risk_summary(sites, grounded),
    }


def _default_report_dir() -> Path:
    configured = os.environ.get("ARGUS_REPORT_DIR", "").strip()
    if configured:
        return Path(configured).expanduser()

    project_dir = os.environ.get("CLAUDE_PROJECT_DIR", "").strip()
    if project_dir:
        return Path(project_dir) / "argus-reports"

    return Path.cwd() / "argus-reports"


def _extract_sites(scan_result: dict[str, Any]) -> list[dict[str, Any]]:
    enumeration = scan_result.get("enumeration") or {}
    return list(
        scan_result.get("sites")
        or enumeration.get("sites")
        or scan_result.get("hits")
        or enumeration.get("hits")
        or []
    )


def _extract_grounded(scan_result: dict[str, Any]) -> list[dict[str, Any]]:
    return list(scan_result.get("grounded") or scan_result.get("web_intelligence") or [])


def _subject_from_scan(scan_result: dict[str, Any], explicit_subject: str | None) -> str:
    if explicit_subject and explicit_subject.strip():
        return explicit_subject.strip()
    identity = scan_result.get("identity") or {}
    return (
        scan_result.get("subject")
        or identity.get("username")
        or identity.get("name")
        or identity.get("email")
        or scan_result.get("username")
        or "subject"
    )


def _site_dataclass_from_dict(site: dict[str, Any]) -> Any:
    SiteResult = _site_result_class()
    return SiteResult(
        name=str(site.get("name", "")),
        url=str(site.get("url", "")),
        found=bool(site.get("found", False)),
        status=site.get("status"),
        error=site.get("error"),
        username=str(site.get("username", "")),
    )


def _grounded_dataclass_from_dict(result: dict[str, Any]) -> Any:
    GroundedResult = _grounded_result_class()
    return GroundedResult(
        category=str(result.get("category", "")),
        query=str(result.get("query", "")),
        summary=str(result.get("summary", "")),
        sources=list(result.get("sources") or []),
        error=result.get("error"),
    )


def generate_report(
    scan_result: dict[str, Any],
    *,
    subject: str | None = None,
    output_dir: str | None = None,
) -> dict[str, Any]:
    """Generate Argus HTML and JSON report files from a scan result."""
    if not isinstance(scan_result, dict):
        raise TypeError("scan_result must be a dictionary")

    report_subject = _subject_from_scan(scan_result, subject)
    out_dir = Path(output_dir).expanduser() if output_dir else _default_report_dir()
    sites = [_site_dataclass_from_dict(site) for site in _extract_sites(scan_result)]
    grounded = [
        _grounded_dataclass_from_dict(result)
        for result in _extract_grounded(scan_result)
    ]
    paths = _write_reports(report_subject, sites, grounded, out_dir)

    return {
        "ok": True,
        "tool": "generate_report",
        "subject": report_subject,
        "site_count": len(sites),
        "grounded_count": len(grounded),
        "html_path": str(paths["html"]),
        "json_path": str(paths["json"]),
    }
