---
title: "Orfeo ToolBox 10 adds NISAR and Pléiades Neo support after a 20-month gap"
slug: "orfeo-toolbox-10-nisar-pleiades-neo"
date: 2026-12-09T18:35:00-04:00
categories: ["opensource"]
summary: "The open-source satellite image processing toolbox released version 10.0.0 on 3 December, its first stable release since March 2025. It reads two more kinds of satellite data and two more compression formats. The breaking changes fall on developers, not on people who run it from QGIS."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/otb-10-nisar-summary.jpg"
imageFit: "contain"   # chart image: show whole, do not crop
imageAlt: "Summary of Orfeo ToolBox 10.0.0 with the project logo and a NISAR radar image of Mount Desert Island, Maine: support for NISAR and Pléiades Neo data, LERC and ZSTD compression, breaking changes for developers in C++20, ITK 5 and CMake files, above a timeline from OTB 9.1.1 in March 2025 to OTB 10.0.0 in December 2026"
imageCaption: "The changes listed in the Orfeo ToolBox 10.0.0 release announcement, and the time since the previous release. The radar image is one of the first from NISAR, a satellite whose data OTB can now read."
imageCredit: "Chart: ParkGeo. Sources: OTB release announcements (OSGeo, OTB forum). Image: NASA/JPL-Caltech. Logo: Orfeo ToolBox"
socialImage: "/images/social/orfeo-toolbox-10-nisar-pleiades-neo.jpg"
socialText:
  - "Orfeo ToolBox 10 adds NISAR and Pléiades Neo support after a 20-month gap."
  - "The open-source satellite image processing toolbox released version 10.0.0 on 3 December 2026, its first stable release since March 2025. It reads NISAR and Pléiades Neo data and handles LERC and ZSTD compression. The breaking changes fall on developers, not on people who run it from QGIS."
socialCredit: "Sources: OTB release announcements (OSGeo, OTB forum). Image: NASA/JPL-Caltech. Logo: Orfeo ToolBox."
socialTags: "#OrfeoToolBox #OTB #NISAR #PleiadesNeo #remotesensing #opensource #QGIS #OSGeo #FOSS4G #SAR #protectedareas #conservationtech"
---

Orfeo ToolBox, the open-source software for processing satellite images, released version 10.0.0 on 3 December. It is the project's first stable release since version 9.1.1 on 25 March 2025, more than 20 months earlier. The announcement does not say why the interval was so long.

The new version reads data from two more sources, NISAR and Pléiades Neo, and handles two more compression formats. Its breaking changes are in how the software is built, which matters to developers more than to people who use it for mapping.

For protected area offices, that makes this a release to note and test, not one that forces a change.

## What Orfeo ToolBox is

Orfeo ToolBox, usually shortened to OTB, was started by the French space agency CNES and is a project of the OSGeo foundation. It is free to use under the Apache 2.0 licence.

The project describes it as a toolbox for high resolution optical, multispectral and radar images. Its applications range from ortho-rectification and pansharpening to classification and radar processing.

It has no window of its own. OTB dropped its graphical programs, Monteverdi and Mapla, in version 9.0, and the project now names QGIS as its official tool for viewing results. The applications run from QGIS through a plugin, from Python, or from the command line.

## What is new in version 10

The release announcement lists four additions that users will notice.

- **NISAR data.** NISAR is the radar satellite built by NASA and the Indian space agency ISRO, launched in July 2025. It carries a long-wavelength radar, which passes through leaves and cloud better than the shorter wavelength of Sentinel-1. The image at the top of this article is one of its first, taken on 21 August 2025 over Mount Desert Island in Maine, the home of Acadia National Park. Forest shows as green, bare ground and buildings as magenta.
- **Pléiades Neo data.** The announcement calls it PNEO. Pléiades Neo is a commercial constellation of very high resolution optical satellites operated by Airbus.
- **LERC compression.** A format for storing raster data in less space.
- **ZSTD compression.** A fast, lossless compression method now common in GeoTIFF files.

