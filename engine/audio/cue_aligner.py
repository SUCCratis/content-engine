"""Strict sentence-scoped Cue Aligner with numeric integrity, anticipation offset, and fail-fast checks."""

from __future__ import annotations

import json
import logging
import re
from pathlib import Path

from engine.models import Beat, CueSpec, Storyboard

logger = logging.getLogger(__name__)

_ONES = {
    0: "zero",
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
    8: "eight",
    9: "nine",
    10: "ten",
    11: "eleven",
    12: "twelve",
    13: "thirteen",
    14: "fourteen",
    15: "fifteen",
    16: "sixteen",
    17: "seventeen",
    18: "eighteen",
    19: "nineteen",
}
_TENS = {
    2: "twenty",
    3: "thirty",
    4: "forty",
    5: "fifty",
    6: "sixty",
    7: "seventy",
    8: "eighty",
    9: "ninety",
}


def _int_to_words(n: int) -> list[str]:
    if n < 0:
        return ["minus"] + _int_to_words(-n)
    if n < 20:
        return [_ONES[n]]
    if n < 100:
        t, r = divmod(n, 10)
        return [_TENS[t]] + ([_ONES[r]] if r else [])
    if n < 1000:
        h, r = divmod(n, 100)
        return [_ONES[h], "hundred"] + (_int_to_words(r) if r else [])
    if 1900 <= n <= 2099:
        hi, lo = divmod(n, 100)
        if lo == 0:
            return _int_to_words(hi) + ["hundred"]
        return _int_to_words(hi) + _int_to_words(lo)
    th, r = divmod(n, 1000)
    return _int_to_words(th) + ["thousand"] + (_int_to_words(r) if r else [])


def normalize_phrase_variants(phrase: str) -> list[list[str]]:
    """Expand a trigger phrase into direct normalized tokens plus spoken-number equivalents."""
    cleaned = phrase.replace("$", "").replace(",", "").strip().lower()
    raw_tokens = re.findall(r"\d+\.\d+|\d+|%|[a-z]+", cleaned)

    direct: list[str] = []
    spoken: list[str] = []

    for tok in raw_tokens:
        if tok == "%":
            direct.append("percent")
            spoken.append("percent")
        elif re.fullmatch(r"\d+\.\d+", tok):
            whole, frac = tok.split(".", 1)
            direct.extend([whole, frac])
            spoken.extend(_int_to_words(int(whole)) + ["point"] + [_ONES[int(d)] for d in frac])
        elif tok.isdigit():
            direct.append(tok)
            spoken.extend(_int_to_words(int(tok)))
        else:
            direct.append(tok)
            spoken.append(tok)

    unique: list[list[str]] = []
    for v in (direct, spoken):
        if v and v not in unique:
            unique.append(v)
    return unique


def _extract_numeric_keys(phrase: str) -> set[str]:
    """Extract mandatory numeric/year tokens (and their spoken equivalents) from a trigger phrase."""
    cleaned = phrase.replace("$", "").replace(",", "").lower()
    keys: set[str] = set()
    for tok in re.findall(r"\d+\.\d+|\d+", cleaned):
        if "." in tok:
            whole, _ = tok.split(".", 1)
            keys.add(whole)
            keys.update(_int_to_words(int(whole)))
        else:
            keys.add(tok)
            if len(tok) <= 4:
                keys.update(_int_to_words(int(tok)))
    return keys


def _word_tokens(word: str) -> list[str]:
    cleaned = word.replace("$", "").replace(",", "").lower()
    out: list[str] = []
    for tok in re.findall(r"\d+\.\d+|\d+|%|[a-z]+", cleaned):
        if tok == "%":
            out.append("percent")
        elif re.fullmatch(r"\d+\.\d+", tok):
            whole, frac = tok.split(".", 1)
            out.extend([whole, frac])
        else:
            out.append(tok)
    return out


