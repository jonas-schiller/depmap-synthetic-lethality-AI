# Data licence and attribution

The MIT licence in `LICENSE` covers the **code in this repository only**.

The DepMap data, and any file derived closely from it (for example per-gene
score tables), are licensed by their creator under
[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).
No DepMap data files are included in this repository; they are downloaded into
`data/external/`, which is not tracked by git.

## Creator and citation

> DepMap, Broad DepMap Public 26Q3. https://depmap.org (Broad Institute, 2026).

TODO before relying on this: open the
[All Data Downloads page](https://depmap.org/portal/data_page/?tab=allData) and
copy the exact per-dataset citation strings and the release's figshare DOI from
the citation dropdown, then pin them here. An attempt to read those pages
automatically was refused by a bot check, so the DOI is deliberately not stated
rather than guessed. The 26Q3 release integrates 150 next-generation models
described in Neiswiender, Maffa, Brenan et al.; cite that paper as well if the
analysis relies on those cell lines.

## Changes made to the material

The data is not redistributed here. The code in this repository reads the
released files and changes them by: filtering expression profiles to the
default entry per cell line, removing inferred common essential genes from the
target matrix, renaming `SYMBOL (entrez)` columns to bare gene symbols,
subsetting to cell lines present in several files, and computing summary
statistics and model predictions from them.

## Disclaimers, retained as CC BY 4.0 requires

The Broad Institute states that the DepMap data was generated for research
purposes and is not intended for clinical use.

Nothing in this repository is clinical guidance. All predictions here are
unvalidated computational output and have not been tested experimentally.

The Broad Institute and DepMap have neither reviewed nor endorsed this work,
and this project is not carried out with them.
