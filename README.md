Norway's hunters shot about 50,000 red deer in the 2025–26 season, almost twice as many as the 27,000 moose. In the mid-1980s it was the other way round: about 25,000 moose and 10,000 red deer. This dataset counts the moose, red deer and wild reindeer shot in Norway each season, for moose since 1889, with figures by county, age and sex.

Updated annually, in spring, with reindeer added in December (see Upkeep). The newest season is 2025–26 for moose and red deer, and autumn 2026 for reindeer.

## What stands out

- **Red deer hunting has taken off.** In the mid-1920s hunters took under 200 a year. Red deer passed moose around 2009 and have stayed ahead ever since. (They were also ahead for two seasons around 1921, when hardly any moose were shot.) The record is 54,000, in 2024–25.
- **Moose peaked in 1999–2000.** Hunters shot 39,000 that season. The number has since fallen by a third. The 26,000 of 2023–24 were the fewest since 1988–89.
- **Moose hunting has shifted north.** In the south, from Agder to Østfold, it has fallen by two-thirds since 1999–2000. In Nordland, Troms and Finnmark it has more than doubled, and since 2022–23 more moose have been shot there than in the south. In between, Innlandet and Trøndelag, where half of all moose are shot, are down 23%.
- **Half the red deer come from one county.** Vestland, the fjord country around Bergen, had 24,000 in 2025–26.
- **More of the animals are calves.** Calves were 39% of the moose shot in 2025–26, up from 30% in 1986–87. For red deer the share went from 18% to 32%.
- **Fewer wild reindeer are shot.** Hunters took almost 10,000 in 1998 and 4,000 in 2026. The fewest since these figures start in 1986 were 3,300, in 2024.

## Data

- `data/national.csv`: animals shot by species and season for the whole country. Start here.
- `data/by-county.csv`: moose and red deer by county, back to the start.
- `data/by-age-sex.csv`: calves, yearlings and older animals, male and female, since 1986. It has no totals, so you can add up the rows.

A season runs from 1 April to 31 March; `start_year` is the year it began. Counties were merged in 2018 and 2020, and some split again in 2024. To compare over time, add up by `area`, which puts each county in the larger one it belonged to in 2020–2023. Small border changes are not allowed for.

## Caveats

- **These are animals shot, not animals alive.** Local quotas decide how many may be shot, so the counts are only a rough guide to the size of the herds.
- **Before 1952 the count was wider.** It included animals known to have been killed illegally or in accidents. Statistics Norway says its figures are comparable back to 1952.
- **Two seasons were counted differently.** For 2007–08 and 2008–09, Statistics Norway says, the figures cover only hunting areas managed by the municipality, and municipalities that don't manage hunting are missing. Red deer led moose by only 66 in 2008–09, so the exact season they pulled ahead is uncertain. In 2009–10 they led by 1,700.
- **The newest moose and red deer figures are preliminary.** Final figures are meant to follow about ten weeks after the March release, but for 2025–26 they had not appeared by December 2026. The `status` column marks them.
- **A few county figures don't fit.** For moose in 1974–75, Statistics Norway's table repeats the next season's county figures, so they are left blank here. In 1895–96 and 1896–97 the counties don't add up to the country. For red deer in 2010–11 the age and sex figures come to 73 more than the national total.
- **Roe deer are not included.** Their numbers were estimated from a sample of hunters until 1993, and the detailed table stops in 2022–23. Statistics Norway has them [separately](https://www.ssb.no/en/statbank/table/11183).

## Source and licence

Source: Statistics Norway (SSB), tables [06036](https://www.ssb.no/en/statbank/table/06036) and [03432](https://www.ssb.no/en/statbank/table/03432) for moose, [06037](https://www.ssb.no/en/statbank/table/06037) and [03434](https://www.ssb.no/en/statbank/table/03434) for red deer, and [08528](https://www.ssb.no/en/statbank/table/08528) for wild reindeer, downloaded on 23 December 2026. Tables 03432 and 03434 also have every municipality. The files as downloaded are in [`archive/`](https://github.com/datasets/norway-moose-red-deer-hunting/tree/main/archive).

Licence: CC BY 4.0. Statistics Norway's [licence page](https://www.ssb.no/en/diverse/lisens) says: "We use the licence Creative Commons Attribution 4.0 International (CC BY 4.0)". It asks to be credited as Statistics Norway, SSB or Statistisk sentralbyå. DataHub grouped the counties into areas; Statistics Norway does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/norway-moose-red-deer-hunting/blob/main/.github/workflows/update.yml) checks Statistics Norway's tables in March, June and December. The 2026–27 moose and red deer figures are due on 22 March 2027. The build stops if codes or counties change, a season is missing, or parts stop adding up to totals. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
