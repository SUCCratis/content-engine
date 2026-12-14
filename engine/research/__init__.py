"""Stage 3: Fact retrieval and Python-verified math computation."""

from engine.research.verifier import (
    EvidenceFailure,
    EvidenceVerificationError,
    EvidenceVerificationReport,
    extract_plain_text,
    find_evidence_quote,
    is_verbatim_substring,
    research_and_verify,
    verify_dossier_evidence,
)

__all__ = [
    "EvidenceFailure",
    "EvidenceVerificationError",
    "EvidenceVerificationReport",
    "extract_plain_text",
    "find_evidence_quote",
    "is_verbatim_substring",
    "research_and_verify",
    "verify_dossier_evidence",
]
