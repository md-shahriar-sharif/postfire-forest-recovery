# Greenness, forest type and photosynthesis after wildfire

Hemes et al. (2023) consider a burned forest recovered once its photosynthesis matches that of similar unburned land. Their method estimates photosynthesis from satellite greenness, and it was not designed to show which plants grew back. This pilot study builds on their work and asks: when a burned forest looks green again, what has really recovered?

## What this study adds

1. **A check on the comparison.** I measured how different the burned and unburned forests already were before nine California fires, and tested whether correcting for that changes the recovery year. In most fires it moved by 0 to 3 years.
2. **Forest type, not only greenness.** For the same nine fires, I measured how much of the land that was green again was still mapped as conifer. Most of it was, but in Rainbow about half was not, and in Cottonwood about a third.
3. **A test against flux towers.** At a New Mexico forest that burned in 2013, I compared Landsat greenness with tower photosynthesis (GPP), using data from before the fire and a nearby unburned forest. In 2022 to 2025, greenness was at 117% of its prefire level and photosynthesis at 53%. A second site in Arizona is included as supporting evidence.

Earlier studies have raised similar concerns. Celebrezze et al. (2024) showed that fast spectral recovery does not always mean forest recovery, Bhoot et al. (2026) mapped conifer loss after fire in California, and Fan et al. (2026) found that satellites overestimate photosynthesis recovery. What I add is a look at all three questions together, on a small set of sites, with methods close to Hemes et al.

This is a pilot study. The sites are few and hand-picked, so the results show what can happen, not how often it happens.

## What I found

**1. The correction usually moved recovery by 0 to 3 years.**

![The Fountain fire from space in 1991, 1993, 2001 and 2009, and the greenness gap of the nine fires over time](figures/nine_fires_satellite.png)

*Top: Landsat images of the Fountain fire. Bottom: greenness gap between burned and unburned forest, as 3-year averages. The gray band is the range of all nine fires.*

![Greenness gap of the nine fires in each year since the fire](figures/recovery_heatmap.png)

*Each box is one year. Brown is less green than unburned forest, green is greener, and the black box marks the recovery year after the correction.*

| Fire | Gap before fire | Recovery year, uncorrected | Corrected |
|---|---|---|---|
| Fountain (1992) | −4% | 17 | 17 |
| Rainbow (1992) | about 0% | 22 | 23 |
| Cottonwood (1994) | −5% | 10 | 9 |
| Pendola (1999) | +10% | 8 | 10 |
| Sugar (1999) | −1% | not by 2024 | 20 |
| Star (2001) | +4% | 9 | 12 |
| Darby (2001) | −2% | 14 | 13 |
| Blue (2001) | +9% | 6 | 7 |
| Canoe (2003) | −7% | not by 2024 | not by 2024 |

Gaps are rounded, relative to unburned forest. Sugar is the exception, but I don't trust that jump: its line sits close to zero for years, so a tiny shift changes the answer. The curves with and without the correction are in [this figure](figures/nine_fires.png).

**2. Green again mostly meant conifer, but not everywhere.**

![Burned forest compared with its unburned control: share that is green again, and share mapped as conifer](figures/today.png)

In seven of the nine fires, the burned forest was about as green as its control, or greener. Rainbow was a little behind and Canoe was clearly behind.

Green did not always mean conifer. In Rainbow, about half of the land that was green again was not mapped as conifer. In Cottonwood it was about a third.

![Map of each fire today, showing where the burned forest is green again and where it is mapped as conifer](figures/map_nine_fires.png)

*Each map has its own scale. White areas inside the black fire perimeter are not part of the analysis. A close-up of the Star fire, before the fire and today, is in [this figure](figures/map_star.png).*

AlphaEarth, my second check, pointed the same way in Rainbow and Cottonwood. I only use it for those two fires and Canoe. In the other six fires it recognized just 68 to 74% of unburned conifer, so I ignore it there. Rainbow and Cottonwood are borderline: each scored 79% on one of the two tests, and my cutoff was about 80%.