def _sentence_word_ranges(beat: Beat) -> list[tuple[str, int, int]]:
    """Split beat.narration into sentences and map each sentence to an approximate WordTiming index range."""
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", beat.narration.strip()) if s.strip()]
    if not sentences or not beat.words:
        return []
    if len(sentences) == 1:
        return [(sentences[0], 0, len(beat.words) - 1)]

    # Allocate word ranges proportionally by token count per sentence, with small overlap slack
    sent_token_counts = [max(1, len(re.findall(r"\S+", s))) for s in sentences]
    total_toks = sum(sent_token_counts)
    n_words = len(beat.words)

    ranges: list[tuple[str, int, int]] = []
    cursor = 0
    for idx, (sent, tc) in enumerate(zip(sentences, sent_token_counts)):
        span = max(1, int(round(n_words * (tc / total_toks))))
        start_w = max(0, cursor - (3 if idx > 0 else 0))
        end_w = (n_words - 1) if idx == len(sentences) - 1 else min(n_words - 1, cursor + span + 3)
        ranges.append((sent, start_w, end_w))
        cursor = min(n_words - 1, cursor + span)
    return ranges


def _find_target_sentence_range(
    cue: CueSpec,
    sent_ranges: list[tuple[str, int, int]],
    min_word_idx: int,
) -> tuple[int, int] | None:
    """Locate the specific sentence containing cue.trigger_phrase (strictly preventing cross-sentence misfires)."""
    if not sent_ranges:
        return None
    if cue.sentence_index is not None and 0 <= cue.sentence_index < len(sent_ranges):
        _, sw, ew = sent_ranges[cue.sentence_index]
        return max(min_word_idx, sw), ew

    phrase_low = cue.trigger_phrase.strip().lower()
    variants = normalize_phrase_variants(cue.trigger_phrase)

    for sent, sw, ew in sent_ranges:
        if ew < min_word_idx:
            continue
        sent_low = sent.lower()
        if phrase_low in sent_low:
            return max(min_word_idx, sw), ew
        sent_toks = _word_tokens(sent)
        for v in variants:
            if all(t in sent_toks for t in v):
                return max(min_word_idx, sw), ew
    return None


