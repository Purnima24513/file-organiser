import json
import shutil
from pathlib import Path

# words to look for in a file name (checked from top to bottom)
CATEGORIES = {
    "Bills": ["bill", "invoice", "receipt"],
    "Certificates": ["certificate", "certification"],
    "Assignments": ["assignment", "homework"],
    "College": ["college", "syllabus", "notes", "semester", "exam", "lab"],
}
LOG_NAME = "organiser_log.json"  # remembers moves, for undo


def find_category(file_name):
    name = file_name.lower()
    for category, words in CATEGORIES.items():
        for word in words:
            if word in name:
                return category
    return "Others"


def organise(folder):
    files = sorted(f for f in folder.iterdir()
                   if f.is_file() and f.suffix.lower() == ".pdf")
    if not files:
        print("No PDF files found here.")
        return

    for number, file in enumerate(files, start=1):
        print(number, "-", file.name)
    answer = input("\nNumbers to pin as Important (like 1,3) or press Enter: ")
    pinned = [part.strip() for part in answer.split(",")]

    plan = []
    print("\nPREVIEW")
    for number, file in enumerate(files, start=1):
        category = "Important" if str(number) in pinned else find_category(file.name)
        plan.append((file, folder / category / file.name))
        print(file.name, "->", category)

    if input("\nMove these files? (yes/no): ").strip().lower() != "yes":
        print("Nothing was moved.")
        return

    done = []
    for old, new in plan:
        new.parent.mkdir(exist_ok=True)
        if new.exists():  # never replace a file that is already there
            print("Skipped, same name exists:", old.name)
            continue
        shutil.move(old, new)
        done.append([str(new), str(old)])
        (folder / LOG_NAME).write_text(json.dumps(done))
    print("Moved", len(done), "files.")


def undo(folder):
    log = folder / LOG_NAME
    if not log.exists():
        print("Nothing to undo.")
        return
    for new, old in json.loads(log.read_text()):
        if Path(new).exists() and not Path(old).exists():
            shutil.move(new, old)
    log.unlink()
    print("Undo complete.")


folder = Path(input("Paste the folder path: ").strip().strip('"'))

if not folder.is_dir():
    print("That folder was not found.")
else:
    choice = input("Type 1 to organise or 2 to undo the last run: ").strip()
    if choice == "1":
        organise(folder)
    elif choice == "2":
        undo(folder)
    else:
        print("Please type 1 or 2.")