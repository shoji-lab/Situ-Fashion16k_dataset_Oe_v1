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

## Dataset Statistics
Situ-Fashion16k consists of 16,402 samples collected from three publicly available image datasets. The dataset is divided into training, validation, and test sets at a ratio of 8:1:1.

| Source Dataset | Number of Samples |
|---|---:|
| Open Images v7 | 10,246 |
| MS COCO | 4,606 |
| Flickr30k | 1,550 |
| **Total** | **16,402** |

The figure below illustrates the distributions of situation attributes, wearer attributes, fashion item categories, and item colors, as well as the vocabulary of the generated situation and outfit descriptions.

<p align="center">
  <img src="./figure/dataset_analysis.png" width="100%">
  <br>
  <em>Visualization of dataset statistics and generated descriptions in Situ-Fashion16k.</em>
</p>

Situ-Fashion16k covers a wide variety of wearing situations, including different seasons, weather conditions, locations, and activities, as well as diverse fashion items and outfit compositions. Although the distributions are not uniform, the dataset provides diverse associations between real-world situations and outfits.

Note that the wearer attributes, including gender and age group, are visually inferred by a VLM rather than verified demographic information.

## Dataset Format and Download
Situ-Fashion16k is distributed as JSONL metadata files and a Python script for downloading the corresponding images from their original sources. The original images are not directly included in this repository.

### Dataset Files

The `dataset` directory contains the following files:

```text
dataset/
├── situ-fashion-train.jsonl
├── situ-fashion-test.jsonl
├── situ-fashion-validation.jsonl
└── download_images.py
```

| File | Description |
|---|---|
| `situ-fashion-train.jsonl` | Metadata for the training set |
| `situ-fashion-test.jsonl` | Metadata for the test set |
| `situ-fashion-validation.jsonl` | Metadata for the validation set |
| `download_images.py` | Python script for downloading the corresponding images |

Each JSONL file contains metadata for the corresponding data split, including situation descriptions, outfit descriptions, and image filenames.

### Image Download

To download the images, navigate to the `dataset` directory and execute the following command:

```bash
cd dataset
python download_images.py
```

The script reads the JSONL metadata files and downloads the corresponding images from their original sources.

The script uses only Python standard libraries and does not require additional package installation.

The script supports parallel downloads, automatic retries, and resumable downloads. Existing non-empty image files are skipped by default.

To check the available options, run:

```bash
python download_images.py --help
```

To validate the metadata files without downloading images, run:

```bash
python download_images.py --dry-run
```

### Directory Structure

The script automatically creates a directory named `Situ-Fashion` in the current working directory. The downloaded images are organized into three subdirectories according to their data splits.

After downloading, the directory structure will be as follows:

```text
dataset/
├── situ-fashion-train.jsonl
├── situ-fashion-test.jsonl
├── situ-fashion-validation.jsonl
├── download_images.py
└── Situ-Fashion/
    ├── train/
    │   └── ...
    ├── test/
    │   └── ...
    └── validation/
        └── ...
```

Each subdirectory contains the images corresponding to the records in its respective JSONL file.

## License and Terms of Use

The original metadata and annotations created for Situ-Fashion16k, including situation and outfit descriptions, are released under the [Creative Commons Attribution 4.0 International License (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

The image download script is released under the [MIT License](https://opensource.org/license/mit).

The original images are not redistributed through this repository and remain subject to their respective licenses and terms of use. Users are responsible for complying with the applicable licenses and terms of the original images and source datasets:

- [MS COCO](https://cocodataset.org/#termsofuse)
- [Open Images v7](https://storage.googleapis.com/openimages/web/factsfigures_v7.html#licenses)
- [Flickr30k](https://shannon.cs.illinois.edu/DenotationGraph/)

The licenses applied to the metadata and source code in this repository do not extend to the original images or other third-party materials.

If you use Situ-Fashion16k in your research, please cite our paper and the relevant source datasets.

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
  year={2027},
  note={To appear}
}
```
