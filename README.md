# PySide6 for free-threaded Python 3.14 (modified, unofficial)

**This is a modified copy of [Qt for Python](https://wiki.qt.io/Qt_for_Python)
(PySide6 and Shiboken6). It is not an official Qt release.** It is maintained by
HarnessDesigner. The Qt Company and the Qt Project do not provide, endorse or
support it. For official PySide6, see [PyPI](https://pypi.org/project/PySide6/)
and the [upstream repository](https://github.com/pyside/pyside-setup).

## What you are looking at

 * Based on upstream's work-in-progress `free-threading` branch, version
   6.12.0a1 (an alpha), at commit `2525adcff` of 2026-09-25.
 * Its purpose is to build wheels for free-threaded CPython 3.14 (`cp314t`).
 * Qt is **not** compiled or modified here. The wheels carry the official
   prebuilt Qt 6.12.1 libraries, including the WebEngine, PDF, WebChannel,
   Positioning and image format add-ons.

## What was modified

Changes made by HarnessDesigner, starting 2026-12-03:

| File | Change |
|---|---|
| `sources/shiboken6/libshiboken/basewrapper.cpp` | Gives one forward declaration C++ linkage, so that it compiles with MSVC. |
| `build_scripts/main.py` | Lets CMake find free-threaded Python, and defines `Py_GIL_DISABLED` on Windows. |
| `build_scripts/build_info_collector.py` | Links against the free-threaded import library (`python314t.lib`) on Windows. |
| `build_scripts/platforms/windows_desktop.py` | Copies the Qt dependency and Visual C++ runtime DLLs into the wheel when building outside Qt's own CI. |
| `.github/workflows/wheels.yml`, `.github/scripts/ci_wheel.py` | Added: build, test and release of the wheels. |
| `build_scripts/config.py` | Puts the notice and license texts into every wheel. |
| `build_scripts/wheel_utils.py` | Adds `+t` to the package version of free-threaded builds. |
| `NOTICE.txt`, `README.md`, `README.pyside6.md`, `README.shiboken6.md` | These notices. |

The git history is the exact record:
[all changes against the upstream commit](https://github.com/HarnessDesigner/pyside-setup/compare/2525adcff...free-threading).

## Downloading and installing

Wheels are published on the
[Releases page](https://github.com/HarnessDesigner/pyside-setup/releases) for
Windows x86_64 and Linux x86_64 (built on Ubuntu 22.04). macOS wheels are not
being built at the moment. Each release has a `manifest.json` that lists its
wheels with their SHA-256 checksums.

Download both the `shiboken6` and the `pyside6` wheel for your platform and
install them together with a free-threaded Python 3.14:

```
python3.14t -m pip install <shiboken6 wheel> <pyside6 wheel>
```

The version ends in `+t` (for example `6.12.0a1+t`), so these wheels are never
mistaken for an official release with the same number. To require exactly this
build, include the suffix: `PySide6==6.12.0a1+t`.

They use the same package names as the official ones, so they replace an
official PySide6 in the same environment. Importing `PySide6.QtQmlFeatures`
turns the global interpreter lock back on, because that module declares that it
needs it.

## License

The PySide6 and Shiboken6 libraries are offered by upstream under
LGPL-3.0-only, GPL-2.0-only, GPL-3.0-only or a commercial Qt license. **This
modified version is distributed under the
[GNU Lesser General Public License version 3](LICENSES/LGPL-3.0-only.txt)**,
which adds permissions to the
[GNU General Public License version 3](LICENSES/GPL-3.0-only.txt). The changes
listed above are offered under the same terms as the files they change. All
copyright notices of The Qt Company and other authors remain in place. This
software comes without any warranty. Every wheel and every release carries
[NOTICE.txt](NOTICE.txt) and the license texts.

**Not everything in this repository or in the wheels is LGPL:**

 * The Qt tools in the `pyside6` wheel (such as `designer`, `linguist`,
   `assistant`, `uic`, `rcc` and the QML tools) are under GPL version 3 with the
   [Qt GPL exception](LICENSES/Qt-GPL-exception-1.0.txt).
 * Some Qt modules are available as open source only under the GPL. Among them
   is Qt QML Compiler, which the Windows wheel contains (`Qt6QmlCompiler`). See
   [Qt licensing](https://doc.qt.io/qt-6/licensing.html).
 * The Shiboken generator (`sources/shiboken6_generator`) is under GPL version 3
   with the Qt GPL exception. Its wheel is not part of the releases.
 * Qt WebEngine (which contains Chromium) and other bundled third-party code
   have their own licenses. See
   [licenses used in Qt](https://doc.qt.io/qt-6/licenses-used-in-qt.html) and
   [Qt WebEngine licensing](https://doc.qt.io/qt-6/qtwebengine-licensing.html).
 * The Windows wheel also carries Microsoft's Visual C++ runtime and the Mesa
   software OpenGL library, each under its own terms.

### Source code

 * PySide6 and Shiboken6, with the modifications: this repository. A release's
   tag marks the exact source it was built from.
 * Qt 6.12.1, unmodified:
   [qt-everywhere-src-6.12.1.tar.xz](https://download.qt.io/official_releases/qt/6.12/6.12.1/single/qt-everywhere-src-6.12.1.tar.xz).

The Qt, PySide6 and Shiboken6 libraries are linked dynamically. You may replace
them with your own modified builds: change the source, build the wheels with the
steps in `.github/workflows/wheels.yml`, and install them.

Qt is a trademark of The Qt Company Ltd.

---

# Qt For Python (upstream README)

Qt For Python is the [Python Qt bindings project](https://wiki.qt.io/Qt_for_Python),
providing access to the complete Qt framework as well as to generator tools for
rapidly generating bindings for any C++ libraries.

Shiboken is the generator used to build the bindings.

See README.pyside6.md and README.shiboken6.md for details.

## Building

To build both Shiboken and PySide simply execute:

 * `python setup.py build`, or
 * `python setup.py install`

to build and install into your current Python installation.

The same setup.py script is used to build all the components of the project:

 * shiboken6 (the supporting Python module)
 * shiboken6-generator (the bindings generation executable)
 * PySide6

Preferably, a Qt (build) environment should be used to automatically pick up
the associated `qtpaths6`, but optionally one can specify the location of `qtpaths6`
and `cmake` if it is not in the current PATH with:

 * `--qtpaths=/path/to/qt/bin/qtpaths6`, and
 * `--cmake=/path/to/bin/cmake`

respectively.

By default, all of the above is built when no special options are passed to the
script. You can use the `--build-type` parameter to specify which things should
be built:

 * `--build-type=shiboken6`, build/package only the python module
 * `--build-type=shiboken6-generator`, build/package the generator executable
 * `--build-type=pyside6`, build/package the PySide6 bindings.
 * `--build-type=all`, the implicit default to build all of the above

When building PySide6, optionally, one can specify the location of the
shiboken6 cmake config path if it is not on the current PATH with:

 * `--shiboken-config-dir=/path/to/shiboken/cmake/config/dir`

This is useful if you did a cmake installation of shiboken6 into a custom
location.

For Windows, if OpenSSL support is required, it's necessary to specify the
directory path that contains the OpenSSL shared libraries `libeay32.dll` and
`ssleay32.dll`, for example:

* `--openssl=C:\OpenSSL-Win64\bin`

This will make sure that the libraries are copied into the PySide6 package and
are found by the QtNetwork module.

## Building Additional Options

On Linux and macOS you can use the option `--standalone` to embed Qt libraries
into the PySide6 package. The option does not affect Windows, because it is
used implicitly, i.e. all relevant DLLs have to be copied into the PySide6
package anyway, because there is no proper rpath support on the platform.

You can use the option `--rpath=/path/to/lib/path` to specify which rpath
values should be embedded into the PySide6 modules and shared libraries. This
overrides the automatically generated values when the option is not specified.

You can use the option `--qt-conf-prefix` to pass a path relative to the
PySide6 installed package, which will be embedded into an auto-generated
`qt.conf` registered in the Qt resource system. This path will serve as the
PrefixPath for QLibraryInfo, thus allowing to choose where Qt plugins should be
loaded from. This option overrides the usual prefix chosen by `--standalone`
option, or when building on Windows.

To temporarily disable registration of the internal `qt.conf` file, a new
environment variable called PYSIDE_DISABLE_INTERNAL_QT_CONF is introduced.

You should assign the integer "1" to disable the internal `qt.conf`, or "0" (or
leave empty) to keep using the internal `qt.conf` file.

## Development Options

For development purposes the following options might be of use, when
using `setup.py build`:

 * `--ignore-git`, will skip the fetching and checkout steps for supermodule
   and all submodules.
 * `--limited-api=yes|no`, default yes if applicable. Set or clear the limited
   API flag.
 * `--module-subset`, allows for specifying the Qt modules to be built.
   A minimal set is: `--module-subset=Core,Gui,Test,Widgets`.
 * `--package-timestamp`, allows specifying the timestamp that will be used as
   part of the version number for a snapshot package.
   For example given `--package-timestamp=1529646276` the package version will
   be `5.x.y.dev1529646276`.
 * `--reuse-build`, option allows recompiling only the modified sources and not
   the whole world, shortening development iteration time.
 * `--sanitize-address`, will build the project with address sanitizer.
 * `--skip-cmake`, will reuse the already generated Makefiles (or equivalents),
   instead of invoking, CMake to update the Makefiles (note, CMake should be
   ran at least once to generate the files).
 * `--skip-docs`, skip the documentation generation.
 * `--skip-make-install`, will not run make install (or equivalent) for each
   module built.
 * `--skip-modules`, allows for specifying the Qt modules that will be skipped
   during the build process.
   For example: `--skip-modules=WebEngineCore,WebEngineWidgets`
 * `--skip-packaging`, will skip creation of the python package, enabled (Linux
   or macOS only).
 * `--verbose-build`, will output the compiler invocation with command line
   arguments, etc.
 * `--disable-pyi`, will suppress the generation of .pyi files. This allows
   debugging when the project builds but the pyi generator complains.

## Requirements

 * Python 3.10+ is supported (for Qt 6.11+)
 * CMake: Specify the path to cmake with `--cmake` option or add cmake to the
   system path.
 * Qt 6.x is supported. Specify the path to qtpaths with `--qtpaths` option or
   add `qtpaths6` to the system path.

### Optional

#### OpenSSL:

Specifying the `--openssl` option only affects Windows. It is a no-op for other
platforms.

Please note that official Windows packages do not ship the OpenSSL libraries
due to import/export restrictions as described in
https://doc.qt.io/qt-6/ssl.html#import-and-export-restrictions

You can specify the location of the OpenSSL DLLs with the following option:
`--openssl=</path/to/openssl/bin-directory>`.

You can download
[OpenSSL for Windows here](http://slproweb.com/products/Win32OpenSSL.html)

Official Qt packages do not link to the SSL library directly, but rather try to
find the library at runtime.

On Windows, official Qt builds will try to pick up OpenSSL libraries at
application path, system registry, or in the PATH environment variable.

On macOS, official Qt builds use SecureTransport (provided by OS) instead of
OpenSSL.

On Linux, official Qt builds will try to pick up the system OpenSSL library.

> **Note**: this means that Qt packages that directly link to the OpenSSL
> shared libraries, are not currently compatible with standalone PySide6
> packages.

#### macOS SDK:

You can specify which macOS SDK should be used for compilation with the option
`--macos-sysroot=</path/to/sdk>`, for example:
```
--macos-sysroot=/Applications/Xcode.app/.../Developer/SDKs/MacOSX10.12.sdk/
```

#### macOS minimum deployment target:

You can specify a custom macOS minimum deployment target with the option
`--macos-deployment-target=<value>`, for example:
```
--macos-deployment-target=10.10
```

If the option is not set, the minimum deployment target of the used Qt library
will be used instead. Thus it is not necessary to use the option without a good
reason.

If a new value is specified, it has to be higher or equal to both Python's and
Qt's minimum deployment targets.

Description: macOS allows specifying a minimum OS version on which a binary
will be able to run. This implies that an application can be built on a machine
with the latest macOS version installed, with latest Xcode version and SDK
version and the built application can still run on an older OS version.


## CMake super project

For development convenience, a CMake super project is included in the root of
the repository.

The super project can be built using standalone CMake, or using an IDE's CMake
integration (Qt Creator for example).

Nevertheless the default build process is done via setup.py, in which case each
of the sub-projects are built and installed separately, as mentioned, the super
project is just for development convenience.

## IDE (Qt Creator) case

When using an IDE, just open the root CMakeLists.txt file as a new project, and
make sure to specify the following things:

 * `LLVM_INSTALL_DIR`, the environment variable should point to your libclang
   library location
 * `Qt`, either select a Qt Kit when configuring the project, or make sure that
   the `qtpaths6` binary is present in the PATH environment variable.
 * `Python`, the PATH environment variable should also point to the Python
   interpreter which you wish to use for building the projects (can either be
   a system interpreter, or a virtualenv one for example)

Once that is done, just re-run CMake, so that it picks up the new environment
values. If needed, all other cache variables defined by the project files can
be re-adjusted (for example FORCE_LIMITED_API).

## Command line CMake case

When building using the command line CMake binary, make sure to invoke it in
a separate build directory, and not in the root source directory.

Make sure you have the correct environment variables set up, as described in
the previous section.

The invocation would then look like:
```bash
mkdir build && cd build
cmake -DCMAKE_BUILD_TYPE=Release ..
# ninja
```
