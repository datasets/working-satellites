SpaceX has more working satellites than the rest of the world put together: 11,200 against 6,300. This dataset lists every satellite still working, 17,500 of them, with its owner, country, purpose, launch date and height.

## What stands out

- **Almost all of them are new.** More than nine in ten were launched since 2020, and 4,100 in 2026 alone.
- **Three in four are American.** China comes next with 1,600, about a seventh of SpaceX's fleet.
- **Thirty-two are zombies.** Nobody uses them, but they still send a signal. The oldest was launched in 1964.
- **The oldest one still in use came back from the dead.** Radio amateurs launched AMSAT-OSCAR-7 in 1974. Its battery failed in 1981, and it was [heard again in 2002](https://en.wikipedia.org/wiki/AMSAT-OSCAR_7).
- **SpaceX built two in three of them.** That includes 270 of the US spy agency's 346.
- **Two are driving around Mars:** Curiosity and Perseverance. Both Voyagers are on the list too, still working after 49 years.

## Data

- `data/satellites.csv`: one row per satellite, zombies included.
- `data/owners.csv` and `data/countries.csv`: working satellites by owner and by the owner's country, without the zombies.
- `data/history.csv`: the totals each week, from December 2026.

## Caveats

- **Whether a satellite still works is sometimes a guess,** the catalogue's author says, above all for ones that never move.
- **Heights are from early in each satellite's life.** Many have moved since.
- **Dead satellites and debris are left out,** apart from the zombies.

## Source and licence

Data from [GCAT](https://planet4589.org/space/gcat/) (J. McDowell, planet4589.org/space/gcat), the General Catalog of Artificial Space Objects, updated 26 December 2026. Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We turned its codes into plain names and added the counts.

See also [space junk](https://datahub.io/core/space-junk), [orbital launches](https://datahub.io/core/orbital-launches) and [exoplanets](https://datahub.io/core/exoplanets).

## Upkeep

Updated weekly by a job that reads the catalogue every Monday. Figures quoted here and in the chart text are for 26 December 2026.
