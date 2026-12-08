#!/usr/bin/env python3
"""Export the scientific BibLaTeX database into the static bibliography page."""

import argparse
from collections import Counter
from html import escape
from itertools import groupby
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from unicodedata import normalize
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree

SITE = Path(__file__).resolve().parent
NS = {"b": "http://biblatex-biber.sourceforge.net/biblatexml"}

# Biber decodes accents, but leaves custom math in titles in LaTeX.
MATH_TITLES = {
    r"$^{37}\mathrm{Ar}$": "³⁷Ar",
    r"$^{127}\mathrm{I}$": "¹²⁷I",
    r"$\mathrm{{NaI}}\ensuremath{\nu}\mathrm{E}$": "NaIνE",
    r"$^{nat}\mathrm{Pb}({\ensuremath{\nu}}_{e},\mathrm{X}n)$": "ⁿᵃᵗPb(νₑ,Xn)",
    r"${D}_2{O}$": "D₂O",
}


def clean(value):
    for latex, text in MATH_TITLES.items():
        value = value.replace(latex, text)
    value = value.replace("{", "").replace("}", "")
    if "\\" in value or "$" in value:
        raise ValueError(f"Add a display form for the remaining LaTeX in {value!r}")
    return normalize("NFC", " ".join(value.split()))


def field(entry, name):
    return clean(entry.findtext(f"b:{name}", default="", namespaces=NS))


def author_name(name):
    parts = {}
    for part in name.findall("b:namepart", NS):
        parts[part.get("type")] = clean(" ".join(part.itertext()))
    return " ".join(parts[key] for key in ("given", "prefix", "family", "suffix") if key in parts)


def publication_link(entry):
    doi = field(entry, "doi")
    if doi:
        return f"https://doi.org/{quote(doi, safe='/')}", "DOI"
    url = field(entry, "url")
    if not url:
        return "", ""
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        raise ValueError(f"Invalid publication URL {url!r}")
    if parsed.hostname in {"aps.org", "link.aps.org", "iopscience.iop.org"}:
        doi = re.search(r"10\.\d{4,9}/[^\s]+", parsed.path.removesuffix("/meta"))
        if doi:
            return f"https://doi.org/{quote(doi[0], safe='/')}", "DOI"
    return url, "Publisher"


def publication(entry):
    key = entry.get("id")
    title = field(entry, "title")
    venue = field(entry, "journaltitle") or field(entry, "booktitle")
    authors = [author_name(name) for name in entry.findall("b:names[@type='author']/b:name", NS)]
    url, link_label = publication_link(entry)
    date = field(entry, "date") or field(entry, "year")
    if not (title and venue and authors and re.fullmatch(r"\d{4}(?:-\d{2}){0,2}", date)):
        raise ValueError(f"Missing or unsupported citation fields for {key}")

    pages = []
    for item in entry.findall("b:pages/b:list/b:item", NS):
        pages.append("–".join(child.text for child in item) if len(item) else item.text)
    citation = ", ".join(filter(None, (venue, field(entry, "volume"), ", ".join(pages))))
    citation = f"{citation} ({date[:4]})"
    byline = authors[0] + (" et al." if len(authors) > 1 else "")
    full_byline = "; ".join(escape(name) for name in authors)
    title_html = escape(title)
    source_link = ""
    if url:
        url = escape(url)
        title_html = f'<a href="{url}">{title_html}</a>'
        source_link = f'\n          <a class="bib-link" href="{url}" aria-label="{link_label} for {escape(title)}">{link_label}</a>'
    html = f"""        <article class="bib-entry">
          <div>
            <h3>{title_html}</h3>
            <p class="paper-meta">{escape(byline)} · <cite>{escape(citation)}</cite></p>
            <details>
              <summary>Authors ({len(authors)})</summary>
              <p>{full_byline}</p>
            </details>
          </div>{source_link}
        </article>"""
    return date, title, html


def replace_block(page, name, contents):
    start = f"<!-- {name} -->"
    end = f"<!-- /{name} -->"
    before, marker, after = page.partition(start)
    _, closing, remainder = after.partition(end)
    if not marker or not closing:
        raise ValueError(f"The page is missing its {name!r} markers")
    return f"{before}{start}{contents}{end}{remainder}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bib", type=Path, default=SITE.parent / "CV" / "own-bib.bib")
    parser.add_argument("--biber", default="biber", help="Path to Biber or tectonic-biber")
    args = parser.parse_args()

    biber = shutil.which(args.biber)
    if not biber:
        parser.error(f"Could not find {args.biber!r}. Pass the path to Biber with --biber.")

    with TemporaryDirectory(prefix="scientific-site-bib-") as work:
        shutil.copyfile(args.bib, Path(work, "publications.bib"))
        subprocess.run(
            [biber, "--tool", "--output-format=biblatexml",
             "--output-file=publications.xml", "publications.bib"],
            cwd=work,
            check=True,
        )
        entries = ElementTree.parse(Path(work, "publications.xml")).findall("b:entry", NS)

    if not entries:
        raise ValueError("The bibliography contains no entries")
    duplicates = [key for key, count in Counter(entry.get("id") for entry in entries).items() if count > 1]
    if duplicates:
        raise ValueError(f"Duplicate bibliography keys {duplicates}")
    papers = sorted((publication(entry) for entry in entries), key=lambda paper: paper[1].casefold())
    papers.sort(key=lambda paper: paper[0], reverse=True)

    years = []
    sections = []
    for year, group in groupby(papers, key=lambda paper: paper[0][:4]):
        years.append(year)
        articles = "\n".join(paper[2] for paper in group)
        sections.append(f"""      <section class="bib-year" data-year="{year}" aria-labelledby="year-{year}">
        <h2 id="year-{year}">{year}</h2>
        <div>
{articles}
        </div>
      </section>""")

    page_path = SITE / "public" / "publications" / "index.html"
    page = page_path.read_text(encoding="utf-8")
    page = replace_block(page, "entries", "\n" + "\n".join(sections) + "\n")
    date_range = years[0] if len(years) == 1 else f"{years[-1]}–{years[0]}"
    page = replace_block(page, "stats", f"{len(papers)} journal and proceedings publications, {date_range}")
    page_path.write_text(page, encoding="utf-8")
    print(f"Exported {len(papers)} publications ({date_range})")


if __name__ == "__main__":
    main()
