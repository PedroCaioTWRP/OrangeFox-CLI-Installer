from pathlib import Path
import zipfile

def inspect_archive(path):
    result = {
        "File": path.name,
        "Size": f"{path.stat().st_size:,} bytes",
        "Format": "ZIP"
    }
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            result["Entries"] = len(names)
            result["Has META-INF"] = any(
                n.startswith("META-INF/") for n in names
            )
            result["Has recovery image"] = any(
                n.lower().endswith(
                    ("recovery.img", "vendor_boot.img", "boot.img")
                ) for n in names
            )
            result["ZIP integrity"] = (
                "OK" if archive.testzip() is None else "CRC error"
            )
    except (zipfile.BadZipFile, OSError) as exc:
        result["Analysis"] = f"Invalid archive: {exc}"
    return result

def inspect_image(path):
    with path.open("rb") as f:
        header = f.read(16)
    return {
        "File": path.name,
        "Size": f"{path.stat().st_size:,} bytes",
        "Format": "Binary image (unidentified)",
        "Header (hex)": header.hex(" "),
        "Note": "Read-only inspection"
    }
