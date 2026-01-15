#!/usr/bin/env python3
import os
import subprocess
import glob
import sys
import shutil
from pathlib import Path

def create_folders():
    Path("txt").mkdir(exist_ok=True)
    # Staging area for isolated downloads
    Path("download").mkdir(exist_ok=True)
    # The flat folder where you want your collection
    Path("final_collection").mkdir(exist_ok=True)
    print("✓ Folders verified: txt/, download/, and final_collection/")

def find_bandcamp_dl():
    local_path = os.path.expanduser("~/.local/bin/bandcamp-dl")
    if os.path.exists(local_path):
        return local_path
    return "bandcamp-dl"

def download_from_file(txt_file):
    filename = Path(txt_file).stem
    temp_batch_folder = Path("download") / filename
    temp_batch_folder.mkdir(exist_ok=True)

    with open(txt_file, 'r') as f:
        urls = [line.strip() for line in f if line.strip() and not line.strip().startswith('#')]

    if not urls:
        return

    bandcamp_dl_path = find_bandcamp_dl()
    final_dir = Path("final_collection")

    for idx, url in enumerate(urls, 1):
        album_temp_dir = temp_batch_folder / f"album_{idx}"
        album_temp_dir.mkdir(exist_ok=True)
        
        print(f"\n[{idx}/{len(urls)}] Processing: {url}")
        
        # Base command with specific template to prevent filename collisions in flat folder
        # -y or --no-confirm handles the 'yes' prompts
        base_cmd = [
            bandcamp_dl_path,
            "-y",
            "--base-dir", str(album_temp_dir),
            "--template", "%{artist} - %{album} - %{track} - %{title}",
            url
        ]

        try:
            # ATTEMPT 1: Download with ART EMBEDDING (-r)
            print("... attempting to download with embedded art")
            subprocess.run(base_cmd + ["-r"], input="yes\n", text=True, check=True)
            print("✓ Downloaded with embedded art.")
        except subprocess.CalledProcessError:
            # FALLBACK: Download WITHOUT art if embedding crashes the tool
            print("⚠ Embedding crashed. Retrying without art to save the tracks...")
            try:
                subprocess.run(base_cmd, input="yes\n", text=True, check=True)
                print("✓ Downloaded tracks (no art).")
            except subprocess.CalledProcessError:
                print(f"✗ Fatal error: Could not download {url}")
                continue
        except KeyboardInterrupt:
            raise

        # MOVE LOGIC: Only move AUDIO files to avoid cover.jpg collisions
        audio_exts = ('.mp3', '.flac', '.wav', '.m4a', '.aiff', '.ogg')
        found_files = 0
        for file_path in album_temp_dir.rglob("*"):
            if file_path.is_file() and file_path.suffix.lower() in audio_exts:
                dest_path = final_dir / file_path.name
                shutil.move(str(file_path), str(dest_path))
                found_files += 1
        
        # Cleanup temporary folder (removes the clashing cover.jpg files)
        shutil.rmtree(album_temp_dir)
        print(f"✓ Moved {found_files} audio files to 'final_collection' and cleaned up.")

def main():
    try:
        print("Bandcamp Batch Downloader (Correct Cover Logic)")
        print("="*60)
        create_folders()
        txt_files = glob.glob("txt/*.txt")
        txt_files.sort(reverse=True)
        
        if not txt_files:
            print("\n⚠ No txt files found in txt/ folder.")
            return

        for txt_file in txt_files:
            download_from_file(txt_file)

        print("\n" + "="*60)
        print("✓ All done! Check 'final_collection' for your files.")
        print("="*60)

    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)

if __name__ == "__main__":
    main()