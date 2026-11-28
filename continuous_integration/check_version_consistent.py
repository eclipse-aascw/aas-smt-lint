# SPDX-FileCopyrightText: 2025 aas-smt-lint AUTHORS
#
# SPDX-License-Identifier: MIT

"""Check that the version in ``pyproject.toml`` and ``__init__.py`` coincide."""

import ast
import pathlib
import sys

import tomli


def _read_init_version(path: pathlib.Path) -> str:
    """Read ``__version__`` from the given ``__init__.py`` without importing it."""
    module = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    for stmt in module.body:
        if not (
            isinstance(stmt, ast.Assign)
            and len(stmt.targets) == 1
            and isinstance(stmt.targets[0], ast.Name)
            and stmt.targets[0].id == "__version__"
        ):
            continue

        if isinstance(stmt.value, ast.Constant) and isinstance(stmt.value.value, str):
            return stmt.value.value

    raise RuntimeError(f"Could not find the __version__ string literal in {path}")


def main() -> None:
    """Execute the main routine."""
    # NOTE (mristin):
    # We read both files directly from the repository instead of importing the
    # package or reading its installed metadata, since an installed package might
    # be stale and report an outdated version.
    repo_root = pathlib.Path(__file__).resolve().parent.parent

    init_path = repo_root / "aas_smt_lint" / "__init__.py"
    init_version = _read_init_version(init_path)

    pyproject_path = repo_root / "pyproject.toml"
    with pyproject_path.open("rb") as fid:
        pyproject_toml_version = tomli.load(fid)["project"]["version"]

    if init_version != pyproject_toml_version:
        print(
            f"The version in {init_path} is: {init_version!r}, "
            f"but the version in {pyproject_path} is: {pyproject_toml_version!r}",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
