# Situ-Fashion16k_dataset_Oe_v1
This repository provides **Situ-Fashion16k**, a multimodal dataset comprising 16,402 triplets of natural-language situation descriptions, outfit descriptions, and corresponding images of people wearing the outfits. The dataset is designed to support research on situation-aware outfit generation, including both textual and visual outfit generation.

This dataset was constructed as part of an academic research project on Fashion Information Access Technologies and is presented in the following paper accepted at IEEE BigComp 2027:

Situ-Fashion: A Multimodal Situation-to-Fashion Dataset for Contextual Outfit Generation

## Overview
Situ-Fashion16k is a multimodal dataset that associates real-world wearing situations with outfit descriptions and corresponding images of people wearing the outfits. Unlike conventional fashion datasets primarily consisting of product images or fashion snapshots, Situ-Fashion16k captures diverse wearing situations based on observable activities and surrounding environments.

The dataset was constructed using images collected from three publicly available image datasets: MS COCO, Open Images v7, and Flickr30k. Images containing a single full-body person were extracted using an object detector and a Vision-Language Model (VLM). Situation and outfit attributes were then automatically annotated and converted into natural-language descriptions.

Each sample consists of three main components:

- Situation Description: A natural-language description of a wearing situation, including season, weather, indoor/outdoor setting, time of day, location, activity, and visually inferred wearer attributes.

- Outfit Description: A natural-language description of an outfit, including fashion item categories, colors, patterns, visual characteristics, and wearing styles.

- Reference Image: An image of a person wearing the described outfit in the corresponding situation.

Situ-Fashion16k supports two benchmark tasks for situation-aware outfit generation:

- **Situation-to-Outfit Description Generation**
- **Situation-to-Outfit Image Generation**

The dataset is distributed as metadata files in JSONL format and scripts for downloading the corresponding images from their original sources. The original images are not redistributed through this repository.

## Getting Started


## Maintainer
Yuma Oe
Shoji Laboratory, Shizuoka University
Web: [https://kodhrt.github.io/](https://kodhrt.github.io/)

## Citation
```
@inproceedings{Oe2027Situ-Fashion,
  title={Situ-Fashion: A Multimodal Situation-to-Fashion Dataset for Contextual Outfit Generation},
  author={Yuma Oe, Yuro Kanada, Katsumi Tanaka, Yoshiyuki Shoji},
  booktitle={Proceedings of the 2027 IEEE International Conference on Big Data and Smart Computing (IEEE BigComp 2027)},
  year={2026},
  note={To appear}
}
```
