"""
Steps of the free-threaded wheel workflow (.github/workflows/wheels.yml).

fetch   download the prebuilt Qt SDK and libclang into DEPS_DIR
build   build the shiboken6 and PySide6 wheels into dist/ with 3.14t
test    install the wheels into a fresh environment and use them with the
        Qt SDK moved out of the way

Everything a step prints, including the output of the programs it starts, goes
to the screen and to a file in logs/.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
import sysconfig
import urllib.request
import venv
from pathlib import Path

SOURCE_DIR = Path(__file__).resolve().parents[2]
DIST_DIR = SOURCE_DIR / "dist"
LOG_DIR = SOURCE_DIR / "logs"
# Set for the child process that does the work while its parent writes the log.
LOGGED = "CI_WHEEL_LOGGED"
WHEEL_TAG = "-cp314-cp314t-"
LIBCLANG_URL = "https://download.qt.io/development_releases/prebuilt/libclang/"

# Imported by the test step. The second table is only imported when the Qt
# module it needs was asked for in QT_MODULES.
BASE_TEST_MODULES = ["QtCore", "QtGui", "QtWidgets", "QtNetwork", "QtOpenGL",
                     "QtOpenGLWidgets", "QtPrintSupport", "QtSvg", "QtSvgWidgets"]
ADDON_TEST_MODULES = {
    "qtpdf": ["QtPdf", "QtPdfWidgets"],
    "qtwebchannel": ["QtWebChannel"],
    "qtwebengine": ["QtWebEngineCore", "QtWebEngineWidgets"],
}

TEST_PROGRAM = """
import importlib
import sys
import sysconfig

assert sysconfig.get_config_var("Py_GIL_DISABLED"), "not a free-threaded Python"

for name in sys.argv[1:]:
    importlib.import_module("PySide6." + name)
    print("imported", name)

assert not sys._is_gil_enabled(), "importing PySide6 turned the GIL back on"

import PySide6
from PySide6 import QtCore, QtWidgets

