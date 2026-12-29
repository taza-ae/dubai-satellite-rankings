# Sources and attribution

**Source: Taza (https://taza.ae), dubai-from-space and dubai-night-lights.** Land and night rankings, tables and graphic by [Taza Research](https://taza.ae/research/satellite/green-and-bright/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Indicate any changes. Program code is licensed under [MIT](LICENSE).

Landsat imagery courtesy of the U.S. Geological Survey. VIIRS Nighttime Lights V2 by Earth Observation Group, Colorado School of Mines, via WorldPop and OpenLandMap. The land mask comes from WorldPop. Region selection used geoBoundaries and © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. No boundary geometry is included.

## Pinned inputs

* [Taza, dubai-from-space v1.0.3](https://doi.org/10.5281/zenodo.25601561), [source commit](https://github.com/taza-ae/dubai-from-space/tree/9ffb5812b3eb086680a4c7961601af6eb6b03f72), [licence](src/land/LICENSE.md). The `src/land` directory contains copies of the two grid CSV files from `data/grid/` and the original method and licence. Vegetation readings for 2022 to 2024 use Landsat 8 and 9. The underlying USGS imagery is in the public domain.
* [Taza, dubai-night-lights v1.1.1](https://doi.org/10.5281/zenodo.25604605), [source commit](https://github.com/taza-ae/dubai-night-lights/tree/07d2b2999b0aa4444827d6234b26b02a77fcb8fa), [licence](src/night/LICENSE.md). The `src/night` directory contains the two grid CSV files from `data/grid/`, the method, data dictionary, sources and licence. [EOG VIIRS VNL](https://doi.org/10.3390/rs13050922), [WorldPop](https://doi.org/10.5258/SOTON/WP00772) and [OpenLandMap](https://doi.org/10.5281/zenodo.17294744) are credited in the [source list](src/night/SOURCES.md).
* The main comparison uses Landsat and VIIRS. The source packages also credit GHSL GHS-BUILT-S R2023A © European Union, European Commission Joint Research Centre, and harmonised night lights by Li, Zhou, Zhao and Zhao. The supplementary building classifications and harmonised series play no part in these rankings.
* The [Dubai Satellite Atlas](https://doi.org/10.5281/zenodo.25679186) is the earlier Taza comparison by cumulative share. Its published 2024 counts were verified independently from the original gridded values. The listed DOIs identify upstream records.

Taza created the underlying grids by masking, sampling and aggregating satellite observations. This study selects the shared dates, joins and filters the two source grids, computes ranks and their intersections, tests alternative methods and renders the maps. The files in `src` are unmodified, with their digests in [INPUTS.sha256](INPUTS.sha256). Original documentation may refer to additional files in the respective parent repositories.

Upstream providers do not endorse this analysis. The Taza name and mark identify the source. Reuse of the study does not imply endorsement.
