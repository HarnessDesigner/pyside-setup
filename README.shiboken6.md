# Shiboken6 module

> **Modified, unofficial build for free-threaded CPython 3.14**, maintained by
> HarnessDesigner and modified starting 2026-12-03. It is not provided, endorsed
> or supported by The Qt Company or the Qt Project. This version is distributed
> under the LGPL version 3. Changes, licenses and source code:
> <https://github.com/HarnessDesigner/pyside-setup/tree/free-threading>

The purpose of the **shiboken6 Python module**
is to access information related to the binding generation that could be used to integrate
C++ programs to Python, or even to get useful information to debug
an application.

Mostly the idea is to interact with Shiboken objects,
where one can check if it is valid, or if the generated Python wrapper
is invalid after the underlying C++ object has been destroyed.

More information on the available functions can be found
in our [official documentation](https://doc.qt.io/qtforpython/shiboken6/shibokenmodule.html)
