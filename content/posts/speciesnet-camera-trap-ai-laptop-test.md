---
title: "Google's free camera trap AI runs on an ordinary laptop, and one country code can change its answers"
slug: "speciesnet-camera-trap-ai-laptop-test"
date: 2026-12-06T13:55:00-04:00
categories: ["fieldtech"]
summary: "ParkGeo installed SpeciesNet with one command and ran it on 12 test photos in under a minute without a GPU. The more useful lesson was how the model retreats to a broader answer when it is unsure, or when told the photo comes from a country where the species does not live."
author: "Byeong-Hyeok Yu"
image: "/images/2026/12/speciesnet-country-code-hero.jpg"
imageFit: "contain"   # figure with labels: show whole, do not crop
imageAlt: "The same camera trap photo of two Thomson's gazelles and a zebra shown twice: labelled by species without a country code, and labelled only as bovidae family and equidae family with the country code for South Korea"
imageCaption: "SpeciesNet's labels for one photo from the Serengeti, without a country code and with the code for South Korea, where neither species lives."
imageCredit: "Figure: ParkGeo. Photo: Snapshot Serengeti, from the SpeciesNet test images (CDLA-Permissive-1.0)"
socialImage: "/images/social/speciesnet-camera-trap-ai-laptop-test.jpg"
socialText:
  - "One country code changes what Google's wildlife AI will name."
  - "ParkGeo ran SpeciesNet, Google's free camera trap model, on an ordinary laptop: 12 test photos in 53 seconds, no GPU. With no country given, it named a Thomson's gazelle and a plains zebra. Told the same photo came from South Korea, it dropped both species and answered \"bovidae family\" and \"equidae family\"."
  - "The country code works as a filter: it removes species that do not live there. It protects against lookalikes from another continent, and it also erases correct answers if the code is wrong."
socialCredit: "Photo: Snapshot Serengeti (CDLA-Permissive-1.0)"
socialTags: "#cameratrap #cameratrapping #wildlifemonitoring #conservationtech #protectedareas #nationalparks #SpeciesNet #MegaDetector #AIforconservation #opensource #wildlifeconservation #biodiversity"
---

SpeciesNet, the model Google released to identify animals in camera trap photos, can be installed with one command and run on an ordinary laptop with no graphics card.

ParkGeo tried it on 12 test photos. The run took 53 seconds, and every photo came back with the expected answer.

The speed is not the main finding. What a park team needs to understand before relying on the model is how it behaves when it is unsure, and what happens when it is told where a photo was taken.

## A model that has been in use since 2019

Camera traps are easy to set up and slow to process. A few cameras left out for months return tens of thousands of photos, many of them empty, and someone has to go through them one by one.

SpeciesNet was built to shorten that step. It has run inside Wildlife Insights, Google's camera trap data platform, since 2019. On 3 March 2025 Google published it on GitHub under the Apache 2.0 licence, so it can be used outside the platform.

Google says the model was trained on 65 million images and sorts animals into about 2,500 categories, which include species and broader groups such as a family or an order.

It works in three steps. A detector, MegaDetector, finds animals, people and vehicles and draws a box around each. A classifier names what is in each box. A final set of rules decides which answer to keep.

## One command to install, one to run

We ran the test on a laptop with Windows 11, an Intel Core Ultra 5 225H processor and 16 GB of memory. The photos were the 12 test images in the project's own repository: elephants, gazelles, a bear, cattle, a dog, an ocelot, people, a vehicle and three empty frames.

```
pip install speciesnet
python -m speciesnet.scripts.run_model --folders test_images --predictions_json out.json
```

Installation took a little over three minutes. On the first run the model files, about 214 MB, were downloaded automatically from Kaggle in roughly ten seconds, with no sign-in requested.

The first run took 87 seconds including the download. The next two took 53 seconds each, or about 3.7 seconds per photo on the progress bar. The laptop's integrated graphics were not used.

Scaled up, that is roughly 23,000 photos a day, close to the 30,000 a day Google gives for a typical laptop. Twelve photos are too few to measure speed properly, so treat the figure as a rough guide.

A second run in a separate Linux environment returned identical results: the same 34 boxes, with the same positions, scores and labels to four decimal places.

## When it is unsure, it gives a broader answer

The output is a JSON file with one entry per box, not per photo. Each box carries the classifier's raw answers and a final answer, with a note on how the final answer was reached.

![Camera trap photo of a herd of elephants with six boxes: five labelled african elephant and one, half hidden in the bush, labelled animal](/images/2026/12/speciesnet-elephants-fallback.jpg "SpeciesNet's output for a herd of elephants. Boxes with a detector score below 0.5 are not drawn. *(Figure: ParkGeo. Photo: Snapshot Serengeti, from the SpeciesNet test images, CDLA-Permissive-1.0)*")

In a photo of an elephant herd, five boxes were labelled African elephant. A sixth, around an elephant half hidden in the bush, was labelled only "animal".

The output shows why. For that box the classifier's best guesses were an empty frame (0.41) and an agile wallaby (0.17). Neither was strong enough, so the final answer fell back to what the detector was sure of: there is an animal here.

This is by design. The model can answer at the level of species, genus, family, order or class, and it moves up until it is confident. A label such as "bovidae family" is not a failure. It is a correct answer that is less specific, and it still tells a reviewer where to look.

