from __future__ import annotations

from typing import Iterable
import polars as pl

from .dataset import TitanicDataset


class TitanicAnalyzer:
    """Provide reusable aggregations on the Titanic dataset."""

    def __init__(self, dataset: TitanicDataset) -> None:
        self.dataset = dataset
        self.df = dataset.frame

    def survival_breakdown(self) -> pl.DataFrame:
        return (
            self.df.group_by("Survived")
            .agg(pl.len().alias("count"))
            .with_columns(
                pl.when(pl.col("Survived") == 1)
                .then(pl.lit("Superviviente"))
                .otherwise(pl.lit("Fallecido"))
                .alias("label")
            )
            .sort("Survived")
        )

    def age_histogram(self, *, bin_width: int = 5, max_age: int | None = None) -> pl.DataFrame:
        frame = self.df
        if max_age is not None:
            frame = frame.filter(pl.col("Age") <= max_age)

        binned = (
            frame.filter(pl.col("Age").is_not_null())
            .with_columns((pl.col("Age") // bin_width * bin_width).alias("bin_start"))
            .group_by("bin_start")
            .agg(pl.len().alias("count"))
            .sort("bin_start")
            .with_columns(
                (pl.col("bin_start") + bin_width).alias("bin_end"),
                pl.format(
                    "{}-{}", pl.col("bin_start"), pl.col("bin_start") + bin_width
                ).alias("label"),
            )
        )
        return binned

    def class_counts(self) -> pl.DataFrame:
        return (
            self.df.group_by("Pclass")
            .agg(pl.len().alias("count"))
            .sort("Pclass")
            .with_columns(pl.col("Pclass").cast(pl.Utf8))
        )

    def class_survival_counts(self) -> pl.DataFrame:
        return (
            self.df.group_by(["Pclass", "Survived"])
            .agg(pl.len().alias("count"))
            .sort(["Pclass", "Survived"])
            .with_columns(
                pl.col("Pclass").cast(pl.Utf8),
                pl.when(pl.col("Survived") == 1)
                .then(pl.lit("Superviviente"))
                .otherwise(pl.lit("Fallecido"))
                .alias("label"),
            )
        )

    def class_survival_pivot(self) -> pl.DataFrame:
        grouped = self.class_survival_counts()
        return grouped.pivot(index="Pclass", columns="label", values="count").fill_null(0)

    def ensure_labels(self, labels: Iterable[str]) -> list[str]:
        return list(labels)
