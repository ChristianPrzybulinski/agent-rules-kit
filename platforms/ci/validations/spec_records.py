"""Embedded spec records: lossless Markdown projections backed by one canonical FEAT.

parse_embedded is the public audit API: metadata excludes only the ``record``
discriminator, body restores standalone heading levels, and source spans retain
all original bytes. RecordPath never writes a projected standalone file.
"""
from __future__ import annotations

import re
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from html import unescape
from pathlib import Path
from typing import Callable

KINDS = frozenset(("requirement", "decision", "need", "process", "debt", "enabler"))
HEADING = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*$", re.M)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
ID = re.compile(r"[A-Z][A-Z0-9]*(?:-[A-Z]+)*-\d{2,}")


@dataclass(frozen=True)
class EmbeddedRecord:
    source: Path
    kind: str
    data: dict
    body: str
    start: int
    end: int
    metadata_start: int
    metadata_end: int
    body_start: int
    level: int

    @property
    def id(self) -> str:
        return self.data["id"]

    @property
    def anchor(self) -> str:
        return self.id.lower()

    @property
    def path(self) -> RecordPath:
        return RecordPath(self.source, self.id)


def yaml_loader(text: str) -> dict:
    # check_spec owns both the full and dependency-free YAML parsers.
    import check_spec
    return check_spec.load_yaml(text)


@dataclass(frozen=True)
class SourceLine:
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class RecordSource:
    path: Path
    text: str
    lines: list[SourceLine]


def markdown_lines(text: str) -> list[SourceLine]:
    out, offset = [], 0
    for line in text.splitlines(keepends=True):
        out.append(SourceLine(offset, offset + len(line), line.rstrip("\r\n")))
        offset += len(line)
    return out


def inline_code_end(text: str, start: int, ticks: str) -> int:
    """Match an exact backtick run within the current Markdown paragraph."""
    after = start + len(ticks)
    prefix = text[:start]
    if (len(prefix) - len(prefix.rstrip("\\"))) % 2:
        return after
    paragraph = re.split(r"\n[ \t]*\n|\n(?= {0,3}(?:#{1,6}[ \t]|`{3,}|~{3,}|<!--))", text[after:], maxsplit=1)[0]
    close = re.search(r"(?<!`)" + ticks + r"(?!`)", paragraph)
    return after + close.end() if close else after


def visible_markdown(text: str) -> str:
    """Mask HTML comments without moving spans; fenced and inline code stays literal."""
    if "<!--" not in text:
        return text
    lines, comment, fence, code_end = [], False, None, -1
    for source in markdown_lines(text):
        line = text[source.start:source.end]
        marker = FENCE.match(line.rstrip("\r\n"))
        if fence is not None:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
            lines.append(line)
            continue
        if not comment and marker and source.start >= code_end:
            fence = marker[1]
            lines.append(line)
            continue
        cursor, visible = 0, []
        while cursor < len(line):
            if source.start + cursor < code_end:
                end = min(len(line), code_end - source.start)
                visible.append(line[cursor:end])
                cursor = end
                continue
            token = re.search(r"<!--|`+", line[cursor:]) if not comment else None
            start = cursor if comment else cursor + token.start() if token else -1
            if start < 0:
                visible.append(line[cursor:])
                break
            visible.append(line[cursor:start])
            if token and token[0].startswith("`"):
                code_end = inline_code_end(text, source.start + start, token[0])
                cursor = start
                continue
            close = line.find("-->", start if comment else start + 4)
            end = len(line) if close < 0 else close + 3
            visible.append(re.sub(r"[^\r\n]", " ", line[start:end]))
            comment, cursor = close < 0, end
        lines.append("".join(visible))
    return "".join(lines)


def shift_headings(text: str, amount: int) -> str:
    """Shift actual headings only; fenced examples keep their original bytes."""
    lines, fence = [], None
    visible = visible_markdown(text).splitlines(keepends=True)
    for line, scanned in zip(text.splitlines(keepends=True), visible):
        marker = FENCE.match(scanned.rstrip("\r\n"))
        if marker:
            token, tail = marker.groups()
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not tail.strip():
                fence = None
        heading = HEADING.fullmatch(scanned.rstrip("\r\n")) if fence is None and not marker else None
        if heading:
            depth = len(heading[1]) + amount
            if not 1 <= depth <= 6:
                raise ValueError("spec-record heading exceeds Markdown levels 1–6")
            line = "#" * depth + line[len(heading[1]):]
        lines.append(line)
    return "".join(lines)


