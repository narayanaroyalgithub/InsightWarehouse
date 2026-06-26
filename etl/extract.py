from __future__ import annotations

from pathlib import Path

import pandas as pd

from etl.config import RAW_FILES


def read_raw_tables(raw_data_dir: Path) -> dict[str, pd.DataFrame]:
    missing = [filename for filename in RAW_FILES.values() if not (raw_data_dir / filename).exists()]
    if missing:
        raise FileNotFoundError(
            f"Missing raw CSV file(s) in {raw_data_dir}: {', '.join(missing)}. "
            "Run scripts/prepare_data.py or copy the Olist CSV files into data/raw."
        )

    return {
        table_name: pd.read_csv(raw_data_dir / filename, low_memory=False)
        for table_name, filename in RAW_FILES.items()
    }