## The country code works as a filter

SpeciesNet accepts a three-letter country code for where the photos were taken. It then removes species that its reference list says do not occur in that country. The project calls this geofencing.

To see it at work, we ran the same 12 photos three ways: with no country code, with the real country of each photo, and with the code for South Korea on all of them.

| In the photo | No country code | Real country | South Korea (KOR) |
|---|---|---|---|
| African elephant | african elephant | african elephant | mammal |
| Thomson's gazelle | thomson's gazelle | thomson's gazelle | bovidae family |
| Plains zebra | plains zebra | plains zebra | equidae family |
| American black bear | american black bear | american black bear | bear family |
| Ocelot | ocelot | not set | cat family |
| Cattle, dog, human, vehicle | unchanged | unchanged | unchanged |

Three things stand out.

**A wrong country removes the species name.** The answer does not turn into a different species. It moves up to a level that is still true. The output records the path, for example `classifier+geofence+rollup_to_family`.

**How far it moves depends on local relatives.** The black bear stopped at the bear family because another bear, the Asiatic black bear, is on the list for South Korea. The elephant went all the way up to "mammal" because nothing in the elephant family or its order is on the list.

**The right country changed nothing here.** With the real country code, every answer was the same as with no code. The classifier had already picked the right species with scores above 0.9, so the filter had nothing to do. Its value should show on harder photos, where the classifier might otherwise choose a lookalike from another continent.

The filter cuts both ways. A mistyped code erases correct answers. And if a species lives in a country but is missing from the list, as with a newly arrived invasive species, the model will recognise it and still report only the family. The raw answers stay in the output, and the `--nogeofence` option turns the filter off for comparison.

## Twelve test photos are not an accuracy test

All 12 photos came back as expected, but that says little about accuracy. They are the project's own test images, drawn from public collections such as Snapshot Serengeti that were very likely part of the training data.

Google reports that the model finds 99.4% of photos that contain an animal, answers at species level for 83% of them, and is right in 94.5% of those species-level answers.

Independent results vary more. A study in the north-eastern United States (Clarfeld et al., 2025) measured 90% accuracy, seven points below a model trained on local photos, and noted that some of its test photos may have overlapped with SpeciesNet's training data.

A preprint posted in November 2026 (Fergus, 2026), not yet peer reviewed, tested public datasets from Kenya, Namibia and Malawi. The model named the exact species in 53.0% of cases overall and 34.2% in Malawi. About a third of its answers were correct but broader than species. It found that an animal was present 97.7% of the time.

The pattern is consistent: the model is reliable at separating animals from empty frames almost anywhere, and its species labels are strongest where its training photos came from.

## What park managers can do with it

- **Clear the empty frames first.** Sorting photos into empty, animal, person and vehicle is where the model is most dependable, and it is often the largest share of the work.
- **Use it as a first pass.** Agencies that Google cites, such as Idaho's fish and game department, use the labels before human review, not in place of it.
- **Test on your own photos.** Label a few hundred photos from your own sites by hand and compare before trusting species labels.
- **Keep the broader answers.** A "cat family" label narrows the search for a reviewer. Discarding everything that is not a species throws away correct information.
- **Set the country code with care,** and check the raw answers for species you know are present but never appear.

For teams that do not use the command line, [AddaxAI](https://addaxdatascience.com/addaxai/), a free and open source desktop program, runs the same model from a window. Wildlife Insights offers it as a cloud service, free for individuals and for public data.

## Sources

- Google. [SpeciesNet repository (google/cameratrapai)](https://github.com/google/cameratrapai), including the test images and geofence data. Model files: [Kaggle](https://www.kaggle.com/models/google/speciesnet).
- Google Research (6 March 2026). [Where wild things roam: Identifying wildlife with SpeciesNet](https://research.google/blog/where-wild-things-roam-identifying-wildlife-with-speciesnet/).
- Gadot, T., Istrate, Ș., Kim, H., Morris, D., Beery, S., Birch, T., & Ahumada, J. (2024). To crop or not to crop: Comparing whole-image and cropped classification on a large dataset of camera trap images. IET Computer Vision, 18(8), 1193-1208. [doi.org/10.1049/cvi2.12318](https://doi.org/10.1049/cvi2.12318)
- Clarfeld, L. A., Gieder, K. D., Fuller, A., Miao, Z., Sirén, A. P. K., et al. (2025). DeepFaune New England: A species classification model for trail camera images in northeastern North America. Ecology and Evolution, 15(11), e72174. [doi.org/10.1002/ece3.72174](https://doi.org/10.1002/ece3.72174)
- Fergus, P. (2026). From hosted service to field-owned infrastructure: Open, self-hosted real-time camera-trap alerting with regional open-weight models. Preprint, [arXiv:2611.18751](https://arxiv.org/abs/2611.18751).
- Background and step-by-step run (in Korean): [foss4g.tistory.com/2154](https://foss4g.tistory.com/2154), [foss4g.tistory.com/2155](https://foss4g.tistory.com/2155)
- Output files and code for the figures: [github.com/osgeokr/parkgeo](https://github.com/osgeokr/parkgeo/tree/main/analysis/speciesnet-2026-12)