The announcement gives one line for each of these and does not say how far the support goes, for example which NISAR product levels can be read. The full list of changes is in the release notes in the project's repository.

{{< related "posts/nisar-validated-l-band-radar-byeonsanbando" >}}

## What breaks, and for whom

The announcement describes version 10 as a major release with "many breaking changes". It names three.

- The code now uses the C++20 standard.
- OTB moves to version 5 of ITK, the image processing library underneath it.
- The CMake build files have changed in a way that affects remote modules, the add-ons that other teams build on top of OTB.

For the third point the project says a guide is "to come". Teams that maintain a remote module, or that build OTB from source, should wait for that guide before moving.

None of the three changes how an application is called. A person who runs a classification from QGIS should see the same tool with the same inputs. ParkGeo has not tested this, and the practical check is described below.

## How to get it

Ready-made packages are on the [OTB website](https://www.orfeo-toolbox.org/) for Windows (64 bit), Ubuntu and Red Hat Linux. There is no macOS package.

Docker images are published for Python 3.10 and Python 3.12:

```
docker pull orfeotoolbox/otb:10.0.0
```

The [CookBook for version 10](https://www.orfeo-toolbox.org/CookBook-10.0/) covers installation, including how to install only some of the packages, and how to use OTB from QGIS.

A release candidate was published on 18 September, so the final version follows about 11 weeks of public testing.

## What park offices should do

- **If you use OTB through QGIS, there is no deadline.** Version 9.1.1 keeps working. Try version 10 on one computer first, run one routine job such as a pansharpening or a classification on a copy of your data, and compare the result.
- **If you plan to work with NISAR, start here.** Long-wavelength radar is suited to forest structure and flooded vegetation, two things that Sentinel-1 sees less well under a canopy. Version 10 is the first OTB release to list NISAR support.
- **If you buy Pléiades Neo scenes, check your workflow.** Offices that order very high resolution imagery for boundary or infrastructure mapping can now test whether OTB 10 handles it directly.
- **If storage is tight, look at the compression options.** LERC and ZSTD can make large rasters smaller, which helps on field laptops and slow connections. Confirm that the other software you use can open the compressed files before converting an archive.
- **If you maintain your own OTB module, wait for the migration guide.**

*Disclosure: the author is a charter member of OSGeo, the foundation of which Orfeo ToolBox is a project. This article is based on the project's published announcements. ParkGeo has not yet tested OTB 10.0.0 itself.*

## Sources

- OSGeo (3 December 2026). [OTB version 10.0.0 is out](https://www.osgeo.org/foundation-news/otb-version-10-0-0-is-out/), also posted to [OSGeo Announce](https://discourse.osgeo.org/t/osgeo-announce-we-are-pleased-to-announce-that-otb-version-10-0-0-is-out/156265).
- Orfeo ToolBox forum (18 September 2026). [Release 10.0.0-rc1](https://forum.orfeo-toolbox.org/t/release-10-0-0-rc1/3446).
- Orfeo ToolBox. [Project website and downloads](https://www.orfeo-toolbox.org/), read on 9 December 2026.
- Orfeo ToolBox. [CookBook for version 10.0](https://www.orfeo-toolbox.org/CookBook-10.0/).
- NASA (25 September 2025). [NASA-ISRO satellite sends first radar images of Earth's surface](https://www.nasa.gov/news-release/nasa-isro-satellite-sends-first-radar-images-of-earths-surface/). Image: [PIA26616](https://www.jpl.nasa.gov/images/pia26616-nasa-isro-radar-satellite-captures-first-image-of-mount-desert-island/), NASA/JPL-Caltech.
- Zenodo (3 December 2026). [Orfeo ToolBox 10.0.0, source archive](https://zenodo.org/records/24787805).
- OSGeo (25 March 2025). [OTB 9.1.1 is out](https://osgeo.org/foundation-news/otb-9-1-1-is-out).
- Tables and code behind the chart: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/otb-10-2026-12)
