import argparse
import shutil
from collections import Counter
from pathlib import Path

CATEGORIES = { 
    "Audio": {".mp3", ".wav", ".flac", ".m4a", ".aac"}, 
    "krita files": {".kra"},  
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".heic"},
    "Documents": {".pdf", ".doc", ".docx", ".txt", ".md", ".pptx", ".xlsx", ".csv", ".mkv.log"},
    "Videos": {".mp4", ".mov", ".mkv" ".avi", ".webm"},
    "Code": {".js", ".py", ".css", ".html", ".json" ,".java"},    
    "Archive": {".zip", ".rar" ,".gzip", ".7z", ".tar", ".gz" ".img"},
    "Disk image": {".iso"},
    "executable": {".exe"},
    "rainmeter": {".msi", ".msix" ,".rmskin"},
    "Database": {".sql"},
}

def category_for(file: Path) -> str:
    """"Look at a file's extension and return the folder name it belongs in."""
    ext = file.suffix.lower()
    for folder, extensions in CATEGORIES.items():
        if ext in extensions:
            return folder
    return "Other"


def unique_destination(folder: Path, name: str) -> Path:
    """If 'photo.jpg' already exists, return 'photo(1).jpg' so nothing is overwritten."""
    target = folder / name
    counter = 1
    while target.exists():
        target = folder / f"{Path(name).stem} ({counter}){Path(name).suffix}"
        counter +=1
    return target

def organize(folder: Path, go:bool) -> None:
    """The main job: scan the folder, decide where each file goes, move it."""
    if not folder.is_dir():
        print(f"Folder not found: {folder}")
        return

    summary = Counter() 


    for item in sorted(folder.iterdir()):
        if item.is_dir() or item.name.startswith("."):
            continue


        category = category_for(item)
        destination_folder = folder / category


        if go:
            destination_folder.mkdir(exist_ok=True)
            shutil.move(str(item), unique_destination(destination_folder, item.name))
            print(f"Moved  {item.name} -> {category}/")
        else:
            print(f"Would move {item.name} -> {category}/")


        summary[category] +=1


    mode = "MOVED" if go else "PREVIEW (nothing was moved)"
    print (f"\n=== {mode} ===")
    if not summary:
        print("no files to organize. Already tidy")
        return
    for category, count in summary.most_common():
        print(f"{category:<10} {'*' * count}({count})")
    print(f"Total: {sum(summary.values())} files")
    if not go:
        print("\nHappy with the plan? Run again with --go")


def main() -> None:
    parser = argparse.ArgumentParser(description="Sort files in a folder by type.")
    parser.add_argument("folder", nargs="?", default=None, help="folder to organize (just chill imma ask)")
    parser.add_argument("--go", action="store_true", help="actually move files (without this it is only preview)")

    args = parser.parse_args()


    if args.folder is None:
        typed = input(" which folder do you want to organize? (e.g ~/Desktop): ")
        typed = typed.strip().strip('"').strip("'")
    else:
        typed = args.folder
    folder = Path(typed).expanduser()

    if not folder.is_dir():
        print(f"sorry, can't find folder: {folder}")
        return

    if args.go:
        organize(folder, True)
        return

    organize(folder, False)
    answer = input("\nmove the files now? (y/n): ").strip().lower()
    if answer in ("y", "yes"):
        organize(folder, True)
    else:
        print("Ok, nothing was moved.")

    organize(Path(args.folder).expanduser(),args.go)


if __name__ == "__main__":
    main()