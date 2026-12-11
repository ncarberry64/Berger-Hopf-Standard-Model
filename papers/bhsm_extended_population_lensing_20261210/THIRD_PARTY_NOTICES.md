# Third-party notices and source attribution

LICENSE.md and ACADEMIC_USE.md apply to the author's materials according to their terms. They do not replace third-party licenses or claim ownership of third-party data. The unchanged research archive retains source citations, transformations, immutable source URLs and hashes.

## GAVO Chroma ML observations

The archived optical replay uses a previously prepared delay-aligned B/D subset and covariance derived from the GAVO Chroma ML light-curve service. Credit **Christian Sorgenfrei, Robert W. Schmidt, Joachim Wambsganss, and GAVO**. Source data are licensed under **Creative Commons Attribution 4.0 International (CC BY 4.0)**.

- Source and rights: https://dc.g-vo.org/mlcolour/q/web/info
- License: https://creativecommons.org/licenses/by/4.0/
- Associated HE 0435 study: https://doi.org/10.1051/0004-6361/202555933
- Transformation provenance: S1 `bhsm_population_prediction_20261208/observation_design/inputs/INPUT_MANIFEST.json` and `sources/SOURCES.md`.

The packaged arrays are processed scientific inputs, not an unmodified copy of every original observation. Preserve attribution and identify further changes when reusing them.

## Samana and published JWST quantities

S3 includes numerical quantities and provenance derived from published Survey III/IV material and Daniel Gilman's Samana author release, pinned to commit `762e4e66b99a8f934c9f7ef1c2d46151850e3dbf`. The archive records upstream files in `observations/samana_download_manifest.json` and extracted inputs in `observations/empirical_inputs.json`. Full upstream code/notebook snapshots are not included.

- Pinned repository: https://github.com/dangilman/samana/tree/762e4e66b99a8f934c9f7ef1c2d46151850e3dbf
- Upstream license: https://raw.githubusercontent.com/dangilman/samana/762e4e66b99a8f934c9f7ef1c2d46151850e3dbf/LICENSE
- Survey III: https://doi.org/10.1103/53tj-sjlg
- Survey IV: https://doi.org/10.1103/k2m5-kf6p

Samana's pinned software license is reproduced for attribution to any extracted or adapted covered material. It is not a blanket license for this release or separately published articles.

> MIT License
>
> Copyright (c) 2023, Daniel Gilman
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## Other references and tools

Full third-party research papers are not redistributed in the supporting archive. Bibliographic metadata, cited scientific values, URLs and hashes remain attributed to their originating authors and services. Bundled PDF figures and reports are BHSM-generated artifacts. The custom numeric citation style identifies itself as `carberry-numeric-manuscript`.

Python, NumPy, SciPy, Matplotlib, Pandoc, python-docx, lxml and other external tools retain their own licenses. Installed distributions are not bundled here; archived environment and requirements records identify versions used. No license for a dependency or cited paper should be inferred from the author's limited academic-use permission.
