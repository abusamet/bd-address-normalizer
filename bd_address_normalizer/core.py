# SPDX-License-Identifier: MIT
"""Free-text Bangladesh delivery-address normalizer and readiness scorer.

Deterministic, offline, stdlib-only. It never guesses a district from an
ambiguous place name: ambiguity is reported as an issue with candidates
and a ready-to-send confirmation question (English + Bangla).
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import asdict, dataclass, field

from .data import ALIASES, DISTRICTS, PLACES

_BN_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")

_PHONE_RE = re.compile(
    r"(?:\+?880|0)?[\s\-]?1[3-9](?:[\s\-]?\d){8}\b"
)
_POSTAL_RE = re.compile(r"\b([1-9]\d{3})\b")
_HOUSE_RE = re.compile(
    r"\b(?:house|holding|bari|basha|বাসা|বাড়ি|হোল্ডিং)\s*(?:no\.?|নং)?\s*[:#]?\s*"
    r"([0-9]+[a-zA-Z]?(?:\s*[/\-]\s*[0-9]+[a-zA-Z]?)?)",
    re.IGNORECASE,
)
_FLAT_RE = re.compile(
    r"\b(?:flat|apartment|apt|ফ্ল্যাট)\s*(?:no\.?|নং)?\s*[:#]?\s*"
    r"([0-9]+[a-zA-Z]?(?:\s*[/\-]\s*[0-9]+[a-zA-Z]?)?)",
    re.IGNORECASE,
)
_ROAD_RE = re.compile(
    r"\b(?:road|rd|street|st|lane|avenue|ave|রোড|সড়ক|লেন)\s*"
    r"(?:no\.?|নং)?\s*[:#]?\s*([0-9]+[a-zA-Z]?)",
    re.IGNORECASE,
)
_SECTOR_RE = re.compile(
    r"\bsector\s*(?:no\.?)?\s*[:#]?\s*([0-9]+[a-zA-Z]?)", re.IGNORECASE
)
_BLOCK_RE = re.compile(
    r"\bblock\s*[:#]?\s*([a-zA-Z]|[0-9]+)\b", re.IGNORECASE
)
_WARD_RE = re.compile(
    r"\b(?:ward|ওয়ার্ড)\s*(?:no\.?|নং)?\s*[:#]?\s*([0-9]+)", re.IGNORECASE
)
_LANDMARK_CUES = (
    "near", "beside", "opposite", "behind", "in front of", "next to",
    "pashe", "pase", "samne", "shamne", "pichone", "pechone", "kache",
    "পাশে", "সামনে", "পেছনে", "কাছে", "বিপরীতে",
)
_VAGUE_CUES = (
    "ask for", "ask anyone", "everyone knows", "shobai chene",
    "sobai chene", "bazar er pichone", "mosjid er pichone",
    "masjid er pichone", "জিজ্ঞেস করলেই",
)

ISSUE_TEXT: dict[str, tuple[str, str, str]] = {
    # code -> (english, bangla, question_en/bn combined builder key)
    "missing_phone": (
        "No valid Bangladesh mobile number found",
        "সঠিক মোবাইল নম্বর পাওয়া যায়নি",
        "phone",
    ),
    "missing_district": (
        "District not stated and cannot be inferred safely",
        "জেলা উল্লেখ নেই, নিরাপদে অনুমান করা যাচ্ছে না",
        "district",
    ),
    "ambiguous_place": (
        "Place name exists in more than one district",
        "এই জায়গার নাম একাধিক জেলায় আছে",
        "ambiguous",
    ),
    "place_district_mismatch": (
        "Stated district does not match the named upazila/area",
        "উল্লেখিত জেলার সাথে উপজেলা/এলাকা মিলছে না",
        "mismatch",
    ),
    "missing_area": (
        "No upazila/thana/area identified",
        "উপজেলা/থানা/এলাকা পাওয়া যায়নি",
        "area",
    ),
    "missing_house_road": (
        "No house/holding, flat, road, sector or block detail",
        "বাসা/হোল্ডিং, ফ্ল্যাট, রোড, সেক্টর বা ব্লকের তথ্য নেই",
        "house",
    ),
    "missing_landmark": (
        "No landmark to help the rider find the door",
        "রাইডারের জন্য কোনো ল্যান্ডমার্ক (পরিচিত জায়গা) নেই",
        "landmark",
    ),
    "vague_directions": (
        "Directions rely on asking people instead of a findable address",
        "ঠিকানা খুঁজে পাওয়ার বদলে জিজ্ঞেস করার ওপর নির্ভর করা হয়েছে",
        "landmark",
    ),
    "too_short": (
        "Address is too short to route a parcel",
        "পার্সেল পাঠানোর জন্য ঠিকানা খুবই ছোট",
        "full",
    ),
}

QUESTIONS: dict[str, tuple[str, str]] = {
    "phone": (
        "Please share the mobile number the rider should call on delivery day.",
        "ডেলিভারির দিন রাইডার কোন মোবাইল নম্বরে কল করবে, সেটি জানাবেন প্লিজ।",
    ),
    "district": (
        "Which district is this address in?",
        "এই ঠিকানাটি কোন জেলায়?",
    ),
    "area": (
        "What is the upazila/thana and area name?",
        "উপজেলা/থানা ও এলাকার নাম কী?",
    ),
    "house": (
        "Please share house/holding or flat number and road/sector/block.",
        "বাসা/হোল্ডিং বা ফ্ল্যাট নম্বর এবং রোড/সেক্টর/ব্লক জানাবেন প্লিজ।",
    ),
    "landmark": (
        "What is a well-known landmark near your home (mosque, school, bazar, pharmacy)?",
        "বাসার কাছের পরিচিত ল্যান্ডমার্ক কী (মসজিদ, স্কুল, বাজার, ফার্মেসি)?",
    ),
    "full": (
        "Please send the full address: district, upazila/thana, area, house/flat, road, landmark.",
        "সম্পূর্ণ ঠিকানা পাঠাবেন প্লিজ: জেলা, উপজেলা/থানা, এলাকা, বাসা/ফ্ল্যাট, রোড, ল্যান্ডমার্ক।",
    ),
}


@dataclass
class AddressResult:
    raw: str
    phone: str | None = None
    district: str | None = None
    division: str | None = None
    district_source: str | None = None  # "stated" | "inferred_from_place"
    place: str | None = None
    place_candidates: list[str] = field(default_factory=list)
    house: str | None = None
    flat: str | None = None
    road: str | None = None
    sector: str | None = None
    block: str | None = None
    ward: str | None = None
    postal_code: str | None = None
    landmark: str | None = None
    score: int = 0
    grade: str = "not_ready"  # courier_ready | needs_confirmation | not_ready
    issues: list[dict] = field(default_factory=list)
    questions_en: list[str] = field(default_factory=list)
    questions_bn: list[str] = field(default_factory=list)
    normalized: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def _normalize_text(text: str) -> str:
    text = text.translate(_BN_DIGITS)
    text = text.replace("’", "'").replace("`", "'")
    return re.sub(r"\s+", " ", text).strip()


def normalize_phone(raw: str) -> str | None:
    """Normalize a Bangladesh mobile to +8801XXXXXXXXX, else None."""
    digits = re.sub(r"\D", "", raw.translate(_BN_DIGITS))
    if digits.startswith("880") and len(digits) == 13:
        digits = digits[3:]
    if len(digits) == 11 and digits.startswith("01") and digits[2] in "3456789":
        return "+880" + digits[1:]
    if len(digits) == 10 and digits.startswith("1") and digits[1] in "3456789":
        return "+880" + digits
    return None


def _find_district(lowered: str) -> tuple[str | None, str | None]:
    """Longest-alias district match. Returns (district, matched_alias)."""
    best: tuple[int, str, str] | None = None
    for alias, district in ALIASES.items():
        if re.search(r"(?<![a-z])" + re.escape(alias) + r"(?![a-z])", lowered):
            cand = (len(alias), district, alias)
            if best is None or cand[0] > best[0]:
                best = cand
    if best is None:
        return None, None
    return best[1], best[2]


def _find_place(lowered: str) -> tuple[str | None, tuple[str, ...]]:
    best: tuple[int, str, tuple[str, ...]] | None = None
    for place, candidates in PLACES.items():
        if not candidates:
            continue
        if re.search(r"(?<![a-z])" + re.escape(place) + r"(?![a-z])", lowered):
            cand = (len(place), place, candidates)
            if best is None or cand[0] > best[0]:
                best = cand
    if best is None:
        return None, ()
    return best[1], best[2]


def _first(pattern: re.Pattern, text: str) -> str | None:
    m = pattern.search(text)
    return m.group(1).strip() if m else None


def _landmark(text: str, lowered: str) -> str | None:
    for cue in _LANDMARK_CUES:
        idx = lowered.find(cue)
        if idx >= 0:
            tail = text[idx:].split(",")[0].strip()
            return tail[:80] if tail else cue
    return None


def analyze_address(text: str) -> AddressResult:
    """Analyze one free-text delivery address."""
    raw = text or ""
    clean = _normalize_text(raw)
    lowered = clean.lower()
    result = AddressResult(raw=raw)

    phone_match = _PHONE_RE.search(clean)
    if phone_match:
        result.phone = normalize_phone(phone_match.group(0))

    stated_district, _ = _find_district(lowered)
    place, candidates = _find_place(lowered)
    result.place = place.title() if place and place.isascii() else place
    result.place_candidates = list(candidates)

    issue_codes: list[str] = []

    if stated_district:
        result.district = stated_district
        result.district_source = "stated"
        if candidates and stated_district not in candidates:
            issue_codes.append("place_district_mismatch")
    elif len(candidates) == 1:
        result.district = candidates[0]
        result.district_source = "inferred_from_place"
    elif len(candidates) > 1:
        issue_codes.append("ambiguous_place")
    else:
        issue_codes.append("missing_district")

    if result.district:
        result.division = DISTRICTS[result.district]

    result.house = _first(_HOUSE_RE, clean)
    result.flat = _first(_FLAT_RE, clean)
    result.road = _first(_ROAD_RE, clean)
    result.sector = _first(_SECTOR_RE, clean)
    block = _first(_BLOCK_RE, clean)
    result.block = block.upper() if block else None
    result.ward = _first(_WARD_RE, clean)
    postal = _POSTAL_RE.search(clean)
    # Avoid treating a house/road number as a postal code: require the
    # 4-digit token to not directly follow house/road/flat/sector words.
    if postal:
        before = lowered[max(0, postal.start() - 12):postal.start()]
        if not re.search(r"(house|road|flat|sector|holding|rd)\s*(no\.?)?\s*[:#]?\s*$", before):
            result.postal_code = postal.group(1)
    result.landmark = _landmark(clean, lowered)

    if not result.phone:
        issue_codes.append("missing_phone")
    if not place:
        issue_codes.append("missing_area")
    if not any([result.house, result.flat, result.road,
                result.sector, result.block]):
        issue_codes.append("missing_house_road")
    if not result.landmark:
        issue_codes.append("missing_landmark")
    if any(cue in lowered for cue in _VAGUE_CUES):
        issue_codes.append("vague_directions")
    if len(clean.split()) < 4:
        issue_codes.append("too_short")

    # Score: transparent, additive, capped.
    score = 0
    if result.phone:
        score += 25
    if result.district_source == "stated":
        score += 25
    elif result.district_source == "inferred_from_place":
        score += 18
    if place:
        score += 15
    if result.house or result.flat:
        score += 12
    if result.road or result.sector or result.block:
        score += 10
    if result.landmark:
        score += 8
    if result.postal_code:
        score += 5
    if "ambiguous_place" in issue_codes:
        score -= 15
    if "place_district_mismatch" in issue_codes:
        score -= 20
    if "vague_directions" in issue_codes:
        score -= 8
    result.score = max(0, min(100, score))

    hard_block = any(
        c in issue_codes
        for c in ("missing_phone", "missing_district",
                  "ambiguous_place", "place_district_mismatch")
    )
    if result.score >= 80 and not hard_block:
        result.grade = "courier_ready"
    elif result.score >= 50:
        result.grade = "needs_confirmation"
    else:
        result.grade = "not_ready"

    seen_q: set[str] = set()
    for code in issue_codes:
        en, bn, qkey = ISSUE_TEXT[code]
        result.issues.append({"code": code, "en": en, "bn": bn})
        if qkey == "ambiguous":
            cand = ", ".join(candidates)
            q_en = (f"{result.place} exists in {cand}. "
                    "Which district is yours?")
            q_bn = (f"{result.place} নামটি {cand} — একাধিক জেলায় আছে। "
                    "আপনারটি কোন জেলায়?")
        elif qkey == "mismatch":
            cand = ", ".join(candidates)
            q_en = (f"You wrote {stated_district}, but {result.place} is in "
                    f"{cand}. Which one is correct?")
            q_bn = (f"আপনি {stated_district} লিখেছেন, কিন্তু {result.place} "
                    f"{cand}-এ। কোনটি সঠিক?")
        else:
            q_en, q_bn = QUESTIONS[qkey]
        if q_en not in seen_q:
            seen_q.add(q_en)
            result.questions_en.append(q_en)
            result.questions_bn.append(q_bn)

    parts: list[str] = []
    if result.flat:
        parts.append(f"Flat {result.flat}")
    if result.house:
        parts.append(f"House {result.house}")
    if result.road:
        parts.append(f"Road {result.road}")
    if result.sector:
        parts.append(f"Sector {result.sector}")
    if result.block:
        parts.append(f"Block {result.block}")
    if result.ward:
        parts.append(f"Ward {result.ward}")
    if result.place:
        parts.append(result.place)
    if result.district:
        parts.append(result.district)
    if result.postal_code:
        parts.append(result.postal_code)
    if result.landmark:
        parts.append(f"({result.landmark})")
    result.normalized = ", ".join(parts)
    return result


def analyze_batch(rows: list[dict], address_field: str = "address") -> list[dict]:
    """Analyze dict rows, preserving other fields, adding result columns."""
    out: list[dict] = []
    for row in rows:
        res = analyze_address(str(row.get(address_field, "")))
        merged = dict(row)
        merged.update({
            "phone_normalized": res.phone or "",
            "district": res.district or "",
            "division": res.division or "",
            "place": res.place or "",
            "score": res.score,
            "grade": res.grade,
            "issues": ";".join(i["code"] for i in res.issues),
            "normalized_address": res.normalized,
            "question_en": " ".join(res.questions_en),
            "question_bn": " ".join(res.questions_bn),
        })
        out.append(merged)
    return out


def batch_csv(csv_text: str, address_field: str = "address") -> str:
    reader = csv.DictReader(io.StringIO(csv_text))
    if reader.fieldnames is None or address_field not in reader.fieldnames:
        raise ValueError(
            f"CSV must contain an '{address_field}' column; "
            f"got {reader.fieldnames}"
        )
    rows = analyze_batch(list(reader), address_field)
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0].keys()) if rows
                            else reader.fieldnames)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def summarize(results: list[AddressResult], lang: str = "en") -> str:
    """Markdown summary of a batch of results."""
    total = len(results)
    ready = sum(1 for r in results if r.grade == "courier_ready")
    confirm = sum(1 for r in results if r.grade == "needs_confirmation")
    not_ready = sum(1 for r in results if r.grade == "not_ready")
    avg = round(sum(r.score for r in results) / total, 1) if total else 0
    if lang == "bn":
        lines = [
            "# ঠিকানা যাচাই রিপোর্ট", "",
            f"- মোট ঠিকানা: {total}",
            f"- কুরিয়ার-প্রস্তুত: {ready}",
            f"- নিশ্চিত করা দরকার: {confirm}",
            f"- প্রস্তুত নয়: {not_ready}",
            f"- গড় স্কোর: {avg}/100", "",
        ]
    else:
        lines = [
            "# Address readiness report", "",
            f"- Total addresses: {total}",
            f"- Courier-ready: {ready}",
            f"- Needs confirmation: {confirm}",
            f"- Not ready: {not_ready}",
            f"- Average score: {avg}/100", "",
        ]
    for i, r in enumerate(results, 1):
        codes = ", ".join(x["code"] for x in r.issues) or "none"
        lines.append(
            f"{i}. [{r.grade}] score {r.score} — "
            f"{r.normalized or r.raw} (issues: {codes})"
        )
    return "\n".join(lines) + "\n"
