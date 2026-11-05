# References & source index

- **Ngày truy cập:** 2026-11-05
- **Mục đích:** tra cứu nhanh nguồn đã dùng khi viết đồ án; không phải danh mục tham khảo cuối cùng.
- **Lưu ý:** URL có thể thay đổi; kiểm tra lại trước khi nộp. Các link chính đã kiểm tra HTTP 200 ngày 2026-11-05 (một số DOI trả 403 do publisher, nhưng DOI hợp lệ). Các số liệu đếm từ package có thể khác theo version — luôn ghi version khi trích dẫn.

---

## 1. Nguồn nội bộ

| Tài liệu | Dùng cho |
|---|---|
| `PGNV - Nguyễn Anh Tuấn - 20204930.xlsx` | Mẫu DATN, mục 3–4 (mục tiêu, work package) |
| [docs/PLAN.md](PLAN.md) | Scope, WP, milestone, metrics, risks |
| [docs/product/prd.md](product/prd.md) | Yêu cầu, use case, acceptance, error codes |
| [docs/domain/pgx.md](domain/pgx.md) | Star allele, haplotype/diplotype, phenotype, CPIC, pypgx, giới hạn |
| [docs/domain/vcf-input.md](domain/vcf-input.md) | Điều kiện VCF, QC gate, lỗi đầu vào |
| [docs/contracts/panel-catalog.md](contracts/panel-catalog.md) | Panel antidepressants, schema dược chất/gene |
| [docs/README.md](README.md) | Mục lục docs |

---

## 2. pypgx / PyPGx

| Nguồn | Link | Dùng cho |
|---|---|---|
| pypgx documentation | <https://pypgx.readthedocs.io/> | API/CLI, `run-chip-pipeline`, import VCF, tables |
| PyPI 0.27.0 | <https://pypi.org/project/pypgx/0.27.0/> | Version pin, metadata, wheel |
| GitHub | <https://github.com/sbslee/pypgx> | Source, issue, release |

### Số liệu đếm từ pypgx 0.27.0

Đếm trực tiếp từ các CSV trong wheel (`pypgx/api/data/`):

| Bảng / số liệu | Giá trị | Ghi chú |
|---|---|---|
| `recommendation-table.csv` | 724 dòng | Dùng `get_recommendation()` |
| `cpic-table.csv` | 518 dòng | CPIC level, guideline, PMID |
| `phenotype-table.csv` | 74 dòng | Phenotype + risk |
| `diplotype-table.csv` | 23.301 dòng | Diplotype → phenotype |
| Unique drugs trong recommendation table | **59** | Dùng cho phạm vi dược chất |
| Unique drugs trong cpic table | **293** | Metadata gene–drug |
| Số gene pypgx hỗ trợ | **88** | Theo package/docs 0.27.0 |

> Các con số này là quan sát tại 0.27.0, không phải cam kết của upstream. Khi viết đồ án nên ghi: “pypgx 0.27.0, đếm từ wheel ngày 2026-11-05”.

### Nguồn dữ liệu dược chất

Thông tin dược chất trong app lấy **trực tiếp từ các CSV public đi kèm pypgx 0.27.0**, không phải database tự dựng:

| File trong wheel | Nội dung dùng |
|---|---|
| `pypgx/api/data/recommendation-table.csv` | Tên dược chất (`Drug`), gene, phenotype, **text khuyến nghị** |
| `pypgx/api/data/cpic-table.csv` | Gene–drug, `CPICLevel`, `Guideline` URL, `PMID`, `PharmGKBLevel` |

Cột của `recommendation-table.csv`: `Drug, Gene1, Phenotype1, Gene2, Phenotype2, Recommendation` (724 dòng).
Cột của `cpic-table.csv`: `Gene, Drug, RxNorm, ATC, Guideline, CPICLevel, CPICLevelStatus, PharmGKBLevel, FDALabel, PMID` (518 dòng).

**Panel 12 dược chất trầm cảm** là lựa chọn của đồ án, không phải danh sách có sẵn của pypgx/CPIC:

- Lọc từ 59 dược chất có recommendation.
- Chọn các thuốc thuộc SSRI/TCA có gene `CYP2D6`/`CYP2C19`.
- Tên dược chất khớp cột `Drug` của pypgx.
- Nhãn nhóm `SSRI`/`TCA` do đồ án gán; pypgx không phân nhóm này.
- CPIC level/guideline lấy từ `cpic-table.csv`.

