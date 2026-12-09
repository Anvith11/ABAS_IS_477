# Chicago Traffic Safety Project Workflow

The reproducible pipeline uses the three frozen Git LFS snapshots, not optional live downloads. Study period: 2019–2023. The selected primary resolution is a 500 m grid-month; address-block-month is a comparison. See [integration methodology](integration.md) and [acquisition documentation](DATA_REPRODUCIBILITY.md).

```mermaid
flowchart TD
 A[Git LFS frozen inputs] --> B[SHA-256 verification]
 B --> C[Data quality assessment]
 C --> D[Cleaning]
 D --> E[Cleaning validation]
 E --> F[Aggregate each source by location and month]
 F --> G[Full outer join]
 G --> H[Independent integration validation]
 H --> J[Optional grid sensitivity comparison]
 H --> I[Analysis: analysis.py]
 J --> K[resolution_comparison.py]
 I --> K
 K --> L[Figures: visualization.py]
```

| Stage | Script | Output |
|---|---|---|
| Integrity | `check_integrity.py --verify` | Verified frozen CSVs |
| Quality | `data_quality.py` | Four quality reports in `reports/quality/` |
| Cleaning | `data_cleaning.py` | cleaned_data/ and cleaning report |
| Validation | `validate_cleaning.py`, `inspect_camera_keys.py` | Cleaning and camera key reports |
| Integration | `data_integration.py` and `--grain grid-month` | Two integrated CSVs and quality JSONs |
| Post-integration | `validate_integration.py` | validation JSONs |
| Sensitivity | `sensitivity_analysis.py` | Alternative grid outputs and comparison CSV |
| Analysis | `analysis.py`, `resolution_comparison.py` | Tables in `results/tables/` ([methods](analysis.md)) |
| Visualization | `visualization.py` | Figures in `results/figures/` |

From repository root, install Git LFS, run `git lfs pull`, then `python -m pip install -r requirements.txt` and `python script/run_all.py`. Add `--sensitivity` for alternative grid sizes. The runner stops on failed stages and ends with analysis and figure generation. Do not overwrite frozen inputs with live exports. Missing camera observations are not zero violations.

Generated evidence is organized under [reports](../reports/): quality, cleaning, integration, validation and sensitivity.
