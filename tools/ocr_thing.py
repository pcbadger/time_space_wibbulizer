import argparse
import csv
import re
import shutil
import subprocess
import tempfile
import zipfile
from pathlib import Path

import rarfile

ANNUAL_NAME = re.compile(r"Doctor Who Annual (\d{4})\.(cbr|cbz)", re.IGNORECASE)
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}


def page_sort_key(name):
    return [
        (1, int(part)) if part.isdigit() else (0, part.casefold())
        for part in re.split(r"(\d+)", name)
    ]


def ocr_annual(path, destination, page_log):
    archive_type = rarfile.RarFile if path.suffix.lower() == ".cbr" else zipfile.ZipFile
    page_count = 0
    failures = 0

    with archive_type(path) as archive, tempfile.TemporaryDirectory() as temporary:
        images = sorted(
            (
                entry for entry in archive.infolist()
                if Path(entry.filename).suffix.lower() in IMAGE_TYPES
                and not any(
                    part.startswith(".") or part == "__MACOSX"
                    for part in Path(entry.filename).parts
                )
            ),
            key=lambda entry: page_sort_key(entry.filename),
        )
        if not images:
            raise ValueError("No supported page images in archive")

        with destination.open("w", encoding="utf-8") as output:
            for page_count, entry in enumerate(images, start=1):
                image = Path(temporary) / ("page" + Path(entry.filename).suffix.lower())
                text = ""
                try:
                    # Copy one image to a path we control, regardless of its archive name.
                    with archive.open(entry) as source, image.open("wb") as target:
                        shutil.copyfileobj(source, target)
                    result = subprocess.run(
                        ["tesseract", str(image), "stdout", "-l", "eng", "--psm", "11"],
                        capture_output=True,
                        encoding="utf-8",
                        errors="replace",
                        timeout=180,
                    )
                    if result.returncode:
                        raise RuntimeError(result.stderr.strip() or "Tesseract failed")
                    text = result.stdout.strip()
                    status = "ok" if text else "no_text_detected"
                    detail = ""
                except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired,
                        rarfile.Error, zipfile.BadZipFile) as error:
                    status = "ocr_failed"
                    detail = " ".join(str(error).split())
                    failures += 1

                output.write(f"\n=== Scan page {page_count:03d} | {entry.filename} ===\n\n")
                output.write((text or f"[{status}]") + "\n")
                page_log.writerow([path.name, page_count, entry.filename, status, detail])
    return page_count, failures


def main():
    parser = argparse.ArgumentParser(description="OCR Doctor Who annuals into a text ZIP")
    parser.add_argument("annuals", type=Path, help="Folder containing the CBR and CBZ files")
    parser.add_argument("--output", type=Path, default=Path("doctor-who-annuals-ocr.zip"))
    args = parser.parse_args()

    if not args.annuals.is_dir():
        parser.error("The input must be a folder")
    if not shutil.which("tesseract"):
        parser.error("Install Tesseract OCR and add it to PATH")

    annuals = sorted(
        path for path in args.annuals.iterdir()
        if path.is_file() and ANNUAL_NAME.fullmatch(path.name)
    )
    if not annuals:
        parser.error("No Doctor Who Annual YYYY.cbr or .cbz files found")
    if args.output.exists():
        parser.error(f"Output already exists: {args.output}")

    files_to_zip = []
    with tempfile.TemporaryDirectory() as temporary:
        folder = Path(temporary)
        inventory = folder / "annuals.csv"
        pages = folder / "pages.csv"
        with inventory.open("w", encoding="utf-8", newline="") as inv_file, \
                pages.open("w", encoding="utf-8", newline="") as pages_file:
            inv = csv.writer(inv_file)
            page_log = csv.writer(pages_file)
            inv.writerow(["archive", "year_from_filename", "text_file", "scan_pages",
                          "ocr_failures", "status", "detail"])
            page_log.writerow(["archive", "scan_page", "image_filename", "status", "detail"])

            for path in annuals:
                year = ANNUAL_NAME.fullmatch(path.name).group(1)
                destination = folder / f"{path.name}.txt"
                print(f"OCR: {path.name}", flush=True)
                try:
                    count, failures = ocr_annual(path, destination, page_log)
                except (OSError, ValueError, RuntimeError, rarfile.Error,
                        zipfile.BadZipFile) as error:
                    inv.writerow([path.name, year, "", "", "", "archive_failed", str(error)])
                    continue
                files_to_zip.append(destination)
                status = "partial" if failures else "processed"
                inv.writerow([path.name, year, destination.name, count, failures, status, ""])

        args.output.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(args.output, "x", compression=zipfile.ZIP_DEFLATED) as bundle:
            for path in [inventory, pages, *files_to_zip]:
                bundle.write(path, path.name)
    print(f"Wrote {args.output} ({len(files_to_zip)}/{len(annuals)} annuals extracted)")
    return 0 if files_to_zip else 1


if __name__ == "__main__":
    raise SystemExit(main())