Cách kiểm tra lại:

```python
import pypgx

rec = pypgx.load_recommendation_table()
cpic = pypgx.load_cpic_table()
print(rec.columns.tolist())
print(rec["Drug"].nunique())       # 59
print(cpic["Drug"].nunique())      # 293
print(rec[rec["Drug"].isin(["citalopram", "amitriptyline"])])
```

Hoặc đọc trực tiếp file trong package:

```bash
python -c "import pypgx, pathlib; print(pathlib.Path(pypgx.__file__).parent / 'api' / 'data')"
```

---

## 3. CPIC / PharmGKB / PGx domain

| Nguồn | Link | Dùng cho |
|---|---|---|
| CPIC | <https://cpicpgx.org/> | Guideline, gene–drug pairs |
| CPIC guidelines | <https://cpicpgx.org/guidelines/> | CPIC level, recommendation |
| CPIC API | <https://api.cpicpgx.org/> | Dữ liệu guideline/pair (nếu cần) |
| PharmGKB | <https://www.pharmgkb.org/> | Evidence, drug labels, pathway |
| CPIC level definitions | <https://cpicpgx.org/guidelines/> | Giải thích level A–D |
| CPIC paper | <https://doi.org/10.1038/clpt.2010.279> | Relling & Klein 2011, giới thiệu CPIC |
| PharmGKB paper | <https://doi.org/10.1002/cpt.2350> | Whirl-Carrillo et al. 2021; kiểm tra lại trước khi cite |

### Công cụ PGx khác (so sánh)

| Công cụ | Link | Ghi chú |
|---|---|---|
| PharmCAT | <https://pharmcat.org/> | Java, guideline-based; tham khảo |
| Aldy | <https://github.com/0xTCG/aldy> | Allele caller cho WGS |

---

## 4. VCF / variant tools

| Nguồn | Link | Dùng cho |
|---|---|---|
| VCF spec 4.3 | <https://samtools.github.io/hts-specs/VCFv4.3.pdf> | Cột REF/ALT/GT, phasing |
| hts-specs | <https://samtools.github.io/hts-specs/> | Spec tổng hợp |
| bcftools | <https://samtools.github.io/bcftools/bcftools.html> | `query`, `view`, `index`, QC |
| bcftools paper | <https://doi.org/10.1093/gigascience/giab008> | Danecek et al. 2021 |
| pysam | <https://pysam.readthedocs.io/> | Đọc VCF, tạo index |
| GRCh38 | <https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000001405.40/> | Contig length/reference |
| GRCh37 | <https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_000001405.25/> | Contig length/reference |

---

## 5. Stack web / hạ tầng

| Thành phần | Link | Dùng cho |
|---|---|---|
| Python 3.12 | <https://docs.python.org/3.12/> | Runtime |
| FastAPI | <https://fastapi.tiangolo.com/> | Web API |
| Jinja2 | <https://jinja.palletsprojects.com/> | Template report |
| htmx | <https://htmx.org/docs/> | UI không cần SPA |
| SQLAlchemy 2 | <https://docs.sqlalchemy.org/en/20/> | ORM, SQLite/Postgres |
| SQLite WAL | <https://www.sqlite.org/wal.html> | Concurrency cho MVP |
| PostgreSQL | <https://www.postgresql.org/docs/> | Production option |
| psycopg 3 | <https://www.psycopg.org/psycopg3/docs/> | Driver Postgres |
| WeasyPrint | <https://doc.courtbouillon.org/weasyprint/stable/> | HTML → PDF |
| uv | <https://docs.astral.sh/uv/> | Quản lý môi trường/deps |
| Ruff | <https://docs.astral.sh/ruff/> | Lint/format |
| pytest | <https://docs.pytest.org/> | Test |
| pandas | <https://pandas.pydata.org/docs/> | pypgx dependency; pin <3 |
| Docker | <https://docs.docker.com/> | Đóng gói |

---

## 6. Bảng “claim → nguồn”

