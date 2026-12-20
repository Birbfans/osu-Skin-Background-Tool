
import os
import re
import shutil
from PIL import Image

# The directory containing this Python script
ROOT = os.path.dirname(os.path.abspath(__file__))

SKINS_DIR = os.path.join(ROOT, "Skins")
BG_DIR = os.path.join(ROOT, "Data", "bg")
BACKUP_DIR = os.path.join(ROOT, "old backgrounds")


def find_config():
    configs = [
        f for f in os.listdir(ROOT)
        if f.lower().endswith("osu!.(insert your username here).cfg")
    ]

    if not configs:
        raise FileNotFoundError("No .cfg file found!")

    if len(configs) > 1:
        print("\nMultiple configuration files found:")
        for i, name in enumerate(configs, 1):
            print(f"{i}. {name}")

        choice = int(input("\nSelect configuration file: "))
        return os.path.join(ROOT, configs[choice - 1])

    return os.path.join(ROOT, configs[0])


def get_skin():
    config = find_config()

    with open(config, "r", encoding="utf-8-sig") as file:
        for line in file:
            match = re.match(r"^\s*Skin\s+=\s+(.+?)\s*$", line)

            if match:
                return match.group(1).strip().strip('"')

    raise ValueError('Could not find "Skin =" in the config file!')


def apply_skin():
    print("\n--- APPLY SKIN ---")

    skin = get_skin()
    print(f"Selected skin: {skin}")

    skin_folder = os.path.join(SKINS_DIR, skin)
    source = os.path.join(skin_folder, "menu-background.jpg")

    if not os.path.isdir(skin_folder):
        raise FileNotFoundError(f"Skin folder not found: {skin_folder}")

    if not os.path.isfile(source):
        raise FileNotFoundError("menu-background.jpg not found!")

    if not os.path.isdir(BG_DIR):
        raise FileNotFoundError("Data/bg folder not found!")

    files = [
        f for f in os.listdir(BG_DIR)
        if f.lower().endswith(".jpg")
        and os.path.isfile(os.path.join(BG_DIR, f))
    ]

    if not files:
        print("No JPG files found in Data/bg!")
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)

    # Check for existing backups before modifying anything
    for filename in files:
        backup = os.path.join(BACKUP_DIR, filename)

        if os.path.exists(backup):
            raise FileExistsError(
                f"Backup already exists: {backup}\n"
                "Restore the previous backgrounds first."
            )

    print(f"\nFound {len(files)} JPG files.")

    for filename in files:
        original = os.path.join(BG_DIR, filename)
        backup = os.path.join(BACKUP_DIR, filename)

        # Move original into backup folder
        shutil.move(original, backup)

                # Convert replacement to standard JPEG
        with Image.open(source) as img:
            img.convert("RGB").save(
                original,
                format="JPEG",
                quality=95,
                progressive=False,
                optimize=True
            )

        print(f"Replaced: {filename}")

    print("\nSkin applied successfully!")


def restore_originals():
    print("\n--- RESTORE ORIGINAL BACKGROUNDS ---")

    if not os.path.isdir(BACKUP_DIR):
        print("No old backgrounds folder found!")
        return

    if not os.path.isdir(BG_DIR):
        raise FileNotFoundError("Data/bg folder not found!")

    backups = [
        f for f in os.listdir(BACKUP_DIR)
        if f.lower().endswith(".jpg")
        and os.path.isfile(os.path.join(BACKUP_DIR, f))
    ]

    if not backups:
        print("No backed-up JPG files found!")
        return

    print(f"\nFound {len(backups)} backups.")

    for filename in backups:
        backup = os.path.join(BACKUP_DIR, filename)
        original = os.path.join(BG_DIR, filename)

        # Remove replacement
        if os.path.exists(original):
            os.remove(original)

        # Restore original
        shutil.move(backup, original)

        print(f"Restored: {filename}")

    # Remove backup folder if empty
    if not os.listdir(BACKUP_DIR):
        os.rmdir(BACKUP_DIR)

    print("\nOriginal backgrounds restored successfully!")


def main():
    while True:
        print("\n==============================")
        print("       SKIN BACKGROUND TOOL")
        print("==============================")
        print("1. Apply Skin")
        print("2. Restore Original Backgrounds")
        print("3. Exit")

        choice = input("\nChoose an option: ").strip()

        try:
            if choice == "1":
                apply_skin()

            elif choice == "2":
                restore_originals()

            elif choice == "3":
                break

            else:
                print("Invalid option!")

        except Exception as error:
            print(f"\nERROR: {error}")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
