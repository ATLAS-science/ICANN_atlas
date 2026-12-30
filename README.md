# ICANN Authors Atlas

**Open the atlas: https://atlas-science.github.io/ICANN_atlas/**

A map of the people of **ICANN, the International Conference on Artificial Neural Networks**: the yearly meeting of the
European Neural Network Society ([ENNS](https://e-nns.org/)). An artificial neural network is a program built a little like a brain:
many simple cells pass signals to each other, and the network learns by making some links stronger and others weaker.
For example: after seeing a thousand photos of cats and dogs, it tells them apart by itself.

- Every circle is a person who took part in ICANN.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's ICANN papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

All 35 conferences from 1991 to 2026 (there was none in 2015).

- **Papers**: the papers of the proceedings, with the session or the chapter of the book, for example "Spiking Neural Networks".
  Papers of a poster session are shown as **posters**.
- **2000 and 2004**: in these two years ICANN and IJCNN (International Joint Conference on Neural Networks) were one meeting with one
  programme and one book. ENNS counts them as the 10th and the 14th ICANN, so they are here.
- **Keynotes, invited talks, tutorials, panels**, and the **chairs** of the sessions where a programme names them.
- **Workshops**: 24 workshops that were held only together with ICANN are atlases of their own, because they have their own
  organizers. The list is in [WORKSHOPS.md](WORKSHOPS.md). Their papers are counted there, not here.
  The workshop *Dungeons, Neurons, and Dialogues*, also held with other conferences, is in
  [ML-Workshops_atlas](https://github.com/ATLAS-science/ML-Workshops_atlas).

The exact numbers of the current build are in [`data/stats.json`](data/stats.json).

## Where the data come from

- [dblp](https://dblp.org/db/conf/icann/), the computer science bibliography (dump of 2026-12-29, licence CC0).
  dblp gives every author an id of their own, so two people with the same name stay two circles.
- [Springer](https://link.springer.com/), the publisher: the contents pages of its 81 books were compared with dblp on 2026-12-30.
  They agree title by title; two papers were later taken back by the publisher (retracted).
- [Crossref](https://www.crossref.org/), the records of the publishers: the papers of 1991-1994, 1998 and 1999, which dblp lacks
  (`data/sources/extra.tsv`). Many authors are printed there with initials only; a person is joined to a dblp page when the name and the
  co-authors leave no doubt.
- [e-nns.org](https://e-nns.org/icanns/): the programmes of 2016-2026. The archive of the mailing list
  [Connectionists](https://mailman.srv.cs.cmu.edu/pipermail/connectionists/): the talks and tutorials of 1995-2005 as they were announced.
- The workshops: the books of ICANN and the web pages of the workshops.

## What is missing

- The papers of 1995, volume 1 of 1991 and of 1992, and volume 2 of 1994: no open list of them was found.
- The sessions of 1991, 1992, 1999, 2000, 2004 and 2011.
- Most session chairs (known: a few of 2005 and those of 2016-2018, 2022, 2023 and 2026).
- The invited talks of 1992, 1994, 1999, 2000, 2002-2004 and 2006-2009, and the titles of some others.
- About 15 workshops of 1999-2016 of which only the names and organizers are known.

Do you know something that is missing or wrong? Press "Suggestions & corrections" on the page, or open an
[issue](https://github.com/ATLAS-science/ICANN_atlas/issues).

## Files

| File | What it is |
|---|---|
| `docs/` | the web page and its data |
| `data/programs/icann<year>.txt` | the papers of one conference, one line each, with the sections of the proceedings |
| `data/workshops.yaml` | the list of conferences: number, dates, place |
| `data/sources/parts.tsv` | which works belong to ICANN, their kind and section |
| `data/sources/extra.tsv` | the works dblp lacks |
| `data/sources/talks.tsv`, `chairs.tsv` | keynotes, invited talks, panels, tutorials; session chairs |
| `data/sources/workshop-*.tsv`, `hosts.tsv` | the workshops and what was given there |
| `<workshop>/data/`, `docs/<workshop>/` | the data and the page of one workshop |
| `tools/import_workshops.py`, `tools/build_workshops.sh` | write and build the workshops |
| `tools/import_dblp.py` | writes the programme files |
| `tools/build_atlas.py`, `tools/check_atlas.py` | build and check the atlas (the same in all [conference atlases](CONFERENCE-ATLAS.md)) |

To rebuild: `pip install -r requirements.txt`, then `python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
