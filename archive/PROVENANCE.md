# Provenance

Source: Benson, B., Magnuson, J. & Sharma, S. (2000). Global Lake and River Ice Phenology Database (G01377, Version 1). Boulder, Colorado USA. National Snow and Ice Data Center. https://doi.org/10.7265/N5W66HP8. Landing page: https://nsidc.org/data/g01377/versions/1

Retrieved 2026-12-23, one request per file, User-Agent `DataHub (+https://datahub.io)`, certificate checking on. No directory listing, no recursion.

| File | URL | Bytes | Last-Modified | sha256 |
|---|---|---|---|---|
| `liag_freeze_thaw_table.csv` | https://noaadata.apps.nsidc.org/NOAA/G01377/liag_freeze_thaw_table.csv | 3,143,418 | 11 Oct 2023 | `75bfd0fb1ad2f419e3487455c967d243d845cc4c14ef20836888b0869d4dae61` |
| `liag_physical_character_table.csv` | https://noaadata.apps.nsidc.org/NOAA/G01377/liag_physical_character_table.csv | 135,427 | 11 Oct 2023 | `0682de9103f35cb6f94e71ff495a45e2b1e68a1f884a42019916d1eb186b62ee` |

User guide, read but not kept here: https://nsidc.org/sites/default/files/g01377-v001-userguide_1_1.pdf (sha256 `4bba972c7a268f78c5dd7fb52a5884504de0d20ff796c80bb69fe2523b7365f9`).

## robots.txt and why we went ahead

https://noaadata.apps.nsidc.org/robots.txt says, in full: `User-agent: *` / `Disallow: /`.

NSIDC's help page, "How to access and download NOAA@NSIDC data" (https://nsidc.org/data/user-resources/help-center/how-access-and-download-noaansidc-data, read 2026-12-23), says: "NOAA@NSIDC data can be directly downloaded through HTTPS using a browser, wget, or Python and R scripts." For a single file on this host it gives the command `wget -nd --no-check-certificate --reject "index.html*" -np -e robots=off https://noaadata.apps.nsidc.org/NOAA/<path to file>`.

The build first stopped at robots.txt. The run's coordinator then read the help page and cleared these two named files, because it is the owner's own instruction for downloading files from this host by script. That does not cover crawling, so nothing else was requested there. The dataset is frozen and has no scheduled job against that host.

## Terms

- Landing page: "As a condition of using these data, you must cite the use of this data set."
- User guide, section 1.1: "Access to the Global Lake and River Ice Phenology Database data set is unrestricted, but users are encouraged to register for the data."
- Citation policies, https://nsidc.org/about/data-use-and-copyright: "As a condition of use, NSIDC requests that authors include a data citation".

NSIDC names no licence. The database was compiled at the University of Wisconsin-Madison and is kept at NSIDC with NOAA support, so it is not labelled US public domain. `datapackage.json` uses CC-BY-4.0 as the closest standard label (credit required, no other limit stated) and gives the real wording in the licence title, as datahub.io/core/sea-ice-extent does.