**3. At a tower site in New Mexico, greenness came back within two years. Photosynthesis mostly hasn't, 12 years later.**

A 2013 fire killed every tree around one of two towers in the Valles Caldera area. Both were running before the fire, so I could remove the difference the two forests already had.

![Greenness and photosynthesis of the burned forest, as percent of the prefire level](figures/valles.png)

| Burned forest, % of prefire level | 2014 | 2015 to 2021 | 2022 to 2025 |
|---|---|---|---|
| Greenness | 81% | 117% | 117% |
| Photosynthesis (tower GPP) | 50% | 68% | 53% |

The result held for 2015 to 2021 when I used one satellite for all years, stricter data quality, or no unburned site. Within 1 km of the tower instead of 250 m, greenness was 103%, still well above GPP. Single years are noisy: before the fire, GPP already ranged from 86 to 141%. The one high year after the fire, 2021, came from a poor year at the unburned site, not a recovery at the burned one. Greenness also dropped to 85% in 2020 and rose again in 2021. I have not looked into why.

My guess is that new grass, shrubs or young trees look brighter from above than the old conifers did, while photosynthesizing less. I haven't checked what grew back.

![The burned area before the fire, one year after, and six to eight years after](figures/valles_map_change.png)

The percentages on this map are for the burned tower alone and use my own haze correction, so they differ a little from the table. [This map](figures/valles_map_fire.png) shows where the fire burned.

**An older fire gave a similar answer, with a warning.** Near Flagstaff, Arizona, 9 to 14 years after a severe fire, tower GPP was 57% below unburned pine and greenness 46% below. But there is no prefire data there, and bare soil could explain the difference. At a third tower, in thinned pine, greenness was 21% lower while GPP was 5% higher, so greenness can miss in both directions ([figure](figures/flagstaff.png)).

## How it works

- **Burned:** land that was conifer the year before the fire and burned only once since 1984.
- **Control:** conifer within 20 km that didn't burn and wasn't logged or disturbed, matched on latitude, elevation, precipitation and temperature.
- **Correction:** subtract the average burned minus control gap from the years before the fire.
- **Recovered:** for three years in a row, the gap is no lower than its normal year-to-year variation before the fire.
- **Green again:** 2021 to 2023 greenness is at least 90% of what I'd expect without a fire.

For the towers:

- **GPP:** monthly tower estimates from AmeriFlux, leaving out months with too little good data (under 50% in New Mexico, 70% in Arizona).
- **Greenness:** clear, snow-free Landsat images within 250 m of each tower.
- **Percent of prefire level (New Mexico):** divide each site by its own average for the same months before the fire, then divide burned by unburned.
- **Months used:** May to October in New Mexico, April to October in Arizona, to avoid snow.

## Limitations

- I picked the nine fires by hand, so they don't represent all of California.
- Greenness is not GPP.
- "Burned" means inside the mapped fire perimeter. I did not use burn severity, so some pixels may have burned lightly or not at all.
- Even unburned forest passes the "green again" test only 73 to 88% of the time.
- Fountain was largely replanted and Star partly. I haven't confirmed the others.
- "Not mapped as conifer" could mean shrubs, or young conifers that the map missed. I haven't checked aerial photos yet.
- The vegetation map and AlphaEarth both use Landsat, so they aren't fully independent.
- The tower results come from two burned sites, so they are case studies. In New Mexico the unburned forest is a different type (ponderosa pine) and about 500 m lower. It is also close to the edge of the fire: about 20% of the land within 250 m of it shows a weak burn signal, though none within 100 m. Without that site, the conclusion holds: for 2015 to 2021, greenness was 121% of its prefire level and GPP 56%.
- Tower GPP is estimated from CO₂ exchange, not measured directly. Many summer months at the burned New Mexico tower are partly filled in.
- The paper also adjusts NIRv for sunlight and temperature. I didn't, so this tests raw greenness, not the paper's GPP.
- The main New Mexico result uses the official Landsat product. The extra checks, the maps and the main Arizona numbers use images I corrected for haze with a simple formula. In New Mexico the two versions were within 5 points every year. In Arizona, burned forest greenness was 49% below unburned with the official product and 46% with mine, and thinned forest was 21% below in both.
- I did no formal statistical test, so I describe differences by size and by whether they held up under other choices.

