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

import importlib
import importlib.abc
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
    _ensure_finder()
    _DECLARED[package_name] = {Path(name).stem: directory / name for name in names}
    sys.modules[package_name] = package
    try:
        # Companions first; any declaration order works because a relative
        # import of a declared companion loads it on demand.
        for name in names[1:] + names[:1]:
            importlib.import_module(f"{package_name}.{Path(name).stem}")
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
    _DECLARED.pop(package_name, None)
    prefix = f"{package_name}."
    # list() snapshots the keys atomically; other threads may import meanwhile.
    for key in [k for k in list(sys.modules) if k == package_name or k.startswith(prefix)]:
        sys.modules.pop(key, None)


# package name -> {module stem -> declared file}
_DECLARED: dict[str, dict[str, Path]] = {}


class _DeclaredFiles(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Find only files declared for a live ``_lab_eval_`` namespace."""

    def find_spec(self, fullname, path=None, target=None):
        package_name, _, stem = fullname.rpartition(".")
        file = _DECLARED.get(package_name, {}).get(stem)
        if file is None:
            return None
        return importlib.machinery.ModuleSpec(fullname, self, origin=str(file))

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        path = Path(module.__spec__.origin)
        module.__file__ = str(path)
        source = path.read_text(encoding="utf-8-sig")
        exec(compile(source, str(path), "exec", dont_inherit=True), module.__dict__)


_FINDER = _DeclaredFiles()


def _ensure_finder() -> None:
    if _FINDER not in sys.meta_path:
        sys.meta_path.insert(0, _FINDER)