app = QtWidgets.QApplication([])
widget = QtWidgets.QWidget()
widget.show()
app.processEvents()
print("PySide6", PySide6.__version__, "with Qt", QtCore.qVersion())
print("plugins:", QtCore.QLibraryInfo.path(QtCore.QLibraryInfo.LibraryPath.PluginsPath))
"""


def run(command: list, **kwargs) -> None:
    command = [str(part) for part in command]
    print("+", " ".join(command), flush=True)
    subprocess.run(command, check=True, **kwargs)


def deps_dir() -> Path:
    return Path(os.environ["DEPS_DIR"]).resolve()


def venv_python(directory: Path) -> Path:
    if sys.platform == "win32":
        return directory / "Scripts" / "python.exe"
    return directory / "bin" / "python"


def qt_prefix() -> Path:
    """The installed Qt SDK, e.g. deps/qt/6.12.1/gcc_64."""
    qtpaths = "qtpaths6"
    if sys.platform == "win32":
        qtpaths = "qtpaths6.exe"
    base = deps_dir() / "qt" / os.environ["QT_VERSION"]
    found = [path.parents[1] for path in base.glob(f"*/bin/{qtpaths}")]
    if len(found) != 1:
        raise RuntimeError(f"Expected one Qt install below {base}, found: {found}")
    return found[0]


def download(url: str, target: Path) -> None:
    print("downloading", url, flush=True)
    request = urllib.request.Request(url, headers={"User-Agent": "pyside-ci"})
    with urllib.request.urlopen(request, timeout=120) as response, open(target, "wb") as out:
        shutil.copyfileobj(response, out)


def fetch() -> None:
    root = deps_dir()
    root.mkdir(parents=True, exist_ok=True)

    tools = root / "tools"
    venv.create(tools, with_pip=True)
    python = venv_python(tools)
    run([python, "-m", "pip", "install", os.environ["AQT_SOURCE"]])

    # Prebuilt Qt shared libraries.
    command = [python, "-m", "aqt", "install-qt", os.environ["QT_HOST"], "desktop",
               os.environ["QT_VERSION"], os.environ["QT_ARCH"], "-O", root / "qt"]
    modules = os.environ.get("QT_MODULES", "").split()
    if modules:
        command += ["-m", *modules]
    run(command, cwd=root)
    print("Qt installed in", qt_prefix())

    # libclang, which the shiboken generator parses the Qt headers with.
    version = os.environ["LIBCLANG_VERSION"]
    name = f"libclang-release_{version}-based-{os.environ['LIBCLANG_PLATFORM']}.7z"
    checksums = root / "libclang-md5.txt"
    download(f"{LIBCLANG_URL}libclang-release_{version}-based-md5.txt", checksums)
    expected = None
    for line in checksums.read_text(encoding="utf-8").splitlines():
        fields = line.split()
        if len(fields) == 2 and fields[1].lstrip("*") == name:
            expected = fields[0].lower()
    if expected is None:
        raise RuntimeError(f"No checksum listed for {name}")

    archive = root / name
    download(LIBCLANG_URL + name, archive)
    digest = hashlib.md5()
    with open(archive, "rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    if digest.hexdigest() != expected:
        raise RuntimeError(f"Checksum mismatch for {name}")

    run([python, "-m", "py7zr", "x", archive, root])
    archive.unlink()
    if not (root / "libclang" / "include").is_dir():
        raise RuntimeError("The libclang archive did not contain libclang/include")


def activate_msvc() -> None:
    """Take over the environment of vcvars64.bat."""
    program_files = Path(os.environ["ProgramFiles(x86)"])
    vswhere = program_files / "Microsoft Visual Studio" / "Installer" / "vswhere.exe"
    install = subprocess.check_output(
        [str(vswhere), "-latest", "-products", "*", "-requires",
         "Microsoft.VisualStudio.Component.VC.Tools.x86.x64",
         "-property", "installationPath"], text=True).strip()
    vcvars = Path(install) / "VC" / "Auxiliary" / "Build" / "vcvars64.bat"
    output = subprocess.check_output(f'call "{vcvars}" >nul && set', shell=True, text=True)
    for line in output.splitlines():
        key, separator, value = line.partition("=")
        if separator and key:
            os.environ[key] = value
    # Ninja builds would otherwise pick up the MinGW gcc found on the runners.
    os.environ["CC"] = "cl"
    os.environ["CXX"] = "cl"


def build() -> None:
    if not sysconfig.get_config_var("Py_GIL_DISABLED"):
        raise RuntimeError(f"{sys.executable} is not a free-threaded Python")
    print(sys.version)
    print(sysconfig.get_platform(), sysconfig.get_config_var("SOABI"))

    # mypy is only used by the tests and need not have a free-threaded build.
    lines = (SOURCE_DIR / "requirements.txt").read_text(encoding="utf-8").splitlines()
    requirements = deps_dir() / "requirements-build.txt"
    requirements.write_text("\n".join(x for x in lines if not x.startswith("mypy")) + "\n",
                            encoding="utf-8")
    run([sys.executable, "-m", "pip", "install", "-r", requirements])

    libclang = deps_dir() / "libclang"
    os.environ["LLVM_INSTALL_DIR"] = str(libclang)

    qtpaths = qt_prefix() / "bin" / "qtpaths6"
    if sys.platform == "win32":
        qtpaths = qtpaths.with_suffix(".exe")

    command = [
        sys.executable, "-u", "setup.py", "bdist_wheel",
        # Copy the Qt libraries, plugins, QML files and translations into the wheel.
        "--standalone",
        # Free-threaded CPython 3.14 has no stable ABI.
        "--limited-api=no",
        "--skip-mypy-test",
        "--make-spec=ninja",
        f"--qtpaths={qtpaths}",
        f"--parallel={os.cpu_count()}",
    ]

    if sys.platform == "win32":
        activate_msvc()
        os.environ["PATH"] = f"{libclang / 'bin'}{os.pathsep}{os.environ['PATH']}"
        command.append("--shorter-paths")
    elif sys.platform == "darwin":
        command.append("--macos-arch=x86_64;arm64")

    run(command, cwd=SOURCE_DIR)

    for wheel in sorted(DIST_DIR.glob("*.whl")):
        print(f"built {wheel.name} ({wheel.stat().st_size / 1e6:.1f} MB)")


def find_wheel(project: str) -> Path:
    # setuptools writes the project name in lower case: pyside6-...whl
    wheels = sorted(DIST_DIR.glob("*.whl"))
    found = [x for x in wheels if x.name.lower().startswith(f"{project.lower()}-")]
    if len(found) != 1:
        names = [x.name for x in wheels]
        raise RuntimeError(f"Expected one {project} wheel in {DIST_DIR}, which holds: {names}")
    if WHEEL_TAG not in found[0].name:
        raise RuntimeError(f"{found[0].name} is not tagged {WHEEL_TAG}")
    return found[0]


def test() -> None:
    wheels = [find_wheel("shiboken6"), find_wheel("PySide6")]
    environment = deps_dir() / "test-env"
    venv.create(environment, with_pip=True, clear=True)
    python = venv_python(environment)
    run([python, "-m", "pip", "install", *wheels])

    modules = list(BASE_TEST_MODULES)
    for qt_module in os.environ.get("QT_MODULES", "").split():
        modules += ADDON_TEST_MODULES.get(qt_module, [])

    # Without the SDK the wheels can only be using the Qt files they carry.
    sdk = deps_dir() / "qt"
    hidden = deps_dir() / "qt-hidden"
    sdk.rename(hidden)
    try:
        env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
        run([python, "-c", TEST_PROGRAM, *modules], cwd=deps_dir(), env=env)
    finally:
        hidden.rename(sdk)


def run_logged(step: str, log_file: Path) -> int:
    """Run a step in a child process and copy all of its output into log_file.

    Reading the child's pipe catches what the compiler and the other programs
    write as well, and the traceback if the step fails.
    """
    log_file.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONUNBUFFERED="1", **{LOGGED: "1"})
    command = [sys.executable, str(Path(__file__).resolve()), step]
    with open(log_file, "wb") as log:
        with subprocess.Popen(command, env=env, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT) as process:
            for chunk in iter(lambda: process.stdout.read1(65536), b""):
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()
                log.write(chunk)
                log.flush()
    return process.returncode


if __name__ == "__main__":
    # Step name: (function, log file). The numbers are the order in the workflow.
    steps = {"fetch": (fetch, "2-download.log"),
             "build": (build, "3-build.log"),
             "test": (test, "4-test.log")}
    if len(sys.argv) != 2 or sys.argv[1] not in steps:
        sys.exit(f"usage: ci_wheel.py [{'|'.join(steps)}]")
    function, log_name = steps[sys.argv[1]]
    if os.environ.get(LOGGED):
        function()
    else:
        sys.exit(run_logged(sys.argv[1], LOG_DIR / log_name))