## Files

- `wildfire_pilot.ipynb`: the code for questions 1 and 2
- `valles_caldera_towers.ipynb`: the code for question 3, New Mexico
- `flagstaff_towers.ipynb`: the same for Arizona
- `tower_data.py`: how the tables in `data/` were made, except `valles_nirv_official.csv`, which comes from the last cell of the New Mexico notebook
- `valles_maps.py`: the two New Mexico maps
- `data/`: tower GPP and Landsat greenness, the New Mexico greenness maps (`valles_maps_nirv.npz`) and the Fountain satellite images (`fountain_satellite.npz`)
- `figures/`: the graphs and maps
- `results/today.csv`: the numbers behind question 2, in percent
- `results/summary.csv`: gaps and recovery years for question 1
- `results/*_yearly.csv`: yearly greenness for each fire

The two tower notebooks need only the files in `data/`. To run `wildfire_pilot.ipynb`, use Google Colab with your own Earth Engine project. Upload the vegetation maps as `evt_1991`, `evt_1993`, `evt_1998`, `evt_2000`, `evt_2002` and `evt_2022`, and the fire perimeters within 30 km of the nine fires as `fires_near`.

## Data

- Paper: [Hemes et al. 2023](https://doi.org/10.1073/pnas.2201954120)
- Vegetation maps: [Bhoot et al. 2026](https://doi.org/10.1029/2025JG009105), files on [Zenodo](https://zenodo.org/records/14919626)
- Fire perimeters: [CAL FIRE FRAP](https://frap.fire.ca.gov/mapping/gis-data/)
- From Earth Engine: Landsat (including the main New Mexico result), LCMS, PRISM, SRTM and AlphaEarth embeddings
- Related study: [Celebrezze et al. 2024](https://doi.org/10.1186/s42408-024-00288-6) found that a fast spectral recovery does not necessarily mean the forest has recovered.
- Related study: [Fan et al. 2026](https://doi.org/10.1016/j.agrformet.2025.110963) found that satellites can miss GPP loss after fire. They already used US-Vcm, comparing before and after. I added an unburned site and 30 m Landsat.
- New Mexico towers (CC-BY-4.0), by Marcy Litvak, AmeriFlux FLUXNET-1F, version v1.3_r1: [US-Vcm Valles Caldera Mixed Conifer](https://doi.org/10.17190/AMF/2229391), [US-Vcp Valles Caldera Ponderosa Pine](https://doi.org/10.17190/AMF/2229392)
- Arizona towers (CC-BY-4.0), by Sabina Dore and Thomas Kolb, AmeriFlux FLUXNET-1F, version v1.3_r1: [US-Fwf Flagstaff - Wildfire](https://doi.org/10.17190/AMF/2469452), [US-Fuf Flagstaff - Unmanaged Forest](https://doi.org/10.17190/AMF/2007174), [US-Fmf Flagstaff - Managed Forest](https://doi.org/10.17190/AMF/2007173)
- Landsat for the other tower numbers and the New Mexico maps: Google's public Landsat bucket (Collection 1)
- Fountain satellite images: Google's public Landsat bucket (Collection 1)
- Elevation on the fire map: AWS Terrain Tiles

## Acknowledgments
FLUXNET data products were produced and harmonized by eddy covariance regional networks and data processing centers, including AmeriFlux, ChinaFlux, European Fluxes Database, ICOS, JapanFlux, KoFlux, OzFlux, SAEON, and TERN. These products also include a modified version of ERA5 hourly data provided by the Copernicus Climate Change Service. Funding for the AmeriFlux data service was provided by the U.S. Department of Energy Office of Science.


