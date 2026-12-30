"""Write the programme files of the ICANN atlas from dblp and the contents pages of the publisher.

The papers are not copied by hand: they come from dblp, which lists every paper with its authors and
gives every author a *dblp person id* ("pid"). Two people with the same name have different pids
(dblp prints them "Wei Zhang 0015", "Wei Zhang 0001"), so the pid tells people apart better than the name.

Input files (made once; the first one is not kept in this repository):
  --dblp   one line per dblp record (https://dblp.org/xml/), TAB-separated: year, dblp key, dblp type, title,
           authors, pages, link, crossref (the dblp key of the book). Authors are "Name#pid" joined by ";".
  data/sources/parts.tsv    which works belong to ICANN, one a line: year of the conference, dblp key, kind, part.
           kind: paper, invited. part: the session of the programme or the chapter of the book, for example
           "Spiking Neural Networks" (from the contents pages of the books and the programmes); empty when neither names one.
           The order of the lines is the order of the programme.
  data/sources/extra.tsv    the same columns as --dblp: works that dblp lacks, from the publisher.
           An author is joined to a dblp person when only one dblp person has this name, or only one of them wrote
           with a co-author of the paper; otherwise the pid is empty and the name is shown as printed.
  data/sources/talks.tsv    what the proceedings do not hold: year, kind (keynote, invited, panel, tutorial), title, people
           ("Name#pid" joined by ";"; "Name [moderator]#pid" leads a panel). From the web sites of the conferences.
  data/sources/chairs.tsv   year, session, its chair ("Name#pid").

Run:  python3 tools/import_dblp.py --dblp dblp.tsv
It writes data/programs/<conference><year>.txt and the dblp ids of all people at the end of data/people.yaml.

How a person is written in a programme file: "Wei Zhang {Wei Zhang Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Wei Zhang").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SHORT = config()["short"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Wei Zhang 0015"
FRONT = re.compile(r"^(foreword|preface|front ?matter|message from|author index|subject index|errata|erratum|frontmatter)\b", re.I)
SRC = DATA / "sources"
READ = "2026-12-30"
TALKS = (("keynote", "Keynotes"), ("invited", "Invited Talks"), ("panel", "Panels"), ("tutorial", "Tutorials"))
SHOWN_AS_TALK = ("tutorial",)
SITES = {1995: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/2006-June/004947.html",
         1997: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/1997-August/017858.html",
         1998: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/1998-June/018429.html",
         1999: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/1999-August/019243.html",
         2001: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/2001-May/020201.html",
         2005: "https://mailman.srv.cs.cmu.edu/pipermail/connectionists/2005-January/021863.html",
         2016: "https://e-nns.org/icanns/2016-2/",
         2017: "https://e-nns.org/icanns/2017-2/",
         2018: "https://e-nns.org/icanns/2018-2/",
         2019: "https://e-nns.org/icanns/2019-2/",
         2020: "https://e-nns.org/icann2020/",
         2021: "https://e-nns.org/icann2021/",
         2022: "https://e-nns.org/icann2022/",
         2023: "https://e-nns.org/icann2023/",
         2024: "https://e-nns.org/icann2024/",
         2025: "https://e-nns.org/icann2025/",
         2026: "https://e-nns.org/icann2026/"}
# the books of the proceedings (Springer); their contents pages: https://doi.org/<number>
VOLUMES = {1993: "10.1007/978-1-4471-2063-6",
           1994: "10.1007/978-1-4471-2097-1",
           1996: "10.1007/3-540-61510-5",
           1997: "10.1007/BFb0020124",
           1998: "10.1007/978-1-4471-1599-1",
           2001: "10.1007/3-540-44668-0",
           2002: "10.1007/3-540-46084-5",
           2003: "10.1007/3-540-44989-2",
           2005: "10.1007/11550822 10.1007/11550907",
           2006: "10.1007/11840817 10.1007/11840930",
           2007: "10.1007/978-3-540-74690-4 10.1007/978-3-540-74695-9",
           2008: "10.1007/978-3-540-87536-9 10.1007/978-3-540-87559-8",
           2009: "10.1007/978-3-642-04274-4 10.1007/978-3-642-04277-5",
           2010: "10.1007/978-3-642-15819-3 10.1007/978-3-642-15822-3 10.1007/978-3-642-15825-4",
           2011: "10.1007/978-3-642-21735-7 10.1007/978-3-642-21738-8",
           2012: "10.1007/978-3-642-33269-2 10.1007/978-3-642-33266-1",
           2013: "10.1007/978-3-642-40728-4",
           2014: "10.1007/978-3-319-11179-7",
           2016: "10.1007/978-3-319-44778-0 10.1007/978-3-319-44781-0",
           2017: "10.1007/978-3-319-68600-4 10.1007/978-3-319-68612-7",
           2018: "10.1007/978-3-030-01418-6 10.1007/978-3-030-01421-6 10.1007/978-3-030-01424-7",
           2019: "10.1007/978-3-030-30487-4 10.1007/978-3-030-30484-3 10.1007/978-3-030-30508-6 10.1007/978-3-030-30490-4 10.1007/978-3-030-30493-5",
           2020: "10.1007/978-3-030-61609-0 10.1007/978-3-030-61616-8",
           2021: "10.1007/978-3-030-86362-3 10.1007/978-3-030-86340-1 10.1007/978-3-030-86365-4 10.1007/978-3-030-86380-7 10.1007/978-3-030-86383-8",
           2022: "10.1007/978-3-031-15919-0 10.1007/978-3-031-15931-2 10.1007/978-3-031-15934-3 10.1007/978-3-031-15937-4",
           2023: "10.1007/978-3-031-44207-0 10.1007/978-3-031-44204-9 10.1007/978-3-031-44210-0 10.1007/978-3-031-44213-1 10.1007/978-3-031-44216-2 10.1007/978-3-031-44192-9 10.1007/978-3-031-44223-0 10.1007/978-3-031-44195-0 10.1007/978-3-031-44198-1 10.1007/978-3-031-44201-8",
           2024: "10.1007/978-3-031-72332-2 10.1007/978-3-031-72359-9 10.1007/978-3-031-72335-3 10.1007/978-3-031-72338-4 10.1007/978-3-031-72341-4 10.1007/978-3-031-72344-5 10.1007/978-3-031-72347-6 10.1007/978-3-031-72350-6 10.1007/978-3-031-72353-7 10.1007/978-3-031-72356-8 10.1007/978-3-031-72381-0",
           2025: "10.1007/978-3-032-04558-4 10.1007/978-3-032-04546-1 10.1007/978-3-032-04549-2 10.1007/978-3-032-04555-3 10.1007/978-3-032-04552-2",
           2026: "10.1007/978-3-032-38398-3 10.1007/978-3-032-38401-0 10.1007/978-3-032-38410-2 10.1007/978-3-032-38407-2 10.1007/978-3-032-38404-1"}
WITH_IJCNN = (2000, 2004)
TRACKS = ("poster", "demo", "journal")     # shown as a part of the conference with a kind of its own (CONFERENCE-ATLAS.md)


def code(pid):
    """a dblp person id in letters: "67/2499-3" -> "Dblpghxcejjyd" """
    table = {"/": "x", "-": "y", **{str(i): "abcdefghij"[i] for i in range(10)}}
    return "Dblp" + "".join(c if c.isalpha() else table.get(c, "y") for c in pid.lower())


def clean_title(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in ("@", "#"):
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def read_tsv(path, columns=8):
    if not pathlib.Path(path).exists():
        return []
    return [(ln.split("\t") + [""] * columns)[:columns] for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("# ")]


class People:
    """Writes the authors of a record as "Name {Main Name Dblp...}" and remembers their dblp ids."""

    def __init__(self, lines):
        spell = collections.defaultdict(collections.Counter)
        for f in lines:
            for a in html.unescape(f[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid:
                    spell[pid][SUFFIX.sub("", name).partition(" [")[0].strip()] += 1
        self.main = {pid: min(c, key=lambda n: (-c[n], n)) for pid, c in spell.items()}
        self.pid_of = {}

    def write(self, authors):
        out = []
        for a in html.unescape(authors).split(";"):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            shown, _, role = shown.partition(" [")
            if pid:
                full = f"{self.main[pid]} {code(pid)}"
                self.pid_of[name_key(full)] = pid
                shown = f"{shown} {{{full}}}"
            shown += f" [{role}" if role else ""
            if shown and shown not in out:
                out.append(shown)
        return out


def write_ids(path, pid_of):
    """the dblp id of every person, after the decisions made by hand"""
    head = path.read_text(encoding="utf-8").split(MARK)[0].rstrip() if path.exists() else ""
    if not re.search(r"(?m)^info:", head):
        head += "\n\ninfo:"
    body = [f'  - {{id: {k}, dblp: "{pid_of[k]}"}}' for k in sorted(pid_of)]
    path.write_text(head.lstrip() + "\n" + MARK + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{path}: {len(body)} dblp ids")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    args = ap.parse_args()
    parts = read_tsv(SRC / "parts.tsv", 4)
    wanted = {p[1] for p in parts}
    extra = {f[1]: f for f in read_tsv(SRC / "extra.tsv")}
    rec = {f[1]: f for f in read_tsv(args.dblp) if f[1] in wanted} | extra
    talks = read_tsv(SRC / "talks.tsv", 4)
    chairs = {(int(c[0]), c[1]): c[2] for c in read_tsv(SRC / "chairs.tsv", 3)}
    who = People([rec[p[1]] for p in parts] + [["", "", "", "", t[3]] for t in talks] + [["", "", "", "", c] for c in chairs.values()])
    by_year = collections.defaultdict(list)
    for p in parts:
        by_year[int(p[0])].append(p)
    for t in talks:
        by_year[int(t[0])]          # a year may have talks only (1995)
    for year, rows in sorted(by_year.items()):
        head = [f"# {SHORT} {year}",
                f"# source: https://dblp.org/db/conf/{'ijcnn' if year in WITH_IJCNN else CONF}/ (dblp XML dump https://dblp.org/xml/, read {READ})"]
        if year in WITH_IJCNN:
            head.append("# One meeting with two names: ICANN and IJCNN were held together, with one programme and one book.")
        if all(p[1] in extra for p in rows):          # dblp does not have this year
            head = head[:1] + ([f"# source: https://www.crossref.org/ (the publisher's records of the book, read {READ})"] if rows else [])
        if year in VOLUMES:
            head += [f"# source: https://doi.org/{v} (the contents page of the book, read {READ})" for v in VOLUMES[year].split()]
        if year in SITES:
            head.append(f"# source: {SITES[year]} (the programme or the call for participation, read {READ})")
        more = sum(p[1] in extra for p in rows)
        if more:
            head.append(f"# {more} works that dblp lacks: data/sources/extra.tsv")
        left, seen, blocks, count = [], set(), collections.OrderedDict(), 0
        for _, key, kind, part in rows:
            title, people = clean_title(rec[key][3]), who.write(rec[key][4])
            if FRONT.search(title) or not people:
                left.append(f"# {'front matter' if FRONT.search(title) else 'no authors in any source'}, left out: {title}")
                continue
            again = title_key(title)
            if again in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen.add(again)
            count += 1
            title = re.sub(r"^(Invited Talk|Panel): ", "", title) if kind in ("invited", "panel") else title
            start = f"@{kind} " if kind in ("invited", "panel") else ""
            blocks.setdefault((kind if kind in TRACKS else "", part), []).append(f"{start}{title} | {'; '.join(people)}")
        body = []
        for (kind, part), lines in sorted(blocks.items(), key=lambda b: (bool(b[0][0]), bool(b[0][1]))):   # the main programme first
            if kind:
                body += [f"@track {kind} {part}"] + lines + ["@track"]
            else:
                chair = "; ".join(who.write(chairs.get((year, part), "")))
                body += ([f"@session {part} | {chair}".rstrip()] if part else []) + lines
        for kind, name in TALKS:
            lines = []
            for y, k, title, people in talks:
                title = clean_title(title)
                if int(y) == year and k == kind and title_key(title) not in seen:
                    seen.add(title_key(title))
                    lines.append(f"@{'talk' if kind in SHOWN_AS_TALK else kind} {title} | {'; '.join(who.write(people))}")
            chair = "; ".join(who.write(chairs.get((year, name), "")))
            body += ([f"@session {name} | {chair}".rstrip()] if lines else []) + lines
        if not any(p[3] and p[2] == "paper" for p in rows):
            head.append("# GAP: no sessions (no programme with their names is open).")
        if not any(y == year for y, _ in chairs):
            head.append("# GAP: no session chairs.")
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {count} works, {len(left)} left out")
    write_ids(DATA / "people.yaml", who.pid_of)


if __name__ == "__main__":
    main()
