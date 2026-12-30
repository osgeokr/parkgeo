---
title: "QGIS 4.4 is out: LTR release date now set for 26 March 2027"
slug: "qgis-4-4-long-term-release-march-2027"
date: 2026-12-06T10:30:00-04:00
lastmod: 2026-12-29T20:10:00-04:00
updateNote: "Updated on 29 December 2026: the release schedule now comes first and includes versions 4.4.1 and 3.44.17."
categories: ["opensource"]
summary: "QGIS 4.4 came out on 20 November 2026 but is not yet the long-term release (LTR). The road map sets that for 26 March 2027. Schedule, changes and what to test."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/qgis-ltr-timeline.png"
imageFit: "contain"   # chart image: show whole, do not crop
imageAlt: "Timeline of QGIS 3.44 and QGIS 4.0 to 4.6 from mid 2025 to mid 2027, with the four target dates announced for the first QGIS 4 long-term release"
imageCaption: "QGIS versions and their support status, with the target dates announced so far for the first QGIS 4 long-term release. Dates after 6 December 2026 are plans."
imageCredit: "Chart: ParkGeo. Sources: QGIS road map, QGIS.org blog and changelogs"
socialImage: "/images/social/qgis-4-4-long-term-release-march-2027.jpg"
socialText:
  - "QGIS 4.4 is out, but QGIS 3 stays the long-term release until March 2027."
  - "The first long-term release of QGIS 4 has moved three times and is now set for 26 March 2027. Until then QGIS 3.44 remains the long-term release, and QGIS 4.4, released on 20 November 2026, is the candidate. For offices that rely on QGIS, the months until then are a window to test, not to switch."
socialCredit: "Sources: QGIS road map, QGIS.org blog and changelogs. Later dates are plans and may change."
socialTags: "#QGIS #QGIS4 #opensource #GIS #FOSS4G #OSGeo #geospatial #mapping #protectedareas #conservationtech #opensourcegis #spatialdata"
---

QGIS 4.4 was released on 20 November 2026, three weeks behind schedule. It is the version meant to become the first long-term release of QGIS 4, but it does not hold that status yet.

Until 26 March 2027, the long-term release remains QGIS 3.44, according to the project's road map. That is the version aimed at users who need stability more than new features.

For protected area offices that depend on the free mapping software, the message is to stay where they are for now and use the time to prepare.

## QGIS release schedule to March 2027

| Date | Latest release | Long-term release |
| :--- | :--- | :--- |
| 20 November 2026 (released) | 4.4.0 | 3.44.16 |
| 18 December 2026 (released) | 4.4.1 | 3.44.17 |
| 15 January 2027 | 4.4.2 | 3.44.18 |
| 12 February 2027 | 4.4.3 | 3.44.19 |
| 26 March 2027 | 4.6.0 | 4.4.4 |

QGIS 3.44 is the last version of the 3.x series. Its final scheduled update, 3.44.19, is due on 12 February. After 26 March it will still run, but no further fixes are planned.

QGIS 4.4 then receives fixes until October 2027. The next long-term release, QGIS 4.8, is due to take its place on 19 November 2027.

These are plans, not promises. The dates have already moved, and the project has said it would rather delay than release with blocking problems.

## The long-term release has moved three times

QGIS publishes a new version every four months. Every third one becomes a long-term release, which receives fixes for about a year and is the one aimed at organisations that cannot change software often.

QGIS 4 is a larger step than usual. It moves the program onto Qt6, a new version of the framework its interface is built on. QGIS 4.0 arrived on 6 March 2026 and QGIS 4.2 on 3 July.

The first long-term release of the new series was originally planned for February 2026. In October 2025 the project moved it to October 2026, still as version 4.2.

On 3 October this year the project's steering committee changed course. Citing unresolved problems in the 4.x builds, it announced that "QGIS 4.2 will no longer be LTR" and named QGIS 4.4 as the candidate instead, with a target of 5 March 2027.

QGIS 4.4 then missed its own date of 30 October. In a blog post on 4 November, the project said developers were clearing regressions left over from the move to Qt6.

