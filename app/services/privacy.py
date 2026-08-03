import hashlib
import re
from datetime import datetime, timezone


PHI_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("EMAIL", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)),
    ("PHONE", re.compile(r"\b(?:\+?1[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}\b")),
    ("SSN", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    ("MRN", re.compile(r"\b(?:MRN|Medical Record Number|Patient ID)\s*[:#-]?\s*[A-Z0-9-]{5,}\b", re.IGNORECASE)),
    ("DATE", re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")),
    ("ADDRESS", re.compile(r"\b\d{2,5}\s+[A-Z][A-Za-z0-9.\s]{2,40}\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr)\b")),
]


HIPAA_SAFEGUARDS = [
    {
        "category": "Administrative",
        "control": "Minimum necessary use",
        "implementation": "Only extracted text, selected document ids, and top-k evidence chunks are sent into the answer chain.",
        "status": "Implemented in demo design",
    },
    {
        "category": "Physical",
        "control": "Local-first demo handling",
        "implementation": "The Streamlit demo keeps uploaded files in memory for the session and does not persist PDFs by default.",
        "status": "Implemented for local demo",
    },
    {
        "category": "Technical",
        "control": "PHI redaction",
        "implementation": "Common identifiers are detected and masked before retrieval or display when privacy mode is enabled.",
        "status": "Implemented",
    },
    {
        "category": "Technical",
        "control": "Access control",
        "implementation": "The demo runs locally with no external data transmission. A production deployment would add JWT authentication and user-scoped document retrieval.",
        "status": "Noted for production",
    },
    {
        "category": "Technical",
        "control": "Auditability",
        "implementation": "Analysis events can be logged as hashed document references without storing raw PHI.",
        "status": "Implemented as utility",
    },
    {
        "category": "Organizational",
        "control": "Compliance boundary",
        "implementation": "The project documents that HIPAA compliance requires deployment, policy, BAA, access review, and security operations.",
        "status": "Documented",
    },
]


def redact_phi(text: str) -> tuple[str, dict[str, int]]:
    redacted = text
    counts: dict[str, int] = {}
    for label, pattern in PHI_PATTERNS:
        redacted, replacements = pattern.subn(f"[REDACTED_{label}]", redacted)
        if replacements:
            counts[label] = replacements
    return redacted, counts


def hash_document_reference(filename: str, text: str) -> str:
    digest = hashlib.sha256()
    digest.update(filename.encode("utf-8", errors="ignore"))
    digest.update(text[:4000].encode("utf-8", errors="ignore"))
    return digest.hexdigest()[:16]


def build_audit_event(action: str, filename: str, text: str, metadata: dict | None = None) -> dict:
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "action": action,
        "document_ref": hash_document_reference(filename, text),
        "metadata": metadata or {},
    }


def compliance_score(redaction_counts: dict[str, int], privacy_mode: bool) -> dict:
    enabled_controls = 4 if privacy_mode else 2
    if redaction_counts:
        enabled_controls += 1
    total_controls = len(HIPAA_SAFEGUARDS)
    return {
        "enabled_controls": min(enabled_controls, total_controls),
        "total_controls": total_controls,
        "phi_findings": sum(redaction_counts.values()),
    }
