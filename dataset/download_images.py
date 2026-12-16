#!/usr/bin/env python3
"""Download the images referenced by the Situ-Fashion JSONL files."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


DATASET_DIR_NAME = "Situ-Fashion"
SPLITS = ("train", "test", "validation")
JSONL_NAME = "situ-fashion-{split}.jsonl"
OPEN_IMAGES_URL = (
    "https://open-images-dataset.s3.amazonaws.com/{source_split}/{filename}"
)
COCO_URL = (
    "https://s3.amazonaws.com/images.cocodataset.org/"
    "{source_split}2017/{filename}"
)
FLICKR30K_ARCHIVE_URL = (
    "https://huggingface.co/datasets/TPagent/Flickr30k/resolve/main/"
    "flickr30k-images.zip?download=true"
)
FLICKR30K_ARCHIVE_NAME = "flickr30k-images.zip"
USER_AGENT = "Situ-Fashion-downloader/1.0"


@dataclass(frozen=True)
class ImageItem:
    output_split: str
    dataset: str
    source_split: str
    filename: str

    @property
    def source_key(self) -> tuple[str, str, str]:
        return self.dataset, self.source_split, self.filename


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Download images referenced by the Situ-Fashion JSONL files into "
            "./Situ-Fashion/{train,test,validation}."
        )
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=8,
        help="Number of concurrent image downloads (default: 8).",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=5,
        help="Maximum attempts per network download (default: 5).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=60.0,
        help="Network timeout in seconds (default: 60).",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Download images again even when a non-empty destination exists.",
    )
    parser.add_argument(
        "--flickr30k-archive",
        type=Path,
        help=(
            "Use a local Flickr30k image ZIP obtained from the official dataset "
            "instead of downloading the public mirror archive."
        ),
    )
    parser.add_argument(
        "--keep-flickr30k-archive",
        action="store_true",
        help="Keep a Flickr30k archive downloaded by this script after extraction.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate inputs and show the plan without downloading images.",
    )
    return parser.parse_args()


def read_manifest(script_dir: Path) -> list[ImageItem]:
    items: list[ImageItem] = []
    destination_names: set[tuple[str, str]] = set()

    for output_split in SPLITS:
        jsonl_path = script_dir / JSONL_NAME.format(split=output_split)
        if not jsonl_path.is_file():
            raise FileNotFoundError(f"Required JSONL file not found: {jsonl_path}")

        with jsonl_path.open(encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                try:
                    row = json.loads(line)
                    dataset = row["dataset"]
                    source_split = row["subset"]
                    filename = Path(row["img_path"]).name
                except (json.JSONDecodeError, KeyError, TypeError) as exc:
                    raise ValueError(
                        f"Invalid record at {jsonl_path}:{line_number}: {exc}"
                    ) from exc

                if not filename or filename in {".", ".."}:
                    raise ValueError(
                        f"Invalid img_path at {jsonl_path}:{line_number}"
                    )

                destination_key = (output_split, filename)
                if destination_key in destination_names:
                    raise ValueError(
                        f"Duplicate destination filename in {output_split}: {filename}"
                    )
                destination_names.add(destination_key)
                items.append(
                    ImageItem(output_split, dataset, source_split, filename)
                )

    return items


def image_url(item: ImageItem) -> str:
    if item.dataset == "OpenImagev7":
        if item.source_split not in {"train", "test", "validation"}:
            raise ValueError(f"Unsupported Open Images split: {item.source_split}")
        return OPEN_IMAGES_URL.format(
            source_split=item.source_split, filename=item.filename
        )

    if item.dataset == "MSCOCO":
        coco_split = "val" if item.source_split == "validation" else item.source_split
        if coco_split not in {"train", "test", "val"}:
            raise ValueError(f"Unsupported MS COCO split: {item.source_split}")
        return COCO_URL.format(source_split=coco_split, filename=item.filename)

    raise ValueError(f"No individual download URL for dataset: {item.dataset}")


def request(url: str, *, start: int = 0) -> urllib.request.Request:
    headers = {"User-Agent": USER_AGENT}
    if start:
        headers["Range"] = f"bytes={start}-"
    return urllib.request.Request(url, headers=headers)


def download_file(
    url: str,
    destination: Path,
    *,
    retries: int,
    timeout: float,
    overwrite: bool = False,
) -> str:
    if destination.is_file() and destination.stat().st_size > 0 and not overwrite:
        return "skipped"

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    if overwrite:
        partial.unlink(missing_ok=True)

    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            offset = partial.stat().st_size if partial.exists() else 0
            with urllib.request.urlopen(
                request(url, start=offset), timeout=timeout
            ) as response:
                resume = offset > 0 and getattr(response, "status", None) == 206
                mode = "ab" if resume else "wb"
                with partial.open(mode) as output:
                    shutil.copyfileobj(response, output, length=1024 * 1024)

            if not partial.is_file() or partial.stat().st_size == 0:
                raise OSError("server returned an empty file")
            os.replace(partial, destination)
            return "downloaded"
        except (OSError, urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < retries:
                time.sleep(min(2 ** (attempt - 1), 30))

    raise RuntimeError(f"failed after {retries} attempts: {last_error}")


def download_individual_images(
    items: list[ImageItem],
    output_root: Path,
    *,
    workers: int,
    retries: int,
    timeout: float,
    overwrite: bool,
) -> tuple[Counter[str], list[str]]:
    counts: Counter[str] = Counter()
    failures: list[str] = []

    def download_one(item: ImageItem) -> tuple[str, str]:
        destination = output_root / item.output_split / item.filename
        result = download_file(
            image_url(item),
            destination,
            retries=retries,
            timeout=timeout,
            overwrite=overwrite,
        )
        return result, f"{item.dataset}/{item.source_split}/{item.filename}"

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        future_to_item = {executor.submit(download_one, item): item for item in items}
        total = len(future_to_item)
        finished = 0
        for future in concurrent.futures.as_completed(future_to_item):
            item = future_to_item[future]
            finished += 1
            try:
                result, _ = future.result()
                counts[result] += 1
            except Exception as exc:  # Continue so all failures can be reported.
                failures.append(
                    f"{item.dataset}/{item.source_split}/{item.filename}: {exc}"
                )
                counts["failed"] += 1

            if finished % 100 == 0 or finished == total:
                print(
                    f"Direct downloads: {finished}/{total} "
                    f"(downloaded={counts['downloaded']}, "
                    f"skipped={counts['skipped']}, failed={counts['failed']})",
                    flush=True,
                )

    return counts, failures


def ensure_flickr30k_archive(
    requested_archive: Path | None,
    output_root: Path,
    *,
    retries: int,
    timeout: float,
) -> tuple[Path, bool]:
    if requested_archive is not None:
        archive = requested_archive.expanduser().resolve()
        if not archive.is_file():
            raise FileNotFoundError(f"Flickr30k archive not found: {archive}")
        return archive, False

    archive = output_root / ".downloads" / FLICKR30K_ARCHIVE_NAME
    print(
        "Downloading the Flickr30k image archive (about 4.4 GB) from the "
        "public mirror. This download is resumable.",
        flush=True,
    )
    download_file(
        FLICKR30K_ARCHIVE_URL,
        archive,
        retries=retries,
        timeout=max(timeout, 300.0),
    )
    return archive, True


def extract_flickr30k_images(
    archive: Path,
    items: list[ImageItem],
    output_root: Path,
    *,
    overwrite: bool,
) -> Counter[str]:
    counts: Counter[str] = Counter()
    wanted = {item.filename: item for item in items}

    with zipfile.ZipFile(archive) as bundle:
        members: dict[str, zipfile.ZipInfo] = {}
        for info in bundle.infolist():
            basename = Path(info.filename).name
            if basename in wanted:
                if basename in members:
                    raise ValueError(f"Duplicate filename in Flickr30k ZIP: {basename}")
                members[basename] = info

        missing = sorted(set(wanted) - set(members))
        if missing:
            preview = ", ".join(missing[:10])
            raise ValueError(
                f"Flickr30k ZIP is missing {len(missing)} required images: {preview}"
            )

        for index, item in enumerate(items, start=1):
            destination = output_root / item.output_split / item.filename
            if destination.is_file() and destination.stat().st_size > 0 and not overwrite:
                counts["skipped"] += 1
            else:
                partial = destination.with_name(destination.name + ".part")
                with bundle.open(members[item.filename]) as source, partial.open("wb") as out:
                    shutil.copyfileobj(source, out, length=1024 * 1024)
                if partial.stat().st_size == 0:
                    partial.unlink(missing_ok=True)
                    raise OSError(f"Empty image in Flickr30k ZIP: {item.filename}")
                os.replace(partial, destination)
                counts["extracted"] += 1

            if index % 100 == 0 or index == len(items):
                print(
                    f"Flickr30k extraction: {index}/{len(items)} "
                    f"(extracted={counts['extracted']}, skipped={counts['skipped']})",
                    flush=True,
                )

    return counts


def main() -> int:
    args = parse_args()
    if args.workers < 1 or args.retries < 1 or args.timeout <= 0:
        print("--workers and --retries must be >= 1; --timeout must be > 0", file=sys.stderr)
        return 2

    script_dir = Path(__file__).resolve().parent
    output_root = Path.cwd() / DATASET_DIR_NAME

    try:
        items = read_manifest(script_dir)
        # Validate every source before creating output directories or downloading.
        for item in items:
            if item.dataset != "flickr30k":
                image_url(item)
            elif item.source_split != "all":
                raise ValueError(f"Unsupported Flickr30k split: {item.source_split}")
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    by_dataset = Counter(item.dataset for item in items)
    by_split = Counter(item.output_split for item in items)
    print(f"Output directory: {output_root}")
    print(
        "Manifest: "
        + ", ".join(f"{split}={by_split[split]}" for split in SPLITS)
        + f" (total={len(items)})"
    )
    print("Sources: " + ", ".join(f"{key}={value}" for key, value in sorted(by_dataset.items())))

    if args.dry_run:
        print("Dry run complete; no directories or images were created.")
        return 0

    for split in SPLITS:
        (output_root / split).mkdir(parents=True, exist_ok=True)

    direct_items = [item for item in items if item.dataset != "flickr30k"]
    flickr_items = [item for item in items if item.dataset == "flickr30k"]

    _, failures = download_individual_images(
        direct_items,
        output_root,
        workers=args.workers,
        retries=args.retries,
        timeout=args.timeout,
        overwrite=args.overwrite,
    )

    downloaded_archive = False
    archive: Path | None = None
    try:
        archive, downloaded_archive = ensure_flickr30k_archive(
            args.flickr30k_archive,
            output_root,
            retries=args.retries,
            timeout=args.timeout,
        )
        extract_flickr30k_images(
            archive,
            flickr_items,
            output_root,
            overwrite=args.overwrite,
        )
    except (FileNotFoundError, OSError, RuntimeError, ValueError, zipfile.BadZipFile) as exc:
        failures.append(f"Flickr30k archive: {exc}")

    if (
        downloaded_archive
        and archive is not None
        and not failures
        and not args.keep_flickr30k_archive
    ):
        archive.unlink(missing_ok=True)
        try:
            archive.parent.rmdir()
        except OSError:
            pass

    if failures:
        print(f"\nCompleted with {len(failures)} failure(s):", file=sys.stderr)
        for failure in failures[:50]:
            print(f"- {failure}", file=sys.stderr)
        if len(failures) > 50:
            print(f"- ... and {len(failures) - 50} more", file=sys.stderr)
        print("Run the same command again to retry incomplete downloads.", file=sys.stderr)
        return 1

    print(f"\nSitu-Fashion images are ready under: {output_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
