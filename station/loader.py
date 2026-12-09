"""Load a station system and its declared companion files.

Shared by the game bridge (``app/bridge.py``) and the mission self-checks
(``missions/_support.py``). Standard library only.

Each load compiles the declared files straight from their UTF-8 source (no
bytecode cache, so an edit is seen even if size and timestamp are unchanged)
into a fresh, uniquely named package. A system module can import a declared
companion with a relative import, for example::

    from .docking_policy import can_dock

``sys.path`` is never modified and undeclared files cannot be imported, so
the starter and reference directories never mix.
"""

from __future__ import annotations

import importlib.machinery
import re
import sys
import types
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Iterable, Iterator

_BASENAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*\.py$")


def check_basename(filename: str) -> str:
    """Return ``filename`` if it is a plain ``name.py`` basename, else raise ValueError."""
    if not isinstance(filename, str) or not _BASENAME.match(filename):
        raise ValueError(f"Not an allowed station file name: {filename!r}")
    return filename


def load(systems_dir: str | Path, main: str, files: Iterable[str] = ()) -> types.ModuleType:
    """Execute ``main`` (and declared companions first) and return the main module.

    The modules stay registered in ``sys.modules`` under a unique package so
    the returned functions keep working; use :func:`loaded` to clean up.
    """
    directory = Path(systems_dir)
    names = [check_basename(main)]
    for name in files:
        if check_basename(name) not in names:
            names.append(name)
    for name in names:
        if not (directory / name).is_file():
            raise FileNotFoundError(f"{name} not found in {directory}")

    package_name = f"_lab_eval_{uuid.uuid4().hex}"
    package = types.ModuleType(package_name)
    package.__path__ = []  # a package, but nothing is importable from disk
    package.__spec__ = importlib.machinery.ModuleSpec(package_name, None, is_package=True)
    sys.modules[package_name] = package
    try:
        # Companions first, so the main module can import them.
        for name in names[1:] + names[:1]:
            _execute(package_name, directory / name)
    except BaseException:
        release(package_name)
        raise
    return sys.modules[f"{package_name}.{Path(main).stem}"]


@contextmanager
def loaded(systems_dir: str | Path, main: str, files: Iterable[str] = ()) -> Iterator[types.ModuleType]:
    """Like :func:`load`, removing the namespace when the block ends or raises."""
    module = load(systems_dir, main, files)
    try:
        yield module
    finally:
        release(module.__package__)


def release(package_name: str) -> None:
    """Forget every module of one evaluation namespace."""
    prefix = f"{package_name}."
    for key in [k for k in sys.modules if k == package_name or k.startswith(prefix)]:
        sys.modules.pop(key, None)


def _execute(package_name: str, path: Path) -> None:
    qualname = f"{package_name}.{path.stem}"
    source = path.read_text(encoding="utf-8-sig")
    code = compile(source, str(path), "exec", dont_inherit=True)
    module = types.ModuleType(qualname)
    module.__file__ = str(path)
    module.__package__ = package_name
    module.__spec__ = importlib.machinery.ModuleSpec(qualname, None, origin=str(path))
    sys.modules[qualname] = module
    exec(code, module.__dict__)
