from __future__ import annotations

from pathlib import Path
import polars as pl


class TitanicDataset:
    """Load and lightly clean the Titanic CSV using Polars."""

    def __init__(self, csv_path: str | Path = "data/raw/titanic.csv") -> None:
        self.csv_path = Path(csv_path)
        if not self.csv_path.exists():
            raise FileNotFoundError(f"No se encontró el archivo: {self.csv_path}")
        self._frame: pl.DataFrame | None = None

    def load(self) -> pl.DataFrame:
        """Read the CSV and standardize core columns."""
        df = pl.read_csv(self.csv_path)

        transforms: list[pl.Expr] = []
        if "Survived" in df.columns:
            transforms.append(pl.col("Survived").cast(pl.Int8, strict=False))
        if "Pclass" in df.columns:
            transforms.append(pl.col("Pclass").cast(pl.Int8, strict=False))
        if "Age" in df.columns:
            transforms.append(pl.col("Age").cast(pl.Float64, strict=False))
        if "Sex" in df.columns:
            transforms.append(pl.col("Sex").str.to_lowercase().str.strip_chars())
        if "Embarked" in df.columns:
            transforms.append(pl.col("Embarked").fill_null("Unknown").str.strip_chars())

        if transforms:
            df = df.with_columns(transforms)

        if "Age" in df.columns:
            median_age = df.select(pl.col("Age").median()).item()
            if median_age is not None:
                df = df.with_columns(pl.col("Age").fill_null(pl.lit(float(median_age))))

        self._frame = df
        return df

    @property
    def frame(self) -> pl.DataFrame:
        """Return the cached frame or load it lazily."""
        if self._frame is None:
            return self.load()
        return self._frame
