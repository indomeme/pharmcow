from __future__ import annotations

import gzip
from pathlib import Path

import pysam


def write_vcf(
    path: Path,
    genotypes: tuple[str, ...] = ("0|1",),
    *,
    samples: tuple[str, ...] = ("S1",),
    bgzip: bool = True,
    index: bool = True,
    reference: str | None = "GRCh38",
    empty: bool = False,
    include_chr1: bool = True,
) -> Path:
    """Create a tiny VCF; genotypes must have one entry per sample."""
    if len(genotypes) != len(samples):
        raise ValueError("genotypes and samples must have the same length")

    header_lines = ["##fileformat=VCFv4.2"]
    if reference:
        header_lines.append(f"##reference={reference}")
    if include_chr1:
        header_lines.append("##contig=<ID=chr1,length=248956422>")
    header_lines.extend(
        [
            "##contig=<ID=chr10,length=133797422>",
            "##contig=<ID=chr22,length=50818468>",
            '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
            "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t" + "\t".join(samples),
        ]
    )
    lines = ["\n".join(header_lines) + "\n"]
    if not empty:
        lines.append("chr10\t94762700\t.\tC\tT\t.\tPASS\t.\tGT\t" + "\t".join(genotypes) + "\n")
        lines.append("chr22\t42152000\t.\tA\tG\t.\tPASS\t.\tGT\t" + "\t".join(genotypes) + "\n")

    path.parent.mkdir(parents=True, exist_ok=True)
    plain = path.with_name(path.name.removesuffix(".gz"))
    plain.write_text("".join(lines), encoding="utf-8")

    if bgzip:
        pysam.tabix_compress(str(plain), str(path), force=True)
        plain.unlink()
        if index:
            pysam.tabix_index(str(path), preset="vcf", force=True)
    else:
        with gzip.open(path, "wb") as handle:
            handle.write(plain.read_bytes())
        plain.unlink()

    return path


def write_cyp4f2_vcf(path: Path, genotype: str = "0|1") -> Path:
    """Tiny CYP4F2 GRCh38 VCF used to exercise the pypgx adapter."""
    lines = [
        "##fileformat=VCFv4.2",
        "##reference=GRCh38",
        "##contig=<ID=19,length=58617616>",
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\tA",
        f"19\t15897578\t.\tA\tC\t.\t.\t.\tGT\t{genotype}",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    plain = path.with_name(path.name.removesuffix(".gz"))
    plain.write_text("\n".join(lines), encoding="utf-8")
    pysam.tabix_compress(str(plain), str(path), force=True)
    plain.unlink()
    pysam.tabix_index(str(path), preset="vcf", force=True)
    return path