def record_at(document: RecordSource, index: int, loader: Callable) -> EmbeddedRecord:
    source, text, lines = document.path, document.text, document.lines
    previous = index - 1
    while previous >= 0 and not lines[previous].text.strip():
        previous -= 1
    heading = HEADING.fullmatch(lines[previous].text) if previous >= 0 else None
    if heading is None or len(heading[1]) < 2:
        raise ValueError(f"{source}: spec-record must immediately follow an ID-only heading of level 2–6")
    stop = index + 1
    while stop < len(lines) and lines[stop].text != "```":
        stop += 1
    if stop == len(lines):
        raise ValueError(f"{source}: spec-record fence is not closed")
    metadata_start, metadata_end = lines[index].end, lines[stop].start
    try:
        data = loader(text[metadata_start:metadata_end])
    except ValueError as error:
        raise ValueError(f"{source}: spec-record invalid YAML: {error}") from error
    if not isinstance(data, dict):
        raise ValueError(f"{source}: spec-record metadata must be a mapping")
    data = dict(data)
    kind, rid = data.pop("record", None), data.get("id")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError(f"{source}: spec-record unknown record kind {kind!r}")
    if not isinstance(rid, str) or not ID.fullmatch(rid) or heading[2] != rid:
        raise ValueError(f"{source}: spec-record heading must equal its id {rid!r}, with no title")
    level = len(heading[1])
    end = record_body_end(document, stop + 1, level)
    body_start = lines[stop].end
    body = f"# {rid}\n" + shift_headings(text[body_start:end], 1 - level)
    return EmbeddedRecord(source, kind, data, body, lines[previous].start, end,
                          metadata_start, metadata_end, body_start, level)


def record_body_end(document: RecordSource, first: int, level: int) -> int:
    fence = None
    for line in document.lines[first:]:
        marker = FENCE.match(line.text)
        if marker:
            token, tail = marker.groups()
            if fence is None:
                if tail.strip() == "spec-record":
                    raise ValueError(f"{document.path}: spec-record records cannot be nested")
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not tail.strip():
                fence = None
        child = HEADING.fullmatch(line.text) if fence is None and not marker else None
        if child and len(child[1]) <= level:
            return line.start
    return len(document.text)


def parse_embedded(source: Path, text: str | None = None,
                   loader: Callable = yaml_loader) -> list[EmbeddedRecord]:
    """Read records without changing files; reject malformed fences, IDs and nested records."""
    text = source.read_text(encoding="utf-8") if text is None else text
    if "spec-record" not in text:
        return []
    document = RecordSource(source, text, markdown_lines(visible_markdown(text)))
    records, fence = [], None
    skip_until = -1
    for index, line in enumerate(document.lines):
        if line.start < skip_until:
            continue
        marker = FENCE.match(line.text)
        if not marker:
            continue
        token, tail = marker.groups()
        if fence is not None:
            if token[0] == fence[0] and len(token) >= len(fence) and not tail.strip():
                fence = None
            continue
        if "spec-record" in tail:
            if line.text != "```spec-record":
                raise ValueError(f"{source}: spec-record must use an exact ```spec-record fence")
            record = record_at(document, index, loader)
            if any(previous.id == record.id for previous in records):
                raise ValueError(f"{source}: spec-record duplicate id {record.id}")
            records.append(record)
            skip_until = record.end
        else:
            fence = token
    headings = heading_counts(text)
    for record in records:
        if headings.get(record.anchor, 0) != 1:
            raise ValueError(f"{source}: spec-record {record.id} has a duplicate heading anchor")
    return records


_record_parses: ContextVar[dict[tuple[Path, str], list[EmbeddedRecord]] | None] = ContextVar(
    "_record_parses", default=None
)


@contextmanager
def reuse_record_parses():
    """Reuse read-only record parses for the duration of one trace operation."""
    token = _record_parses.set({})
    try:
        yield
    finally:
        _record_parses.reset(token)


def read_records(source: Path, text: str) -> list[EmbeddedRecord]:
    """Read records for this exact source text. Callers treat the returned records as read-only."""
    parses = _record_parses.get()
    if parses is None:
        return parse_embedded(source, text)
    key = (source, text)
    if key not in parses:
        parses[key] = parse_embedded(source, text)
    return parses[key]


def heading_anchor(title: str) -> str:
    """Conservatively reserve ID slugs, including inline Markdown decorations."""
    title = re.sub(r"\s+#+\s*$", "", title)
    title = re.sub(r"<[^>]*>", "", title)
    title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", title)
    title = unescape(title).casefold()
    # IDs contain only letters, digits and hyphens. Removing underscores also
    # reserves emphasized IDs without depending on a complete Markdown parser.
    title = re.sub(r"[^\w\s-]", "", title).replace("_", "")
    return re.sub(r"\s", "-", title.strip())


