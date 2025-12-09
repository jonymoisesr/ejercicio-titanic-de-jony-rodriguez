from __future__ import annotations

from pathlib import Path

import polars as pl
from bokeh.io import output_file, save
from bokeh.layouts import column
from bokeh.models import ColumnDataSource, HoverTool, NumeralTickFormatter
from bokeh.palettes import Category10
from bokeh.plotting import figure

from .analyzer import TitanicAnalyzer


class TitanicVisualizer:
    """Build required Bokeh charts and export to a single HTML file."""

    def __init__(self, analyzer: TitanicAnalyzer) -> None:
        self.analyzer = analyzer
        self._width = 820
        self._bg = "#f8f9fb"
        self._palette = Category10

    def _style_plot(self, p: figure) -> figure:
        p.width = self._width
        p.toolbar_location = "above"
        p.background_fill_color = self._bg
        p.border_fill_color = None
        p.outline_line_color = "#e0e6ed"
        p.title.text_font_size = "14pt"
        p.xaxis.major_label_text_font_size = "10pt"
        p.yaxis.major_label_text_font_size = "10pt"
        return p

    def _pie_survival(self) -> figure:
        data = self.analyzer.survival_breakdown()
        total = float(data["count"].sum())

        angles = (data["count"] / total * 2 * 3.14159).to_list()
        colors = self._palette[10][: len(angles)]
        labels = data["label"].to_list()

        starts = []
        ends = []
        current = 0.0
        for angle in angles:
            starts.append(current)
            ends.append(current + angle)
            current += angle

        source = ColumnDataSource(
            dict(
                start=starts,
                end=ends,
                color=colors,
                label=labels,
                count=data["count"].to_list(),
                pct=[round(c / total * 100, 1) for c in data["count"].to_list()],
            )
        )

        p = figure(height=420, title="Supervivencia", toolbar_location=None, tools="hover")
        p.annular_wedge(
            x=0,
            y=0,
            inner_radius=0.1,
            outer_radius=0.85,
            start_angle="start",
            end_angle="end",
            color="color",
            legend_field="label",
            source=source,
        )
        p.axis.visible = False
        p.grid.visible = False
        p.add_tools(HoverTool(tooltips=[("Estado", "@label"), ("Cantidad", "@count"), ("Porcentaje", "@pct%")]))
        return self._style_plot(p)

    def _age_histogram(self) -> figure:
        data = self.analyzer.age_histogram()
        source = ColumnDataSource(data.to_dict(as_series=False))
        p = figure(
            height=320,
            title="Histograma de edad (bins de 5 años)",
            x_axis_label="Edad",
            y_axis_label="Pasajeros",
            tools="pan,box_zoom,reset,save,hover",
        )
        p.vbar(x="bin_start", top="count", width=5, source=source, color=self._palette[10][2])
        p.hover.tooltips = [("Rango", "@bin_start{-}-@bin_end{+}"), ("Cantidad", "@count")]
        p.yaxis.formatter = NumeralTickFormatter(format="0")
        return self._style_plot(p)

    def _class_counts(self) -> figure:
        data = self.analyzer.class_counts()
        source = ColumnDataSource(data.to_dict(as_series=False))
        p = figure(
            height=300,
            x_range=["1", "2", "3"],
            title="Pasajeros por clase",
            y_axis_label="Cantidad",
            tools="pan,box_zoom,reset,save,hover",
        )
        p.vbar(x="Pclass", top="count", width=0.6, source=source, color=self._palette[3][0])
        p.hover.tooltips = [("Clase", "@Pclass"), ("Cantidad", "@count")]
        p.yaxis.formatter = NumeralTickFormatter(format="0")
        return self._style_plot(p)

    def _class_survival(self) -> figure:
        data = self.analyzer.class_survival_counts()
        p = figure(
            height=320,
            x_range=["1", "2", "3"],
            title="Supervivientes/Fallecidos por clase",
            y_axis_label="Cantidad",
            tools="pan,box_zoom,reset,save,hover",
        )
        colors = {
            "Superviviente": self._palette[3][1],
            "Fallecido": self._palette[3][2],
        }
        for label, color in colors.items():
            subset = data.filter(pl.col("label") == label)
            if subset.height == 0:
                continue
            sub_source = ColumnDataSource(subset.to_dict(as_series=False))
            p.vbar(x="Pclass", top="count", width=0.3, source=sub_source, color=color, legend_label=label)
        p.legend.location = "top_right"
        p.legend.title = "Estado"
        p.hover.tooltips = [("Clase", "@Pclass"), ("Estado", "@label"), ("Cantidad", "@count")]
        p.yaxis.formatter = NumeralTickFormatter(format="0")
        return self._style_plot(p)

    def _class_stacked(self) -> figure:
        data = self.analyzer.class_survival_pivot()
        source = ColumnDataSource(data.to_dict(as_series=False))
        labels = [c for c in source.column_names if c != "Pclass"]
        colors = self._palette[max(3, len(labels))][: len(labels)]
        p = figure(
            height=320,
            x_range=["1", "2", "3"],
            title="Totales por clase (apilado)",
            y_axis_label="Cantidad",
            tools="pan,box_zoom,reset,save,hover",
        )
        p.vbar_stack(labels, x="Pclass", width=0.6, color=colors, source=source, legend_label=labels)
        p.legend.location = "top_right"
        p.hover.tooltips = [("Clase", "@Pclass"), ("Estado", "$name"), ("Cantidad", "@$name")]
        p.yaxis.formatter = NumeralTickFormatter(format="0")
        return self._style_plot(p)

    def build_dashboard(self, output_path: Path) -> Path:
        charts = [
            self._pie_survival(),
            self._age_histogram(),
            self._class_counts(),
            self._class_survival(),
            self._class_stacked(),
        ]
        output_file(output_path)
        save(column(*charts, sizing_mode="scale_width", width=self._width))
        return output_path
