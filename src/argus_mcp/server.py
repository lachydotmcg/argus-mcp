"""FastMCP server registration for Argus tools."""

from __future__ import annotations

from typing import Any

from mcp.server.fastmcp import FastMCP

from .core import (
    enumerate_username as enumerate_username_core,
    generate_report as generate_report_core,
    run_full_scan as run_full_scan_core,
)


mcp = FastMCP(
    name="Argus",
    instructions=(
        "Use Argus for defensive self-OSINT and authorized footprint scans. "
        "Only call scan tools when the user is scanning themself or has explicit "
        "authorization for the target."
    ),
    website_url="https://github.com/lachydotmcg/argus",
)


@mcp.tool()
def enumerate_username(
    username: str,
    authorized: bool = False,
    include_not_found: bool = False,
    timeout: float = 10.0,
    concurrency: int = 20,
) -> dict[str, Any]:
    """Check a username across Argus platforms and return found profiles."""
    return enumerate_username_core(
        username,
        authorized=authorized,
        include_not_found=include_not_found,
        timeout=timeout,
        concurrency=concurrency,
    )


@mcp.tool()
def run_full_scan(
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
    return run_full_scan_core(
        authorized=authorized,
        username=username,
        name=name,
        email=email,
        phone=phone,
        location=location,
        context=context,
        include_username_variants=include_username_variants,
        max_variants=max_variants,
        include_not_found=include_not_found,
        timeout=timeout,
        concurrency=concurrency,
        gemini_api_key=gemini_api_key,
        google_cse_api_key=google_cse_api_key,
        google_cse_cx=google_cse_cx,
        hibp_api_key=hibp_api_key,
        use_hibp=use_hibp,
    )


@mcp.tool()
def generate_report(
    scan_result: dict[str, Any],
    subject: str | None = None,
    output_dir: str | None = None,
) -> dict[str, Any]:
    """Write Argus HTML and JSON reports from a previous scan result."""
    return generate_report_core(
        scan_result,
        subject=subject,
        output_dir=output_dir,
    )


def main() -> None:
    """Run the stdio MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