The rule they applied was simple. Any problem that appears in QGIS 4.4 but not in QGIS 3 had to be fixed before release. Problems found in both did not hold it up.

The release followed on 20 November. The road map now shows version 4.4.4 entering the long-term slot on 26 March 2027.

## What changes in QGIS 4

The interface looks much the same. The differences that matter to an office are mostly under the surface.

- **Plugins.** Each plugin has to be updated for Qt6. The project says most need only small changes, but some older programming interfaces are no longer guaranteed. A plugin that has not been updated may not work.
- **Settings.** Since version 4.2, QGIS 4 keeps its settings in a separate folder from QGIS 3. It copies the user profile once, the first time it starts. After that the two do not sync. Offices that install QGIS by script need to update those scripts.
- **DB Manager.** The database tool that shipped with QGIS for years is no longer included in 4.4. A notice points users to a community plugin that replaces it.

QGIS 4.4 also adds features of its own. One is useful in the field: a tool that writes map tiles into a single GeoPackage file, which makes it easier to carry a background map on a tablet without a connection. Several terrain and water-flow tools that used to need the separate SAGA program are now built in.

{{< related "posts/orfeo-toolbox-10-nisar-pleiades-neo" >}}

## How to test without risk

The separate settings folder means QGIS 3.44 and QGIS 4.4 can sit on the same computer without overwriting each other's configuration. That makes a trial straightforward.

1. Keep QGIS 3.44 as the working version.
2. Install QGIS 4.4 beside it on one computer, from [qgis.org](https://qgis.org).
3. Make copies of your project files and open the copies in 4.4.
4. Check each plugin you use. The plugin repository shows whether a plugin supports QGIS 4.
5. Print a map layout and run one routine analysis, then compare the results with 3.44.
6. If something that worked in 3.44 fails in 4.4, report it. Under the project's own rule, that is the kind of problem it wants to fix before March.

## What park offices should do

- **Do not switch production work yet.** The project itself does not call 4.4 a long-term release. Training materials, field workflows and shared projects should stay on 3.44 until 4.4.4 arrives.
- **List your plugins now.** Field data tools, connectors and in-house scripts are where an upgrade usually breaks. There is time until late March to find out which ones are ready.
- **Check who uses DB Manager.** Staff who load data into PostGIS or GeoPackage with it will need the community plugin.
- **Plan the change for April or later.** QGIS 3.44 keeps working after its last update, so there is no need to change on the day.
- **Watch the road map.** The date has moved three times. It may move again.

*Disclosure: the author is a charter member of OSGeo, the foundation of which QGIS is a project. This article is based on the project's published announcements. ParkGeo has not yet tested QGIS 4.4 itself.*

## Sources

- QGIS.org. [Road map](https://www.qgis.org/resources/roadmap/), read on 29 December 2026.
- QGIS on GitHub. [Releases 4.4.1 and 3.44.17](https://github.com/qgis/QGIS/releases), 18 December 2026.
- QGIS.org. [Changelog for QGIS 4.4](https://qgis.org/project/visual-changelogs/visualchangelog44/), 20 November 2026.
- QGIS.org blog (4 November 2026). [Where is QGIS 4.4.0?](https://blog.qgis.org/2026/11/04/where-is-qgis-4.4.0/)
- QGIS.org blog (3 October 2026). [Release schedule changes for next QGIS LTR](https://blog.qgis.org/2026/10/03/release-schedule-changes-for-next-qgis-ltr/).
- QGIS.org. [Changelog for QGIS 4.2](https://www.qgis.org/project/visual-changelogs/visualchangelog42/), 3 July 2026.
- QGIS.org blog (7 October 2025). [Update on QGIS 4.0 release schedule and LTR plans](https://blog.qgis.org/2025/10/07/update-on-qgis-4-0-release-schedule-and-ltr-plans/).
- QGIS.org blog (17 April 2025). [QGIS is moving to Qt6 and launching QGIS 4.0](https://blog.qgis.org/2025/04/17/qgis-is-moving-to-qt6-and-launching-qgis-4-0/).
- Schedule tables behind the chart: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/qgis-4-4-2026-12)
