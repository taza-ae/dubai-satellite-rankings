# One extra rank doubles the overlap on two Dubai maps

**Taza Research · Dubai from Orbit · Satellite lab · 2022–2024**

[Explore the map](https://taza.ae/research/satellite/green-and-bright/) · [Download the ranked squares](public/cells.csv) · [All 1,414 comparisons](public/data.csv) · [Vector graphic](public/main.svg) · [Reproduce the study](#reproduce-the-study)

Take the 100 Dubai squares with the most mapped vegetation and the 100 brightest as seen by satellite at night. Just **two** square IDs appear on both lists. Include rank 101 and **four** appear. No reading changed.

[![A map highlights green squares, bright squares and the two squares shared by both top 100s. A table shows how two more squares enter at rank 101.](public/main.png)](https://taza.ae/research/satellite/green-and-bright/)

## The two near misses

One square missed the vegetation cutoff by 0.18 hectares, the area of two Landsat pixels. Another missed the light cutoff by 0.1 nW/cm²/sr. Both margins are small compared with the choices involved in measuring vegetation or night light from space.

| Square | Vegetation, ha | Rank | Radiance, nW/cm²/sr | Rank | First shared rank limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| E328N2791 | 60.03 | 33 | 185.0 | 16 | 33 |
| E314N2776 | 47.61 | 74 | 189.6 | 15 | 74 |
| E327N2789 | 55.80 | 49 | 120.7 | 101 | 101 |
| E329N2791 | 42.75 | 101 | 144.7 | 50 | 101 |

Two squares tie at 42.75 ha, so the vegetation list at rank 101 actually contains **102** squares. The second tied square, E348N2788, ranks 1,296th at night. Keeping it in the vegetation ranking has no effect on the shared count.

The cutoff is a storytelling choice. Each list at 100 covers only about 2.7% of the 3,709 eligible squares. For scale, two independent uniform samples of 100 drawn from that many squares would have an expected intersection of 100 × 100 / 3,709, about 2.7. Geography makes the observed rankings spatially dependent. Treat this arithmetic as context. It cannot test whether trees and artificial light are associated.

## Try three checks

1. Open [the offline map](public/index.html) in a browser. Select each near miss and toggle between 100 and 101. The highlighted position stays fixed while the label changes.
2. Choose individual years. With ties included at rank 100, four squares appear on both lists in 2022, three in 2023 and three in 2024.
3. Change the rule for comparable areas. Using the share of sampled area covered by vegetation retains the two original matches. Requiring all 100 sample points in a square to count as land leaves 3,687 eligible squares and produces four matches at rank 100.

The two signals can come from different parts of a square. No measure here establishes the brightness of a particular park, street lighting, public access, tree cover, sky brightness or any causal link.

## Why the earlier atlas reported 42

The [Dubai Satellite Atlas](https://github.com/taza-ae/dubai-satellite-atlas/tree/e58eb81aab42435c4e7562f1d2ad7334898f9e82) ranked contributions to **half of each total**. That study compared single years from 2014 through 2024 and also tested pooled periods. This lab ranks the readings themselves with **the same rank limit in each list**. Our main period uses medians of three annual observations in every square.

| Test | Grid | Vegetation list | Night list | Shared |
| --- | ---: | ---: | ---: | ---: |
| Atlas, 2024, half the vegetation and half the area-weighted radiance | 5,226 | 236 | 416 | 42 |
| Atlas, 2024, same question on the restricted grid | 3,709 | 223 | 385 | 38 |
| This lab, 2024 only, rank 100 | 3,709 | 100 | 101 | 3 |
| This lab, 2022–24 medians, rank 100 | 3,709 | 100 | 100 | 2 |
| This lab, 2022–24 medians, rank 101 | 3,709 | 102 | 101 | 4 |

The offline [independent check](check.py) reconstructs both Atlas results from the underlying satellite tables. The original comparison is available on [Zenodo](https://doi.org/10.5281/zenodo.25679186).

## Method

The two Taza grids align on 5,226 one-kilometre squares covering the Dubai study region, excluding Hatta. All IDs, centres and coverage estimates match. We keep the 3,709 squares with at least 95 ha of estimated coverage and at least 90% of sample points classified as land. This is a fixed subset. Each row gets one vote.

* **Vegetation** comes from Landsat. Count dry season pixels (May to October) whose median normalised difference vegetation index exceeds 0.20 after excluding water. A 30 m pixel contributes 0.09 ha. A pixel goes to the square containing its centre. A kilometre does not divide evenly by 30 m, so the area sampled can exceed 100 ha. [Input method](src/land/METHOD.md).
* **Night light** is annual mean VIIRS VNL V2.2 radiance seen from space in nW/cm²/sr. The Taza grid samples a 10 × 10 lattice per square, with sea treated as zero. The satellite data have an approximate 500 m pixel size, so nearby points can sample the same pixel. For 2022 and 2023 Taza used WorldPop, and for 2024 OpenLandMap, which stores whole radiance units before aggregation. These are annual composites and the vegetation maps are seasonal. [Input method](src/night/METHOD.md).
* **Rank** is one plus the count of strictly higher values. Each tied value receives the same rank and all ties stay on the list at the cutoff. In the main comparison each square is ranked by the median of its three yearly area readings and separately by the median of its three yearly radiance readings. Calculate the size of the intersection by square ID.
* **Adjacency** uses centre offsets in grid kilometres. Of the 100 highest vegetation squares, 12 either share a square with the light list or touch it along an edge or a corner. The test is the maximum absolute difference in easting or northing of at most 1 km. The two shared squares are included in the 12.

## Data guide

[public/cells.csv](public/cells.csv) has one row per eligible square. The `cell` identifier contains kilometre easting and northing of the southwest corner in UTM zone 40N (EPSG 32640). `lon` and `lat` are grid centres in decimal degrees. `region_ha` is estimated coverage, `land_share` a fraction from 0 through 1. `green_ha_YYYY` and `radiance_YYYY` are annual readings. The unsuffixed values are three-year medians. `green_rank_*` and `light_rank_*` are the ranks in each scenario. Only `all_land` can have blanks, for excluded squares.

[public/data.csv](public/data.csv) has 202 rank limits for each of seven scenarios. The page supports 1 through 200, while the table also includes 371 and 742, approximately 10% and 20% of the original sample. `max_rank` is inclusive. `eligible_cells` gives the comparison population. `green_cells` and `bright_cells` include shared squares. `common_cells`, `green_only` and `bright_only` are mutually exclusive counts. `green_floor` and `radiance_floor_nw_cm2_sr` are the lowest listed values. `green_unit` is hectares unless the scenario uses percentages. The table rounds displayed cutoffs to eight decimals after ranking.

| Scenario | Reading used to rank each square |
| --- | --- |
| median | Median annual vegetation area and median annual radiance |
| 2022, 2023, 2024 | One year for both measures |
| mean | Three-year arithmetic means |
| share | Median mapped vegetation divided by sampled coverage, as a percentage, and median radiance |
| all_land | Medians for squares with 100% land samples |

## Reproduce the study

Python 3.9 or newer with the standard library is enough for the numerical work. Run from the directory with this README.

```sh
python3 -B build.py
python3 -B check.py
```

The build verifies the pinned input hashes and regenerates both CSVs, the offline HTML, structured story metadata and SVG. The checker independently reads the original inputs, uses integer units and exact fractions to recalculate classifications, then tests every published rank and count. It also checks source alignment, figures, hyperlinks to the downloads and feed markers.

For a new PNG and browser tests, install Node.js and Playwright with Chromium. The release was tested using Node.js 26.13.1 and Playwright 1.62.1 with Chrome for Testing 161.0.8219.4. To use an existing Chromium executable set `BROWSER_BIN` to its path. After the dependencies are available, no network connection is needed.

```sh
npm install --no-save playwright@1.62.1
npx playwright install chromium
node render.cjs
node qa.cjs
```

The PNG is 2,400 × 2,030 pixels. Font availability can affect raster bytes. The browser tests compare all 1,400 interactive choices with the CSV and exercise both near misses, click selection and reset at five viewport widths.

## Credit and use

[Original interactive and editorial graphic](https://taza.ae/research/satellite/green-and-bright/) by [Taza Research (taza.ae)](https://taza.ae/). Data, map and text under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit the sources and describe changes. The code is under [MIT](LICENSE). See [source editions, licences and attribution](NOTICE.md).
