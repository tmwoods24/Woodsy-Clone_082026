# utils/export.py
from __future__ import annotations

import subprocess
from pathlib import Path


def md_to_docx_with_pandoc(
    md_path: str | Path,
    docx_path: str | Path | None = None,
    *,
    reference_doc: str | Path | None = None,
    add_toc: bool = False,
) -> str:
    """
    Convert a Markdown file to a Word .docx using Pandoc.

    Args:
        md_path: Path to the input .md file.
        docx_path: Optional output .docx path. If None, uses same name as md_path with .docx suffix.
        reference_doc: Optional .docx template to control styles (Pandoc --reference-doc).
        add_toc: If True, adds a table of contents.

    Returns:
        The absolute path to the created .docx file.

    Raises:
        FileNotFoundError: if the input markdown does not exist.
        RuntimeError: if pandoc is not installed / not on PATH.
        subprocess.CalledProcessError: if pandoc fails to convert.
    """
    md_path = Path(md_path)
    if not md_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")

    md_abs = md_path.resolve()

    if docx_path is None:
        docx_path = md_abs.with_suffix(".docx")

    docx_abs = Path(docx_path).resolve()
    docx_abs.parent.mkdir(parents=True, exist_ok=True)

    # Ensure pandoc exists
    try:
        subprocess.run(["pandoc", "--version"], check=True, capture_output=True, text=True)
    except FileNotFoundError as e:
        raise RuntimeError(
            "Pandoc is not installed or not on PATH. Install it and make sure `pandoc --version` works."
        ) from e

    cmd: list[str] = [
        "pandoc",
        str(md_abs),
        "-o",
        str(docx_abs),
        "--from=markdown",
        "--to=docx",
    ]

    if reference_doc is not None:
        cmd.append(f"--reference-doc={Path(reference_doc).resolve()}")

    if add_toc:
        cmd.extend(["--toc", "--toc-depth=2"])

    subprocess.run(cmd, check=True)
    return str(docx_abs)
