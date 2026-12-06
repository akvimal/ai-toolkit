#!/usr/bin/env python3
"""Copy sdlc deliverables from docs/ to the shared folder named in .sdlc.local.yml.

  python publish.py [--repo DIR] <issue-number> <docs/path.md|csv> [...]

.md files become .docx (headings, bullets, tables, bold; other text stays plain paragraphs),
.csv files are copied as is. Output goes to <shared folder>/<n>/. Stdlib only.
Exit 0 after a publish or a warning (folder unavailable); exit 2 when the input is refused.
"""
import os
import re
import shutil
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

MAX_BYTES = 1024 * 1024
CONFIG = ".sdlc.local.yml"
LABEL = "<shared folder>"


class Refused(Exception):
    pass


class ConversionError(Exception):
    pass


FOLDERS = {"discovery": "discovery", "specs": "spec", "qa": "qa"}
BAD_XML = re.compile("[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


def read_folder(repo: Path):
    cfg = repo / CONFIG
    if not cfg.is_file():
        return None
    for line in cfg.read_text(encoding="utf-8", errors="replace").splitlines():
        m = re.match(r"\s*shared_folder\s*:\s*(.*?)\s*$", line)
        if m:
            v = m.group(1)
            if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
                v = v[1:-1]
            return v or None
    return None


def check_source(repo: Path, n: str, src: str) -> Path:
    if "\x00" in src or Path(src).is_absolute():
        raise Refused(f"source must be a path inside docs/: {src!r}")
    docs = (repo / "docs").resolve()
    p = (repo / src).resolve()
    try:
        p.relative_to(docs)
    except ValueError:
        raise Refused(f"source must be inside docs/: {src!r}") from None
    if p.suffix not in (".md", ".csv"):
        raise Refused(f"only .md and .csv can be published: {src!r}")
    if p.parent.parent != docs or p.parent.name not in FOLDERS or p.stem != n:
        raise Refused(f"source must be docs/<discovery|specs|qa>/{n}.md or .csv: {src!r}")
    if not p.is_file():
        raise Refused(f"no such file: {src!r}")
    if p.stat().st_size > MAX_BYTES:
        raise Refused(f"file is over 1 MB: {src!r}")
    return p


def out_name(p: Path) -> str:
    return FOLDERS[p.parent.name]


# ---- Markdown subset -> docx --------------------------------------------------------------

def runs(text: str) -> str:
    out = []
    text = BAD_XML.sub("�", text)
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if part == "":
            continue
        rpr = "<w:rPr><w:b/></w:rPr>" if i % 2 else ""
        out.append(f'<w:r>{rpr}<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return "".join(out) or '<w:r><w:t></w:t></w:r>'


def para(text, style=None, bullet=False):
    ppr = ""
    if style:
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>'
    elif bullet:
        ppr = '<w:pPr><w:pStyle w:val="ListParagraph"/><w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr></w:pPr>'
    return f"<w:p>{ppr}{runs(text)}</w:p>"


def table(rows):
    cols = max(len(r) for r in rows)
    b = "".join(f'<w:{s} w:val="single" w:sz="4" w:space="0" w:color="808080"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    x = [f"<w:tbl><w:tblPr><w:tblW w:w=\"0\" w:type=\"auto\"/><w:tblBorders>{b}</w:tblBorders></w:tblPr>"
         "<w:tblGrid>" + "<w:gridCol/>" * cols + "</w:tblGrid>"]
    for ri, r in enumerate(rows):
        cells = r + [""] * (cols - len(r))
        x.append("<w:tr>" + "".join(
            "<w:tc><w:tcPr><w:tcW w:w=\"0\" w:type=\"auto\"/></w:tcPr>"
            f"<w:p>{runs(('**' + c + '**') if ri == 0 and c and '**' not in c else c)}</w:p></w:tc>" for c in cells) + "</w:tr>")
    x.append("</w:tbl>")
    return "".join(x)


def body_xml(md: str) -> str:
    out, rows = [], []
    def flush():
        nonlocal rows
        if rows:
            out.append(table(rows))
            out.append("<w:p/>")
            rows = []
    fenced = False
    for line in md.splitlines():
        s = line.rstrip()
        if s.lstrip().startswith("```"):
            flush()
            fenced = not fenced
            continue
        if fenced:
            if s.strip():
                out.append(para(s))
            continue
        if re.match(r"^\s*\|.*\|\s*$", s):
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s.strip().strip("|"))]
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c) and any(cells):
                continue
            rows.append(cells)
            continue
        flush()
        if not s.strip():
            continue
        h = re.match(r"^(#{1,6})\s+(.*)$", s)
        b = re.match(r"^\s*[-*+]\s+(.*)$", s)
        if h:
            out.append(para(h.group(2), style=f"Heading{len(h.group(1))}"))
        elif b:
            out.append(para(b.group(1), bullet=True))
        else:
            out.append(para(s))
    flush()
    return "".join(out)


NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def styles_xml():
    sizes = {1: 32, 2: 28, 3: 26, 4: 24, 5: 22, 6: 22}
    hs = "".join(
        f'<w:style w:type="paragraph" w:styleId="Heading{i}"><w:name w:val="heading {i}"/><w:basedOn w:val="Normal"/>'
        f'<w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="80"/>'
        f'<w:outlineLvl w:val="{i - 1}"/></w:pPr><w:rPr><w:b/><w:sz w:val="{z}"/></w:rPr></w:style>'
        for i, z in sizes.items())
    return (f'{HEAD}<w:styles {NS}><w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/>'
            '<w:qFormat/><w:pPr><w:spacing w:after="120"/></w:pPr><w:rPr><w:sz w:val="22"/></w:rPr></w:style>'
            + hs + '<w:style w:type="paragraph" w:styleId="ListParagraph"><w:name w:val="List Paragraph"/>'
            '<w:basedOn w:val="Normal"/><w:qFormat/><w:pPr><w:ind w:left="720"/></w:pPr></w:style></w:styles>')


NUMBERING = (f'{HEAD}<w:numbering {NS}><w:abstractNum w:abstractNumId="0"><w:multiLevelType w:val="hybridMultilevel"/>'
             '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/><w:lvlText w:val="&#8226;"/>'
             '<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="720" w:hanging="360"/></w:pPr></w:lvl></w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>')

CONTENT_TYPES = (f'{HEAD}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                 '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                 '<Default Extension="xml" ContentType="application/xml"/>'
                 '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
                 '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
                 '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/>'
                 '</Types>')
RELS = (f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
DOC_RELS = (f'{HEAD}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/numbering" Target="numbering.xml"/></Relationships>')


def to_docx(md: str, dest: Path):
    """Write md as a .docx at dest. Fixed timestamps, so the same input gives the same bytes."""
    doc = f'{HEAD}<w:document {NS}><w:body>{body_xml(md)}</w:body></w:document>'
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in (("[Content_Types].xml", CONTENT_TYPES), ("_rels/.rels", RELS),
                           ("word/document.xml", doc), ("word/_rels/document.xml.rels", DOC_RELS),
                           ("word/styles.xml", styles_xml()), ("word/numbering.xml", NUMBERING)):
            z.writestr(zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0)), data.encode("utf-8"), zipfile.ZIP_DEFLATED)


# ---- main ----------------------------------------------------------------------------------

def convert(p: Path, dest: Path):
    try:
        to_docx(p.read_text(encoding="utf-8", errors="replace"), dest)
    except OSError:
        raise
    except Exception as e:
        raise ConversionError(str(e)) from e


def put(tmp: Path, final: Path, writer):
    try:
        writer(tmp)
        os.replace(tmp, final)
    finally:
        if tmp.exists():
            tmp.unlink()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    repo = Path.cwd()
    if "--repo" in args:
        i = args.index("--repo")
        if i + 1 >= len(args):
            print("refused: --repo needs a folder", file=sys.stderr)
            return 2
        repo = Path(args[i + 1])
        del args[i:i + 2]
    try:
        if len(args) < 2:
            raise Refused("usage: publish.py [--repo DIR] <issue-number> <docs/file> [...]")
        if not re.fullmatch(r"[1-9][0-9]{0,8}", args[0]):
            raise Refused(f"issue number must be a positive integer: {args[0]!r}")
        n, sources = args[0], [check_source(repo, args[0], s) for s in args[1:]]
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2

    folder = read_folder(repo)
    if not folder:
        print(f"Shared folder not set ({CONFIG}); deliverables stay in docs/.")
        return 0
    root = Path(folder).expanduser()
    if not root.is_dir():
        print("Shared folder does not exist; deliverables stay in docs/.")
        return 0
    target = root / n
    try:
        target.mkdir(exist_ok=True)
        probe = target / ".sdlc-write-test"
        probe.write_bytes(b"")
        probe.unlink()
    except OSError:
        print("Shared folder is not writable; deliverables stay in docs/.")
        return 0

    for p in sources:
        name = out_name(p)
        try:
            if p.suffix == ".csv":
                final = target / f"{name}.csv"
                put(target / f".{name}.csv.tmp", final, lambda t, p=p: shutil.copyfile(p, t))
            else:
                final = target / f"{name}.docx"
                try:
                    put(target / f".{name}.docx.tmp", final, lambda t, p=p: convert(p, t))
                except ConversionError:
                    print(f"warning: could not convert {p.name} to .docx; copying it as .md instead.")
                    final = target / f"{name}.md"
                    put(target / f".{name}.md.tmp", final, lambda t, p=p: shutil.copyfile(p, t))
            print(f"published {LABEL}/{n}/{final.name}")
        except OSError:
            print(f"warning: could not write {name}; it stays in docs/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
