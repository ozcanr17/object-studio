"""Assemble local platform archives from prepared redistributable dependencies."""

from hashlib import sha256
from io import BytesIO
from itertools import chain
from pathlib import Path, PurePosixPath
import stat
import re
import subprocess
import tarfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / ".tools"
OUTPUT = ROOT / ".evidence" / "offline-packages"
NAME = "Object-Studio"


def deliverable_files():
    raw = subprocess.check_output(["git", "ls-files", "-z"], cwd=str(ROOT))
    return [path for path in (ROOT / name for name in raw.decode("utf-8").split("\0") if name)
            if path.is_file()]


def wheels(platform):
    sources = sorted((TOOLS / "offline-wheels" / platform).glob("*.whl"))
    if len(sources) != 3:
        raise RuntimeError("Prepare the three pinned {} wheels first.".format(platform))
    for source in sources:
        with zipfile.ZipFile(str(source)) as wheel:
            for member in wheel.namelist():
                if not member.endswith("/") and ".data/" not in member:
                    yield ".runtime/qt/" + member, wheel.read(member)


def javafx_files(platform, *, java25=False):
    archive = (TOOLS / "java25/javafx25-linux.zip" if java25
               else TOOLS / "javafx" / ("openjfx-11.0.2-" + platform + ".zip"))
    directory = ".runtime/javafx25/" if java25 else ".runtime/javafx/"
    with zipfile.ZipFile(str(archive)) as sdk:
        for info in sdk.infolist():
            parts = PurePosixPath(info.filename).parts
            if not info.is_dir() and len(parts) > 2 and parts[1] in ("lib", "bin", "legal"):
                yield directory + "/".join(parts[1:]), sdk.read(info)


def build_javafx():
    java, = (TOOLS / "java11").glob("jdk-11*/")
    sdk = TOOLS / "javafx/windows"
    with zipfile.ZipFile(str(TOOLS / "javafx/openjfx-11.0.2-windows.zip")) as archive:
        for info in archive.infolist():
            parts = PurePosixPath(info.filename).parts
            if not info.is_dir() and len(parts) == 3 and parts[1] in ("lib", "bin"):
                target = sdk.joinpath(*parts[1:])
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(info))
    source = ROOT / "playground/java/src"
    output = source.parent / "build"
    classes = output / "fx-classes"
    classes.mkdir(parents=True, exist_ok=True)
    subprocess.check_call([str(java / "bin/javac.exe"), "--release", "11", "-encoding", "UTF-8",
                           "--module-path", str(sdk / "lib"), "--add-modules", "javafx.controls,javafx.swing",
                           "-d", str(classes), str(source / "FxPlayground.java"), str(source / "AccessibleFxLab.java")])
    jar = output / "fx-playground.jar"
    subprocess.check_call([str(java / "bin/jar.exe"), "--create", "--file", str(jar),
                           "-C", str(classes), ".", "-C", str(source), "inventory.css"])
    return jar


def write_windows(path, shared):
    python = TOOLS / "python311" / "tools"
    java, = sorted((TOOLS / "java11").glob("jdk-11*/"))
    with zipfile.ZipFile(str(path), "w", zipfile.ZIP_DEFLATED, compresslevel=4) as output:
        for source, name in shared:
            output.write(str(source), NAME + "/" + name)
        for root, name in ((python, "python"), (java, "java")):
            for source in sorted(root.rglob("*")):
                parts = source.relative_to(root).parts
                if (source.is_file() and "__pycache__" not in parts and "site-packages" not in parts):
                    output.write(str(source), NAME + "/.runtime/" + name + "/" + source.relative_to(root).as_posix())
        for name, payload in chain(wheels("windows"), javafx_files("windows")):
            output.writestr(NAME + "/" + name, payload)


