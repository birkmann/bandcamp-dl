#!/usr/bin/env python3
"""
Batch download script for bandcamp-dl
Reads txt files from 'txt' folder and downloads all links using bandcamp-dl
"""

import os
import subprocess
import glob
from pathlib import Path


def create_folders():
    """Create txt and download folders if they don't exist"""
    Path("txt").mkdir(exist_ok=True)
    Path("download").mkdir(exist_ok=True)
    print("✓ Folders created/verified: txt/ and download/")


def get_txt_files():
    """Get all txt files from txt folder in descending name order"""
    txt_files = glob.glob("txt/*.txt")
    txt_files.sort(reverse=True)
    return txt_files


def find_bandcamp_dl():
    """Find the bandcamp-dl executable"""
    # Try common locations
    common_paths = [
        "/var/data/python/bin/bandcamp-dl",
        os.path.expanduser("~/.local/bin/bandcamp-dl"),
        "bandcamp-dl"  # Try PATH as fallback
    ]

    for path in common_paths:
        if os.path.exists(path):
            return path

    return "bandcamp-dl"


def download_from_file(txt_file):
    """Download all links from a txt file"""
    # Get the filename without path and extension
    filename = Path(txt_file).stem

    # Create output folder for this txt file
    output_folder = Path("download") / filename
    output_folder.mkdir(exist_ok=True)

    print(f"\n{'='*60}")
    print(f"Processing: {txt_file}")
    print(f"Output folder: {output_folder}")
    print(f"{'='*60}")

    # Read URLs from txt file
    with open(txt_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]

    if not urls:
        print(f"⚠ No URLs found in {txt_file}")
        return

    print(f"Found {len(urls)} URL(s) to download\n")

    # Find bandcamp-dl executable
    bandcamp_dl_path = find_bandcamp_dl()

    # Download each URL
    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}] Downloading: {url}")

        # Build bandcamp-dl command
        # Note: --embed-art is removed to prevent the 'album_art' AttributeError
        template = "%{track} - %{title}"

        cmd = [
            bandcamp_dl_path,
            url,
            "--base-dir", str(output_folder),
            "--template", template
        ]

        try:
            # subprocess.run is used to execute the command
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(result.stdout)
            print(f"✓ Successfully downloaded from {url}")
        except subprocess.CalledProcessError as e:
            print(f"✗ Error downloading {url}")
            print(f"Error output: {e.stderr}")
        except FileNotFoundError:
            print("✗ Error: bandcamp-dl is not installed or not in PATH")
            print("Install it with: pip3 install bandcamp-downloader")
            return


def main():
    """Main function"""
    print("Bandcamp Batch Downloader (Fixed Version)")
    print("="*60)

    # Create necessary folders
    create_folders()

    # Get txt files
    txt_files = get_txt_files()

    if not txt_files:
        print("\n⚠ No txt files found in txt/ folder")
        print("Please add txt files with Bandcamp URLs (one per line)")
        return

    print(f"\nFound {len(txt_files)} txt file(s) to process:")
    for txt_file in txt_files:
        print(f"  - {txt_file}")

    # Process each txt file
    for txt_file in txt_files:
        download_from_file(txt_file)

    print("\n" + "="*60)
    print("✓ Batch download complete!")
    print("="*60)


if __name__ == "__main__":
    main()