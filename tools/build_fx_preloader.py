"""Build only the optional inventory lab companion. Never rebuild the fixture JAR."""
import argparse
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def build(jdk, sdk, lab, *, gallery=False):
    if not lab.is_file():
        raise FileNotFoundError("Missing inventory lab JAR: " + str(lab))
    output = lab.with_name("draft-gallery.jar" if gallery else "inventory-preloader.jar")
    source = ROOT / "playground/java" / ("src/DraftPlayground.java" if gallery else "preloader/InventoryPreloader.java")
    with tempfile.TemporaryDirectory(dir=str(output.parent)) as scratch:
        temp = Path(scratch)
        subprocess.check_call([str(jdk / "bin/javac"), "--release", "11", "-encoding", "UTF-8",
                               "--module-path", str(sdk), "--add-modules", "javafx.controls",
                               "-cp", str(lab), "-d", str(temp), str(source)])
        jar = temp / "bridge.jar"
        subprocess.check_call([str(jdk / "bin/jar"), "--create", "--file", str(jar),
                               "-C", str(temp), "."])
        os.replace(str(jar), str(output))
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jdk", type=Path, help="JDK 11 home")
    parser.add_argument("sdk", type=Path, help="OpenJFX 11 lib directory")
    parser.add_argument("--lab", type=Path, default=ROOT / "playground/java/build/fx-playground.jar")
    args = parser.parse_args()
    print(build(args.jdk, args.sdk, args.lab))