def linux_runtime(output, archive, name):
    with tarfile.open(str(archive), "r:gz") as runtime:
        for item in runtime:
            original = PurePosixPath(item.name)
            # Bytecode is regenerated on first import and would invalidate the manifest.
            if name == "python" and "__pycache__" in original.parts:
                continue
            handle = runtime.extractfile(item) if item.isfile() else None
            # Upstream archives have a single top-level directory.
            prefix = NAME + "/.runtime/" + name
            item.name = str(PurePosixPath(prefix, *original.parts[1:]))
            if item.islnk():
                item.linkname = str(PurePosixPath(prefix, *PurePosixPath(item.linkname).parts[1:]))
            output.addfile(item, handle)
            if handle:
                handle.close()


class DigestReader:
    """Hash the actual bytes copied to tar, including large runtime binaries."""

    def __init__(self, stream):
        self.stream = stream
        self.digest = sha256()

    def read(self, size):
        data = self.stream.read(size)
        self.digest.update(data)
        return data


class LinuxArchive(tarfile.TarFile):
    def addfile(self, tarinfo, fileobj=None):
        tarinfo.uid = tarinfo.gid = 0
        tarinfo.uname = tarinfo.gname = "root"
        tarinfo.mode &= ~0o022
        if not tarinfo.isfile():
            return super().addfile(tarinfo, fileobj)
        name = str(PurePosixPath(tarinfo.name).relative_to(NAME))
        if any(c in name for c in "\r\n\\") or ".." in PurePosixPath(name).parts:
            raise ValueError("Invalid Linux archive path: " + name)
        reader = DigestReader(fileobj)
        super().addfile(tarinfo, reader)
        self.checksums.append("{}  {}\n".format(reader.digest.hexdigest(), name))

    def write_manifest(self):
        data = "".join(self.checksums).encode("utf-8")
        entry = tarfile.TarInfo(NAME + "/SHA256SUMS.linux")
        entry.size = len(data)
        super().addfile(entry, BytesIO(data))


def write_linux(path, shared):
    with LinuxArchive.open(str(path), "w:gz", compresslevel=4) as output:
        output.checksums = []
        for source, name in shared:
            item = output.gettarinfo(str(source), NAME + "/" + name)
            if name.endswith(".sh"):
                item.mode |= stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
            with source.open("rb") as handle:
                output.addfile(item, handle)
        linux_runtime(output, TOOLS / "offline-runtime/linux-python.tar.gz", "python")
        linux_runtime(output, TOOLS / "offline-runtime/linux-jre.tar.gz", "java")
        linux_runtime(output, TOOLS / "java25/linux-jre.tar.gz", "java25")
        for name, payload in chain(wheels("linux"), javafx_files("linux"), javafx_files("linux", java25=True)):
            item = tarfile.TarInfo(NAME + "/" + name)
            item.size = len(payload)
            output.addfile(item, BytesIO(payload))
        add_x11_libraries(output)
        output.write_manifest()


