# Data Licensing, Attribution, and Ethical Use

## Original Data Sources

This project uses three publicly available datasets published by the City of Chicago through its official data portal.

| Dataset | Publisher | Source |
|---|---|---|
| Traffic Crashes – Crashes | City of Chicago | https://data.cityofchicago.org/d/85ca-t3if |
| Speed Camera Violations | City of Chicago | https://data.cityofchicago.org/d/hhkd-xvj4 |
| 311 Service Requests | City of Chicago | https://data.cityofchicago.org/d/v6vf-nfxy |

The original project snapshots were acquired on November 15, 2026. The 311 Service Requests dataset was manually filtered to requests assigned to the Chicago Department of Transportation.

## Source Data Terms

The original datasets are governed by the applicable City of Chicago Data Portal terms of use and any dataset-specific conditions.

Relevant policy resources include:

- [City of Chicago Data Portal](https://data.cityofchicago.org/)
- [City of Chicago Data Terms of Use](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html)
- [Chicago Open Data Executive Order, December 10, 2012](https://opendatapolicyhub.sunlightfoundation.com/collection/chicago-il-2012-12-10/)

The City's open-data policy provides public data for informational purposes without guarantees concerning accuracy, completeness, timeliness, or suitability for particular uses.

The project team does not claim ownership of the original source datasets or grant additional rights over them.

Public accessibility should not be interpreted as an unrestricted license. Users should review the applicable source terms before redistributing or reusing the datasets.

## Data Modification and Attribution

The project modifies the original datasets through:

- Address capitalization and whitespace standardization.
- Numerical formatting corrections.
- Temporal filtering to January 2019 through December 2023.
- Filtering to relevant infrastructure request categories.
- Duplicate handling.
- Geographic aggregation and spatial-temporal integration.
- Statistical analysis and visualization.

These modifications are documented in [integration.md](integration.md), [analysis.md](analysis.md), and the [main project report](../README.md).

The resulting datasets and findings are independent academic research outputs and are not official City of Chicago products.

## Software License

The original Python software developed by the project contributors is distributed under the [MIT License](../LICENSE).

The MIT License applies to the team's original software and does not replace the terms governing the City of Chicago source datasets or third-party software packages.

Third-party Python dependencies are listed in [requirements.txt](../requirements.txt) and remain subject to their respective licenses.

## Derived Datasets

The integrated datasets were generated from the original City of Chicago records through cleaning, filtering, aggregation, and integration.

The derived datasets retain attribution to the original publishers. Reuse and redistribution remain subject to applicable source-data conditions.

No separate unrestricted data license is asserted by the project team.

The structure and meaning of the integrated variables are documented in [data_dictionary.md](data_dictionary.md).

## Ethical Considerations

Although the original datasets are publicly accessible, their use requires consideration of geographic privacy, reporting bias, and unequal enforcement coverage.

The project aggregates individual records into geographic and monthly observations rather than presenting individual incidents as its primary research output.

Recorded speed-camera violations do not represent all speeding activity. Similarly, 311 requests do not represent every infrastructure problem.

Geographic differences may reflect reporting behavior, camera placement, traffic exposure, and other unmeasured factors.

The findings are intended to support further investigation rather than establish causal relationships or definitive judgments about individual neighborhoods.

## Disclaimer

The project uses modified data originating from the City of Chicago.

The City of Chicago does not endorse the project's methods, findings, or recommendations. The source data and derived analytical outputs may contain inaccuracies, omissions, and limitations.

Users are responsible for evaluating the suitability of these data and findings for their intended purposes.

## Citation and Attribution

Users should acknowledge the City of Chicago as the original data publisher and cite the project contributors when using the integrated datasets, software, or analytical findings.

See the [project references](../README.md#references) for complete dataset and software citations.

Machine-readable dataset information is available in [metadata.json](../metadata.json).