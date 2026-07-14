import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber

TIME_RE = re.compile(r"^\d{2}:\d{2}:\d{2}$")
PERCENT_RE = re.compile(r"^\d+\.\d+%$")
AMOUNT_RE = re.compile(r"^\d+\.\d{2}$")
DATE_RANGE_RE = re.compile(r"^\d{2}/\d{2}/\d{4}\s*-\s*\d{2}/\d{2}/\d{4}$")
FOOTER_KEYWORDS = {"workspace", "Clockify"}

X_PROJECT_DETAIL = 35


@dataclass
class Summary:
    date_range: str
    total: str
    billable: str
    amount: str


@dataclass
class ProjectEntry:
    name: str
    duration: str
    percentage: str


@dataclass
class DescriptionEntry:
    name: str
    duration: str
    percentage: str


@dataclass
class DetailedEntry:
    name: str
    duration: str
    amount: str
    is_project: bool = False
    project: str | None = None


@dataclass
class ClockifyReport:
    summary: Summary
    projects: list[ProjectEntry] = field(default_factory=list)
    descriptions: list[DescriptionEntry] = field(default_factory=list)
    detailed_list: list[DetailedEntry] = field(default_factory=list)


def _is_footer(line_words):
    return any(w["text"] in FOOTER_KEYWORDS for w in line_words)


def _group_words_into_lines(all_words, y_tolerance=3):
    sorted_words = sorted(
        all_words, key=lambda w: (w["page"], w["top"], w["x0"])
    )

    lines = []
    current_line = []
    current_page = None
    current_y_max = None

    for w in sorted_words:
        if (
            current_y_max is None
            or w["page"] != current_page
            or w["top"] > current_y_max + y_tolerance
        ):
            if current_line:
                lines.append(sorted(current_line, key=lambda w: w["x0"]))
            current_line = [w]
            current_page = w["page"]
            current_y_max = w["top"]
        else:
            current_line.append(w)
            if w["top"] > current_y_max:
                current_y_max = w["top"]

    if current_line:
        lines.append(sorted(current_line, key=lambda w: w["x0"]))

    return lines


def _line_text(line_words):
    return " ".join(w["text"] for w in line_words)


def _find_section_indices(lines):
    summary_idx = None
    project_idx = None
    description_idx = None
    detailed_idx = None

    for i, line_words in enumerate(lines):
        text = _line_text(line_words).strip()
        if text == "Summary report" and summary_idx is None:
            summary_idx = i
        elif text == "Project" and project_idx is None:
            project_idx = i
        elif text == "Description" and description_idx is None:
            description_idx = i
        elif (
            text.startswith("Project")
            and "/" in text
            and "Description" in text
        ):
            detailed_idx = i

    return summary_idx, project_idx, description_idx, detailed_idx


def _parse_summary(lines):
    date_range = None
    total = None
    billable = None
    amount = None

    for line_words in lines:
        text = _line_text(line_words).strip()
        if text == "Summary report":
            continue
        if DATE_RANGE_RE.match(text):
            date_range = text
            continue

    total_idx = None
    for i, line_words in enumerate(lines):
        if any(w["text"] == "Total:" for w in line_words):
            total_idx = i
            break

    if total_idx is not None:
        search_range = range(
            max(total_idx - 1, 0), min(total_idx + 2, len(lines))
        )
        for i in search_range:
            for w in lines[i]:
                if TIME_RE.match(w["text"]):
                    total = w["text"]
                    break
            if total is not None:
                break
    else:
        for line_words in lines:
            for w in line_words:
                if TIME_RE.match(w["text"]):
                    total = w["text"]
                    break
            if total is not None:
                break

    return Summary(date_range=date_range, total=total, billable=billable, amount=amount)


def _parse_entries_with_percent(lines, start_idx, end_idx):
    entries = []

    for i in range(start_idx, end_idx):
        line_words = lines[i]
        if _is_footer(line_words):
            continue

        duration_idx = None
        percent_idx = None

        for j, w in enumerate(line_words):
            if TIME_RE.match(w["text"]) and duration_idx is None:
                duration_idx = j
            elif PERCENT_RE.match(w["text"]) and percent_idx is None:
                percent_idx = j

        if duration_idx is not None and percent_idx is not None:
            name_parts = [w["text"] for w in line_words[:duration_idx]]
            entries.append(
                {
                    "name": " ".join(name_parts),
                    "duration": line_words[duration_idx]["text"],
                    "percentage": line_words[percent_idx]["text"],
                }
            )
        elif duration_idx is None and percent_idx is None:
            if entries:
                extra = " ".join(w["text"] for w in line_words)
                entries[-1]["name"] += " " + extra

    return entries


def _parse_detailed_list(lines, start_idx, end_idx):
    entries = []
    current_project = None

    for i in range(start_idx, end_idx):
        line_words = lines[i]
        if _is_footer(line_words):
            continue

        first_x = line_words[0]["x0"] if line_words else None
        if first_x is None:
            continue

        duration_idx = None
        for j, w in enumerate(line_words):
            if TIME_RE.match(w["text"]) and duration_idx is None:
                duration_idx = j
                break

        if duration_idx is None:
            continue

        name_parts = [w["text"] for w in line_words[:duration_idx]]
        amount_words = [w["text"] for w in line_words[duration_idx + 1 :]]

        is_project = first_x < X_PROJECT_DETAIL
        name = " ".join(name_parts)
        amount = " ".join(amount_words)

        if is_project:
            current_project = name

        entries.append(
            DetailedEntry(
                name=name,
                duration=line_words[duration_idx]["text"],
                amount=amount,
                is_project=is_project,
                project=current_project if not is_project else None,
            )
        )

    return entries


def time_to_decimal(time_str: str) -> float:
    parts = time_str.split(":")
    return int(parts[0]) + int(parts[1]) / 60 + int(parts[2]) / 3600


def parse_pdf(pdf_path: str | Path) -> ClockifyReport:
    pdf_path = Path(pdf_path)
    all_words = []

    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            words = page.extract_words()
            for w in words:
                w["page"] = page.page_number
            all_words.extend(words)

    lines = _group_words_into_lines(all_words)

    summary_idx, project_idx, description_idx, detailed_idx = _find_section_indices(
        lines
    )

    summary = _parse_summary(lines[summary_idx:project_idx])

    project_data = _parse_entries_with_percent(
        lines, project_idx + 1, description_idx
    )
    projects = [ProjectEntry(**e) for e in project_data]

    desc_end = detailed_idx if detailed_idx else len(lines)
    desc_data = _parse_entries_with_percent(
        lines, description_idx + 1, desc_end
    )
    descriptions = [DescriptionEntry(**e) for e in desc_data]

    detailed_list = _parse_detailed_list(
        lines,
        detailed_idx + 1 if detailed_idx else len(lines),
        len(lines),
    )

    return ClockifyReport(
        summary=summary,
        projects=projects,
        descriptions=descriptions,
        detailed_list=detailed_list,
    )
