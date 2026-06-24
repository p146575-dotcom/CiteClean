"""EndNote XML reader and conservative writer."""

from __future__ import annotations

import copy
import xml.etree.ElementTree as StdET
from pathlib import Path

from defusedxml import ElementTree as SafeET

from ..models import LibraryDocument, Record


def _text(element: StdET.Element | None) -> str:
    if element is None:
        return ""
    return "".join(element.itertext()).strip()


def _first(element: StdET.Element, paths: tuple[str, ...]) -> StdET.Element | None:
    for path in paths:
        found = element.find(path)
        if found is not None:
            return found
    return None


def parse_endnote_xml(path: str | Path) -> LibraryDocument:
    source = Path(path)
    tree = SafeET.parse(source)
    root = tree.getroot()
    elements = root.findall(".//record")
    records: list[Record] = []
    used_ids: set[str] = set()
    for index, element in enumerate(elements, start=1):
        record_id = _text(element.find("rec-number")) or str(index)
        if record_id in used_ids:
            record_id = f"{record_id}#{index}"
        used_ids.add(record_id)
        ref_type_element = element.find("ref-type")
        record_type = ""
        if ref_type_element is not None:
            record_type = ref_type_element.attrib.get("name", "") or _text(ref_type_element)
        authors_parent = element.find("./contributors/authors")
        authors = []
        if authors_parent is not None:
            authors = [
                _text(author) for author in authors_parent.findall("author") if _text(author)
            ]
        records.append(
            Record(
                record_id=record_id,
                index=index,
                source_format="endnote-xml",
                record_type=record_type,
                title=_text(_first(element, ("./titles/title", "./title"))),
                authors=authors,
                year=_text(_first(element, ("./dates/year", "./year"))),
                journal=_text(
                    _first(
                        element,
                        (
                            "./titles/secondary-title",
                            "./periodical/full-title",
                            "./secondary-title",
                        ),
                    )
                ),
                volume=_text(element.find("volume")),
                issue=_text(_first(element, ("number", "issue"))),
                pages=_text(element.find("pages")),
                doi=_text(
                    _first(
                        element,
                        ("electronic-resource-num", "doi", "./urls/related-urls/url"),
                    )
                ),
                url=_text(_first(element, ("./urls/web-urls/url", "url"))),
                raw=element,
            )
        )
    return LibraryDocument(source, "endnote-xml", records, tree)


def _set_styled_text(parent: StdET.Element, path: str, value: str) -> None:
    if not value and parent.find(path) is None:
        return
    parts = path.split("/")
    current = parent
    for part in parts:
        child = current.find(part)
        if child is None:
            child = StdET.SubElement(current, part)
        current = child
    style = current.find("style")
    if style is not None:
        style.text = value
        for child in list(style):
            style.remove(child)
    else:
        current.text = value


def _sync_record(element: StdET.Element, record: Record) -> None:
    _set_styled_text(element, "titles/title", record.title)
    _set_styled_text(element, "dates/year", record.year)
    _set_styled_text(element, "titles/secondary-title", record.journal)
    _set_styled_text(element, "volume", record.volume)
    _set_styled_text(element, "number", record.issue)
    _set_styled_text(element, "pages", record.pages)
    _set_styled_text(element, "electronic-resource-num", record.doi)
    if record.url or element.find("./urls/web-urls/url") is not None:
        _set_styled_text(element, "urls/web-urls/url", record.url)

    contributors = element.find("contributors")
    if contributors is None:
        if not record.authors:
            return
        contributors = StdET.SubElement(element, "contributors")
    authors_element = contributors.find("authors")
    if authors_element is None:
        if not record.authors:
            return
        authors_element = StdET.SubElement(contributors, "authors")
    for author in list(authors_element.findall("author")):
        authors_element.remove(author)
    for author in record.authors:
        child = StdET.SubElement(authors_element, "author")
        child.text = author


def export_endnote_xml(
    document: LibraryDocument,
    output_path: str | Path,
    removed_record_ids: set[str] | None = None,
) -> None:
    removed = removed_record_ids or set()
    tree = copy.deepcopy(document.raw_document)
    root = tree.getroot()
    record_index = 0
    for parent in root.iter():
        for child in list(parent):
            if child.tag != "record":
                continue
            if record_index >= len(document.records):
                continue
            record = document.records[record_index]
            record_index += 1
            if record.record_id in removed:
                parent.remove(child)
            else:
                _sync_record(child, record)
    StdET.indent(tree, space="  ")
    tree.write(Path(output_path), encoding="utf-8", xml_declaration=True)
