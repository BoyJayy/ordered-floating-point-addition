Information bounds and exact indices for ordered floating-point addition
Artem D. Popkov | Version 1.4, manuscript draft | December 3, 2026

en/ and ru/ contain the entire preprint in English and Russian. Each
version includes all proofs, the finite-format index and its merge,
the extension to integer radices, validation, and Appendices A-D.
Section and theorem numbers agree, though pagination differs.

Build a PDF from inside its language directory:
    tectonic main.tex
or run XeLaTeX repeatedly until all cross-references resolve.
The Russian edition needs a Cyrillic font. It selects Times New Roman,
Arial and Courier New when available and otherwise uses Libertinus Serif,
DejaVu Sans and DejaVu Sans Mono. A network connection may be required
for the initial Tectonic package download.

To reproduce Appendices C and D from this directory:
    python3 -B checks/run_checks.py
    python3 -B checks/run_appendix_d.py
Use Python 3.10+ without optimization. The finite certificates in Appendix D
also require clang++ with C++17 on the executable search path.
See checks/README.txt for individual commands and their scope.
The earlier experiments and their original environment are in the
version 1.2.0 research artifact, https://doi.org/10.5281/zenodo.24403356.

The English and Russian vector figures for the new examples are included.
To redraw them, run python3 figure_sources/draw.py with ReportLab installed
and a Latin/Cyrillic font. See the script for the FIGURE_FONT setting.
The TeX build uses the included figure PDFs directly.

The preceding public version is v1.3, https://doi.org/10.5281/zenodo.24560724.

The paper, typesetting sources, figures, documentation and result data
are licensed under CC BY 4.0. Python and C++ code is licensed under MIT.
The license texts are in LICENSES/.
