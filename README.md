Japan's Lake Suwa failed to freeze in 11 of the 20 winters from 2000-01 to 2019-20. In the 250 years before 1700 it is known to have failed three times. This dataset has the day the ice came, the day it went and the days of ice for about 870 lake and river sites across the northern hemisphere, winter by winter.

## What stands out

- **All 43 of the longest, most complete records show a shorter ice season.** Each covers 100 years or more and runs to 2000 or later. The typical site lost 17 days of ice between its first 30 winters and its last 30. Most are in Finland (27) and the United States (11).
- **The Torne river's ice went two weeks earlier.** On the river between Sweden and Finland it broke up around 21 May in 1693-1722 and around 6 May in 1984-2013, the last 30 springs on file.
- **Lake Constance has not frozen over since 1962-63** in this record, which runs to 2019-20.

## Data

- `data/freeze-thaw.csv`: one row per site and winter, 37,603 in all.
- `data/water-bodies.csv`: place, size, years covered and overlaps for each of the 868 records.
- `data/lake-suwa-ice-free.csv`, `data/torne-river-breakup.csv`, `data/long-records.csv`: the figures above, calculated by DataHub.

## Caveats

- **Unknown is not ice-free.** Lake Suwa has 15 winters with no reading, nine of them between 1505 and 1515. They are left out of every count here.
- **Lake Suwa's dates for 1682-83 to 1922-23 are unreliable** and flagged. Whether it froze is "very reliable" for 1443 to 2018 (Sharma et al., 2016, as updated in NSIDC's guide). From 1994 the record comes from a shrine alone. The shrine lists 14 winters without a freeze in 1950-93, the main series 8, so part of the recent rise may be the change of source.
- **Before 1963 Lake Constance's list has only the winters it froze.** Don't work out a share from it.
- **Some lakes appear twice.** We removed nothing. `related_to` marks 29 overlapping records: 13 copies under another name or spelling, 12 separate series for the same lake, and 4 under a different name with nearly identical dates. There may be more.
- **Most records stop long ago**, half of them by 1990-91.
- The source doesn't say which calendar the Torne dates before 1753 use. If the old one, the real shift is larger.
- For Russian rivers, `ice_off` is the day the ice started to move.

## Source and licence

Benson, B., Magnuson, J. & Sharma, S. (2000). *Global Lake and River Ice Phenology Database* (G01377, Version 1). Boulder, Colorado USA. National Snow and Ice Data Center. https://doi.org/10.7265/N5W66HP8. Accessed 23 December 2026.

NSIDC names no licence. It calls access "unrestricted" and says: "As a condition of using these data, you must cite the use of this data set." CC BY 4.0 is our label, as the closest standard licence.

See also [Lake Mendota ice cover](https://datahub.io/core/lake-mendota-ice), [Great Lakes ice cover](https://datahub.io/core/great-lakes-ice-cover) and [Alaska river break-up dates](https://datahub.io/core/alaska-river-ice-breakup).

## Upkeep

A frozen snapshot, taken on 23 December 2026. NSIDC's files date from October 2023; their latest winter is 2019-20.
