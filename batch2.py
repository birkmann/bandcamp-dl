#!/usr/bin/env python3
import os
import subprocess
import glob
import sys
from pathlib import Path

def create_folders():
    Path("txt").mkdir(exist_ok=True)
    Path("download").mkdir(exist_ok=True)
    print("✓ Folders created/verified: txt/ and download/")

def get_txt_files():
    txt_files = glob.glob("txt/*.txt")
    txt_files.sort(reverse=True)
    return txt_files

def find_bandcamp_dl():
    local_path = os.path.expanduser("~/.local/bin/bandcamp-dl")
    if os.path.exists(local_path):
        return local_path
    return "bandcamp-dl"

def download_from_file(txt_file):
    filename = Path(txt_file).stem
    output_folder = Path("download") / filename
    output_folder.mkdir(exist_ok=True)

    print(f"\n{'='*60}")
    print(f"Processing: {txt_file}")
    print(f"{'='*60}")

    with open(txt_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]

    if not urls:
        return

    bandcamp_dl_path = find_bandcamp_dl()

    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}] Downloading: {url}")
        
        cmd = [
            bandcamp_dl_path,
            "--base-dir", str(output_folder),
            "--template", "%{track} - %{title}",
            url
        ]

        try:
            # input="yes\n" automatically sends 'yes' to any prompt that appears
            # text=True is required to send the input as a string
            subprocess.run(cmd, input="yes\n", text=True, check=True)
            print(f"✓ Successfully downloaded: {url}")
        except subprocess.CalledProcessError:
            print(f"✗ Error: bandcamp-dl failed on {url}")
        except KeyboardInterrupt:
            print("\n\n[!] User interrupted. Stopping batch...")
            raise

def main():
    try:
        print("Bandcamp Batch Downloader (Force-Yes Version)")
        print("="*60)
        create_folders()
        txt_files = get_txt_files()
        if not txt_files:
            print("\n⚠ No txt files found in txt/ folder.")
            return
        for txt_file in txt_files:
            download_from_file(txt_file)
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()