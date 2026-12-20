"""Security, SSRF validation, and investigator access-control helpers."""
import hmac
import ipaddress
import os
import socket
from pathlib import Path
from urllib.parse import urlparse

_LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "[::1]"}


def _is_public_ip(ip_str: str) -> bool:
    """Return True only when ``ip_str`` is a globally routable IP address."""
    ip = ipaddress.ip_address(ip_str)
    return bool(
        ip.is_global
        and not ip.is_private
        and not ip.is_loopback
        and not ip.is_link_local
        and not ip.is_multicast
        and not ip.is_reserved
        and not ip.is_unspecified
    )


def validate_public_url(url: str, resolve_dns: bool = False) -> str:
    """Reject non-HTTP(S) URLs and internal/loopback/link-local SSRF targets."""
    parsed = urlparse((url or "").strip())
    if parsed.scheme.lower() not in ("http", "https"):
        raise ValueError("Only http and https URLs are allowed")
    if parsed.username or parsed.password:
        raise ValueError("Embedded credentials in URLs are not allowed")

    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        raise ValueError("URL must include a valid host")
    if host in _LOCAL_HOSTS or host.endswith((".local", ".internal", ".localhost")):
        raise ValueError("Internal or local host URLs are not allowed")

    try:
        if not _is_public_ip(host):
            raise ValueError("Non-public IP addresses are not allowed")
    except ValueError as exc:
        if "not allowed" in str(exc):
            raise

    if resolve_dns:
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
        try:
            infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValueError("Unable to resolve target host") from exc
        if not infos:
            raise ValueError("Unable to resolve target host")
        for _, _, _, _, sockaddr in infos:
            resolved_ip = sockaddr[0].split("%", 1)[0]
            if not _is_public_ip(resolved_ip):
                raise ValueError("Target resolves to a non-public IP address")

    return url.strip()


def is_local_session(headers: dict[str, str] | None = None) -> bool:
    """Return True only when running locally (not on cloud hosting or a remote host)."""
    if Path("/mount/src").exists() or os.environ.get("STREAMLIT_SHARING_MODE"):
        return False
    norm = {str(k).lower(): str(v) for k, v in (headers or {}).items()}
    forwarded = norm.get("x-forwarded-host", "").strip().lower()
    host = (forwarded or norm.get("host", "")).strip().lower()
    if not host:
        return True
    hostname = host[1:].split("]", 1)[0] if host.startswith("[") else host.split(":", 1)[0]
    return hostname in _LOCAL_HOSTS


def verify_investigator_access(
    passcode: str,
    configured_key: str | None,
    headers: dict[str, str] | None = None,
) -> tuple[bool, str]:
    """Authorize investigator mode with constant-time passcode checks and fail-closed defaults."""
    key = (configured_key or "").strip()
    if key:
        if passcode and hmac.compare_digest(passcode.encode("utf-8"), key.encode("utf-8")):
            return True, "Authorized investigator session"
        return False, "Enter a valid investigator access key to unlock review controls."

    if is_local_session(headers):
        return True, "Local workstation session"
    return False, "Investigator controls are disabled on public deployments without an access key."