| Claim / thông tin | Nguồn chính |
|---|---|
| VCF phải bgzip + index + fully phased | VCF spec + pypgx docs + `docs/domain/vcf-input.md` |
| pypgx bỏ qua Beagle khi VCF đã phased | pypgx docs / thực nghiệm |
| pypgx 0.27 lỗi với pandas 3 | Quan sát cục bộ (chưa có link issue công khai); pin `pandas<3` |
| 58 gene của sản phẩm | `docs/domain/pgx.md` §6 |
| 59 dược chất có recommendation | Đếm từ wheel 0.27.0 |
| 293 dược chất trong cpic table | Đếm từ wheel 0.27.0 |
| 12 dược chất panel trầm cảm | `docs/contracts/panel-catalog.md` + recommendation table |
| CPIC level A–D | CPIC guidelines |
| Không dùng cho lâm sàng | Phạm vi đồ án; CPIC/pypgx cũng là research tools |
| SQLite → Postgres chỉ đổi URL | SQLAlchemy + `docs/PLAN.md` |

---

## 7. Cách trích dẫn gợi ý

### Trong text

- “pypgx 0.27.0 (Lee, 2026)” hoặc “PyPGx v0.27.0”.
- “CPIC guidelines (CPIC, 2026)”.
- “VCF format (Danecek et al., 2011)”.
- “bcftools (Danecek et al., 2021)”.
- Với dữ liệu đếm: “pypgx 0.27.0, đếm từ `recommendation-table.csv` ngày 2026-11-05”.

### BibTeX mẫu

```bibtex
@misc{pypgx027,
  author       = {Lee, Seung-been Steven},
  title        = {PyPGx: Pharmacogenomics star-allele caller},
  year         = {2026},
  version      = {0.27.0},
  url          = {https://github.com/sbslee/pypgx}
}

@misc{cpic,
  author       = {{Clinical Pharmacogenetics Implementation Consortium}},
  title        = {CPIC Guidelines},
  year         = {2026},
  url          = {https://cpicpgx.org/guidelines/},
  note         = {Truy cập 2026-11-05}
}

@misc{pharmgkb,
  author       = {{PharmGKB}},
  title        = {PharmGKB: The Pharmacogenomics Knowledgebase},
  year         = {2026},
  url          = {https://www.pharmgkb.org/},
  note         = {Truy cập 2026-11-05}
}

@article{danecek2011vcf,
  author  = {Danecek, Petr and Auton, Adam and Abecasis, Goncalo and others},
  title   = {The variant call format and VCFtools},
  journal = {Bioinformatics},
  volume  = {27},
  number  = {15},
  pages   = {2156--2158},
  year    = {2011},
  doi     = {10.1093/bioinformatics/btr330}
}

@article{danecek2021bcftools,
  author  = {Danecek, Petr and Bonfield, James K. and Liddle, Jennifer and others},
  title   = {Twelve years of SAMtools and BCFtools},
  journal = {GigaScience},
  volume  = {10},
  number  = {2},
  pages   = {giab008},
  year    = {2021},
  doi     = {10.1093/gigascience/giab008}
}

@misc{fastapi,
  author = {Ram{\'i}rez, Sebasti{\'a}n},
  title  = {FastAPI},
  year   = {2026},
  url    = {https://fastapi.tiangolo.com/}
}

@misc{htmx,
  title = {htmx},
  year  = {2026},
  url   = {https://htmx.org/docs/}
}

@misc{weasyprint,
  title = {WeasyPrint},
  year  = {2026},
  url   = {https://doc.courtbouillon.org/weasyprint/stable/}
}

@misc{sqlalchemy,
  title = {SQLAlchemy Documentation},
  year  = {2026},
  url   = {https://docs.sqlalchemy.org/en/20/}
}

@misc{uv,
  title = {uv documentation},
  year  = {2026},
  url   = {https://docs.astral.sh/uv/}
}

@misc{ruff,
  title = {Ruff documentation},
  year  = {2026},
  url   = {https://docs.astral.sh/ruff/}
}
```

> Kiểm tra lại author/year/DOI trước khi đưa vào danh mục tham khảo chính thức; một số entry ở trên là gợi ý, không phải BibTeX đã kiểm chứng 100%.

---

## 8. Ghi chú khi viết đồ án

- Luôn ghi **version**: pypgx 0.27.0, panel catalog version, ngày truy cập.
- Phân biệt **public pypgx/CPIC** với dữ liệu/fork VN — không trộn.
- Không trích dẫn số liệu đếm mà không nói nguồn/version.
- Với claim “pypgx lỗi pandas 3”, nếu cần citation chính thức, tìm issue/release note trước; nếu không, ghi là “quan sát trong quá trình thử nghiệm”.
- Link nội bộ dùng relative link; link ngoài dùng URL đầy đủ.