def heading_counts(text: str) -> dict[str, int]:
    counts, fence = {}, None
    for line in markdown_lines(visible_markdown(text)):
        marker = FENCE.match(line.text)
        if marker:
            token, tail = marker.groups()
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and not tail.strip():
                fence = None
            continue
        heading = HEADING.fullmatch(line.text) if fence is None else None
        if heading:
            anchor = heading_anchor(heading[2])
            counts[anchor] = counts.get(anchor, 0) + 1
    return counts


def project_document(text: str, records: list[EmbeddedRecord]) -> str:
    for record in reversed(records):
        text = text[:record.start] + placeholder(record.id) + text[record.end:]
    return text


def projected_text(record: EmbeddedRecord, text: str) -> str:
    metadata = text[record.metadata_start:record.metadata_end]
    metadata = re.sub(r"(?m)^record:[^\n]*(?:\n|$)", "", metadata)
    return "---\n" + metadata + "---\n" + record.body


@dataclass(frozen=True)
class RecordPath:
    """A record address with explicit IO into its source FEAT, never a synthesized file."""
    source: Path
    record_id: str | None = None

    @property
    def stem(self) -> str:
        return self.record_id or self.source.stem

    @property
    def name(self) -> str:
        return self.stem + self.source.suffix

    @property
    def parent(self) -> Path:
        return self.source.parent

    def __str__(self) -> str:
        return str(self.source) + ("#" + self.record_id.lower() if self.record_id else "")

    def __fspath__(self) -> str:
        return str(self.source)

    def as_posix(self) -> str:
        return str(self)

    def relative_to(self, base: Path) -> Path:
        return Path(str(self.source.relative_to(base)) + ("#" + self.record_id.lower() if self.record_id else ""))

    def is_relative_to(self, base: Path) -> bool:
        return self.source.is_relative_to(base)

    def resolve(self) -> RecordPath:
        return RecordPath(self.source.resolve(), self.record_id)

    def exists(self) -> bool:
        return self.source.exists()

    def read_text(self, encoding: str = "utf-8") -> str:
        text = self.source.read_text(encoding=encoding)
        records = read_records(self.source, text)
        if self.record_id:
            matches = [record for record in records if record.id == self.record_id]
            if len(matches) != 1:
                raise ValueError(f"{self}: spec-record expected exactly one record, found {len(matches)}")
            return projected_text(matches[0], text)
        return project_document(text, records)

    def write_text(self, text: str, encoding: str = "utf-8") -> int:
        original = self.source.read_text(encoding=encoding)
        records = parse_embedded(self.source, original)
        if self.record_id:
            text = replace_record(original, records, self.record_id, text)
        else:
            for record in records:
                marker = placeholder(record.id)
                if text.count(marker) != 1:
                    raise ValueError(f"{self}: cannot write FEAT after removing or duplicating embedded {record.id}")
                text = text.replace(marker, original[record.start:record.end], 1)
        return self.source.write_text(text, encoding=encoding)


def placeholder(rid: str) -> str:
    return f"<!-- spec-record-preserved:{rid} -->\n"


def replace_record(original: str, records: list[EmbeddedRecord], rid: str, text: str) -> str:
    matches = [record for record in records if record.id == rid]
    if len(matches) != 1:
        raise ValueError(f"spec-record {rid}: expected exactly one record, found {len(matches)}")
    record = matches[0]
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", text, re.S)
    if not match:
        raise ValueError(f"spec-record {rid}: projected frontmatter is not closed")
    metadata, body = match.groups()
    data = yaml_loader(metadata)
    if not isinstance(data, dict) or data.get("id") != rid:
        raise ValueError(f"spec-record {rid}: cannot change its stable ID")
    first, separator, rest = body.partition("\n")
    if first != f"# {rid}":
        raise ValueError(f"spec-record {rid}: cannot change its stable heading")
    body = shift_headings(rest, record.level - 1) if separator else ""
    replacement = (original[record.start:record.metadata_start] + f"record: {record.kind}\n" +
                   metadata + "\n" + original[record.metadata_end:record.body_start] + body)
    if replacement and not replacement.endswith("\n"):
        replacement += "\n"
    return original[:record.start] + replacement + original[record.end:]


def embedded_paths(spec_dir: Path, kind: str) -> list[RecordPath]:
    return [record.path for source in sorted((spec_dir / "features").glob("*.md"))
            for record in read_records(source, source.read_text(encoding="utf-8")) if record.kind == kind]
