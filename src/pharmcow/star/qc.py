from __future__ import annotations

import contextlib
import gzip
import subprocess
from dataclasses import dataclass
from pathlib import Path

import pysam

from pharmcow.catalogs.panels import Panel
from pharmcow.errors import PharmcowError
from pharmcow.settings import settings

_GRCH38_CHR1 = 248_956_422
_GRCH37_CHR1 = 249_250_621


@dataclass(frozen=True)
class QcResult:
    assembly: str
    samples: tuple[str, ...]
    panel: Panel


def _is_bgzf(path: Path) -> bool:
    with path.open("rb") as handle:
        header = handle.read(18)
    return header[:4] == b"\x1f\x8b\x08\x04" and header[12:16] == b"BC\x02\x00"


def _ensure_index(vcf_path: Path, explicit_index: Path | None) -> None:
    candidates = [Path(f"{vcf_path}.tbi"), Path(f"{vcf_path}.csi")]
    if explicit_index is not None:
        candidates.append(explicit_index)

    if any(path.exists() and path.stat().st_size > 0 for path in candidates):
        return

    try:
        pysam.tabix_index(str(vcf_path), preset="vcf", force=False)
    except Exception as exc:
        raise PharmcowError(
            "INPUT_NO_INDEX",
            "VCF must be bgzipped and have a .tbi/.csi index.",
        ) from exc

    if not any(path.exists() for path in candidates):
        raise PharmcowError(
            "INPUT_NO_INDEX",
            "VCF must be bgzipped and have a .tbi/.csi index.",
        )


def _raw_header(vcf_path: Path) -> tuple[list[str], list[int]]:
    """Read ##reference lines and chr1 lengths without relying on pysam."""
    references: list[str] = []
    chr1_lengths: list[int] = []
    with (
        contextlib.suppress(OSError),
        gzip.open(vcf_path, "rt", encoding="utf-8", errors="replace") as handle,
    ):
        for line in handle:
            if line.startswith("#CHROM"):
                break
            if line.startswith("##reference="):
                references.append(line.split("=", 1)[1].strip())
            elif line.startswith("##contig=") and ("ID=chr1," in line or "ID=1," in line):
                for part in line.strip().strip("<>").split(","):
                    if part.startswith("length="):
                        with contextlib.suppress(ValueError):
                            chr1_lengths.append(int(part.split("=", 1)[1]))
    return references, chr1_lengths


def _detect_assembly(header: pysam.VariantHeader, vcf_path: Path) -> str:
    for name in ("chr1", "1"):
        contig = header.contigs.get(name)
        length = getattr(contig, "length", None)
        if length == _GRCH38_CHR1:
            return "GRCh38"
        if length == _GRCH37_CHR1:
            return "GRCh37"

    references, raw_chr1_lengths = _raw_header(vcf_path)
    for length in raw_chr1_lengths:
        if length == _GRCH38_CHR1:
            return "GRCh38"
        if length == _GRCH37_CHR1:
            return "GRCh37"

    text = " ".join(references).lower()
    if any(token in text for token in ("grch38", "hg38", "ncbi38", "ncbi(38)")):
        return "GRCh38"
    if any(token in text for token in ("grch37", "hg19", "ncbi37", "ncbi(37)", "g1k_v37", "b37")):
        return "GRCh37"
    raise PharmcowError(
        "ASSEMBLY_UNKNOWN",
        "Could not detect GRCh37/GRCh38; choose an assembly explicitly.",
    )


def _scan_genotypes(vcf_path: Path) -> None:
    try:
        process = subprocess.Popen(
            ["bcftools", "query", "-f", "[%GT\\n]", str(vcf_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
    except FileNotFoundError as exc:
        raise PharmcowError("TOOL_FAILED", "bcftools is not available.") from exc

    assert process.stdout is not None
    for line in process.stdout:
        genotype = line.strip()
        if not genotype:
            continue
        if "." in genotype:
            process.kill()
            process.wait()
            raise PharmcowError(
                "INPUT_MISSING",
                "VCF contains missing genotypes (./.); impute or filter them first.",
            )
        if "/" in genotype:
            process.kill()
            process.wait()
            raise PharmcowError(
                "INPUT_UNPHASED",
                "VCF is not fully phased; phase it before upload.",
            )

    _, stderr = process.communicate()
    if process.returncode != 0:
        raise PharmcowError("TOOL_FAILED", f"bcftools failed: {stderr.strip()}")


def validate_vcf(
    vcf_path: Path,
    panel: Panel,
    *,
    assembly: str = "auto",
    explicit_index: Path | None = None,
) -> QcResult:
    vcf_path = Path(vcf_path)
    if not vcf_path.exists() or vcf_path.stat().st_size == 0:
        raise PharmcowError("INPUT_INVALID_VCF", "VCF file is missing or empty.")
    if vcf_path.suffix == ".gz" and not _is_bgzf(vcf_path):
        raise PharmcowError(
            "INPUT_NO_INDEX",
            "VCF must be bgzipped; plain gzip cannot be indexed.",
        )

    try:
        variant_file = pysam.VariantFile(str(vcf_path))
    except Exception as exc:
        raise PharmcowError("INPUT_INVALID_VCF", "Could not read VCF header.") from exc

    try:
        samples = tuple(variant_file.header.samples)
        if not samples:
            raise PharmcowError("INPUT_INVALID_VCF", "VCF contains no samples.")
        if len(samples) > settings.max_samples:
            raise PharmcowError(
                "INPUT_TOO_MANY_SAMPLES",
                f"At most {settings.max_samples} samples are supported per run.",
            )
        if next(variant_file, None) is None:
            raise PharmcowError("INPUT_EMPTY", "VCF contains no variants.")

        detected = (
            assembly if assembly != "auto" else _detect_assembly(variant_file.header, vcf_path)
        )
        if detected not in {"GRCh37", "GRCh38"}:
            raise PharmcowError("ASSEMBLY_UNKNOWN", "Assembly must be GRCh37 or GRCh38.")
    finally:
        variant_file.close()

    _ensure_index(vcf_path, explicit_index)
    _scan_genotypes(vcf_path)
    return QcResult(assembly=detected, samples=samples, panel=panel)