def align_beat_cues(
    beat: Beat,
    fps: int = 30,
    strict: bool = False,
) -> tuple[Beat, list[str]]:
    """Resolve every CueSpec inside a beat strictly within its target sentence & numeric tokens."""
    if not beat.cues:
        return beat, []

    warnings: list[str] = []
    flat_tokens: list[tuple[str, int]] = []
    for wi, wt in enumerate(beat.words):
        for tok in _word_tokens(wt.word):
            flat_tokens.append((tok, wi))
            if tok.isdigit() and len(tok) <= 4:
                for sw in _int_to_words(int(tok)):
                    flat_tokens.append((sw, wi))

    sent_ranges = _sentence_word_ranges(beat)
    resolved_cues: list[CueSpec] = []
    search_start_word_idx = 0
    beat_end_frame = beat.start_frame + beat.duration_frames - 6

    for ci, cue in enumerate(beat.cues):
        matched_word_idx: int | None = None
        variants = normalize_phrase_variants(cue.trigger_phrase)
        mandatory_nums = _extract_numeric_keys(cue.trigger_phrase)

        scoped = _find_target_sentence_range(cue, sent_ranges, search_start_word_idx)
        min_wi = scoped[0] if scoped else search_start_word_idx
        max_wi = scoped[1] if scoped else (len(beat.words) - 1)

        # Pass 1: Exact normalized token subsequence match strictly within [min_wi, max_wi]
        for variant in variants:
            vlen = len(variant)
            for pos in range(len(flat_tokens) - vlen + 1):
                word_idx = flat_tokens[pos][1]
                end_word_idx = flat_tokens[pos + vlen - 1][1]
                if word_idx < min_wi or end_word_idx > max_wi:
                    continue
                window = [flat_tokens[pos + k][0] for k in range(vlen)]
                if window == variant:
                    matched_word_idx = word_idx
                    break
            if matched_word_idx is not None:
                break

        # Pass 2: Anchored sliding window (anchor MUST belong to variant AND preserve mandatory numbers!)
        if matched_word_idx is None:
            for variant in variants:
                vset = set(variant)
                if not vset:
                    continue
                win_size = max(2, len(variant) + 2)
                for pos in range(len(flat_tokens)):
                    tok_here, word_idx = flat_tokens[pos]
                    if word_idx < min_wi or word_idx > max_wi:
                        continue
                    # CRITICAL: Anchor strictly on a token that belongs to the trigger phrase!
                    if tok_here not in vset:
                        continue
                    window_slice = [
                        (t, wi)
                        for t, wi in flat_tokens[pos : pos + win_size]
                        if wi <= max_wi
                    ]
                    slice_toks = {t for t, _ in window_slice}
                    # CRITICAL: If phrase has numeric/year tokens, window MUST match them!
                    if mandatory_nums and not (mandatory_nums & slice_toks):
                        continue
                    if len(vset & slice_toks) / len(vset) >= 0.6:
                        matched_word_idx = word_idx
                        break
                if matched_word_idx is not None:
                    break

        # Pass 3: Word-index hint fallback if explicitly provided
        if matched_word_idx is None and cue.word_index_hint is not None and beat.words:
            matched_word_idx = max(min_wi, min(max_wi, cue.word_index_hint))

        lead_frames = int(round((cue.lead_ms / 1000.0) * fps))

        if matched_word_idx is not None and beat.words:
            wt = beat.words[matched_word_idx]
            raw_frame = wt.start_frame + lead_frames
            clamped = max(beat.start_frame, min(beat_end_frame, raw_frame))
            resolved_cues.append(
                cue.model_copy(
                    update={
                        "resolved_frame": clamped,
                        "matched_word": wt.word,
                        "match_status": "matched",
                    }
                )
            )
            search_start_word_idx = min(len(beat.words) - 1, matched_word_idx + 1)
        else:
            msg = (
                f"Cue '{cue.id}' in beat '{beat.id}' failed to match trigger_phrase "
                f"'{cue.trigger_phrase}' within target sentence span [{min_wi}..{max_wi}]."
            )
            warnings.append(msg)
            logger.warning(msg)
            if strict:
                raise ValueError(msg)
            frac = (ci + 1) / (len(beat.cues) + 1)
            fallback_frame = beat.start_frame + int(round(beat.duration_frames * frac))
            fallback_frame = max(beat.start_frame, min(beat_end_frame, fallback_frame))
            resolved_cues.append(
                cue.model_copy(
                    update={
                        "resolved_frame": fallback_frame,
                        "matched_word": None,
                        "match_status": "fallback",
                    }
                )
            )

    return beat.model_copy(update={"cues": resolved_cues}), warnings


def align_storyboard_cues(
    storyboard: Storyboard,
    strict: bool = False,
) -> tuple[Storyboard, list[str]]:
    """Align all cues across every beat in a Storyboard."""
    all_warnings: list[str] = []
    aligned_beats: list[Beat] = []
    for beat in storyboard.beats:
        ab, warns = align_beat_cues(beat, fps=storyboard.fps, strict=strict)
        aligned_beats.append(ab)
        all_warnings.extend(warns)
    return storyboard.model_copy(update={"beats": aligned_beats}), all_warnings


def export_cues_json(storyboard: Storyboard, out_path: Path) -> Path:
    """Export a clean human-editable cues.json for inspection or nudging."""
    payload = {
        "run_id": storyboard.run_id,
        "fps": storyboard.fps,
        "total_frames": storyboard.total_frames,
        "beats": [
            {
                "beat_id": b.id,
                "visual_component": b.visual_component.value,
                "start_frame": b.start_frame,
                "duration_frames": b.duration_frames,
                "pause_after_ms": b.pause_after_ms,
                "cues": [
                    {
                        "id": c.id,
                        "stage": c.stage,
                        "trigger_phrase": c.trigger_phrase,
                        "matched_word": c.matched_word,
                        "match_status": c.match_status,
                        "lead_ms": c.lead_ms,
                        "action": c.action,
                        "sfx_cue": c.sfx_cue.value if c.sfx_cue else None,
                        "resolved_frame": c.resolved_frame,
                        "resolved_sec": round((c.resolved_frame or 0) / storyboard.fps, 2),
                    }
                    for c in b.cues
                ],
            }
            for b in storyboard.beats
        ],
    }
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path