def add_x11_libraries(output):
    rpms = sorted((TOOLS / "offline-runtime" / "x11").glob("*.rpm"))
    if len(rpms) != 8:
        raise RuntimeError("Prepare the eight AlmaLinux 8 XCB and xkbcommon RPMs first.")
    xcb_extensions = ("libxcb-shape.", "libxcb-xinerama.", "libxcb-xkb.")
    for rpm in rpms:
        output.add(str(rpm), NAME + "/requirements/linux-x11/" + rpm.name)
        listing = subprocess.check_output(["tar", "-tvf", str(rpm)]).decode("utf-8", "replace")
        for line in listing.splitlines():
            match = re.search(r"(\./usr/lib64/\S+?\.so\.\S+?)(?: -> (\S+))?$", line)
            if not match or line[0] not in "-l":
                continue
            member, target = match.groups()
            filename = PurePosixPath(member).name
            if rpm.name.startswith("libxcb-") and not filename.startswith(xcb_extensions):
                continue
            item = tarfile.TarInfo(NAME + "/.runtime/x11/" + filename)
            if target:
                item.type = tarfile.SYMTYPE
                item.linkname = target
                output.addfile(item)
            else:
                payload = subprocess.check_output(["tar", "-xOf", str(rpm), member])
                item.size = len(payload)
                item.mode = 0o755
                output.addfile(item, BytesIO(payload))


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", type=Path)
    parser.add_argument("--reuse-javafx-jar", action="store_true",
                        help="Package the unchanged local inventory JAR and its prebuilt companion")
    args = parser.parse_args()
    sample = args.sample
    if sample.name not in ("playground_objects.py", "playground_objects_lib.py") or not sample.is_file():
        parser.error("Provide a verified playground_objects_lib.py fixture export.")
    if b"coding: utf-8" not in b"\n".join(sample.read_bytes().splitlines()[:2]):
        parser.error("Use the catalog file saved by Object Studio. Jython needs its UTF-8 header.")
    if __package__:
        from .build_fx_preloader import build
    else:
        from build_fx_preloader import build
    jdk, = (TOOLS / "java11").glob("jdk-11*/")
    if args.reuse_javafx_jar:
        lab = ROOT / "playground/java/build/fx-playground.jar"
        companion = lab.with_name("inventory-preloader.jar")
        if not lab.is_file() or not companion.is_file():
            parser.error("Both the original lab and preloader JAR must be ready.")
    else:
        lab = build_javafx()
        companion = build(jdk, TOOLS / "javafx/windows/lib", lab)
    gallery = build(jdk, TOOLS / "javafx/windows/lib", lab, gallery=True)
    shared = [(path, path.relative_to(ROOT).as_posix()) for path in deliverable_files()]
    shared += [(sample, "examples/playground_objects_lib.sikuli/playground_objects_lib.py"),
               (lab, ".runtime/javafx/playground.jar"),
               (gallery, ".runtime/javafx/draft-gallery.jar"),
               (companion, ".runtime/javafx/inventory-preloader.jar"),
               (ROOT / "playground/java/build/playground.jar", "playground/java/build/playground.jar")]
    OUTPUT.mkdir(exist_ok=True, parents=True)
    if not __package__:
        import sys
        sys.path.insert(0, str(ROOT))
    from object_studio.drafts import TYPES, catalog_draft_module, draft_module
    from object_studio.objects import load_objects
    templates = OUTPUT / "object_studio_templates.py"
    templates.write_bytes(draft_module(TYPES, {}).encode("utf-8"))
    shared.append((templates, "examples/" + templates.name))
    checks = OUTPUT / "object_studio_catalog_checks.py"
    code, count, skipped = catalog_draft_module(load_objects(sample).records)
    if not count or skipped:
        parser.error("The packaged catalog needs a unique name and locator for each object.")
    checks.write_bytes(code.encode("utf-8"))
    shared.append((checks, "examples/" + checks.name))
    from object_studio.function_templates import catalog_function_module, function_module
    for name, code in (
            ("object_studio_functions.py", function_module(TYPES, {})),
            ("object_studio_catalog_functions.py", catalog_function_module(load_objects(sample).records)[0])):
        output = OUTPUT / name
        output.write_bytes(code.encode("utf-8"))
        shared.append((output, "examples/" + name))
    artifacts = ((OUTPUT / "Object-Studio-Windows-x64.zip", write_windows),
                 (OUTPUT / "Object-Studio-Linux-x64.tar.gz", write_linux))
    for path, writer in artifacts:
        temporary = path.with_name(path.name + ".tmp")
        try:
            writer(temporary, shared)
            temporary.replace(path)
        finally:
            if temporary.exists():
                temporary.unlink()
        print(path)
    lines = []
    for path, _ in artifacts:
        digest = sha256()
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(block)
        lines.append("{}  {}".format(digest.hexdigest(), path.name))
    # GNU sha256sum on Linux treats CR in a CRLF manifest as part of the filename.
    (OUTPUT / "SHA256SUMS.txt").write_bytes(("\n".join(lines) + "\n").encode("ascii"))


if __name__ == "__main__":
    main()
