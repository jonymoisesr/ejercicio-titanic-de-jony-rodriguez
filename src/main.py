from __future__ import annotations

from pathlib import Path

from src.analysis.dataset import TitanicDataset
from src.analysis.analyzer import TitanicAnalyzer
from src.analysis.visualization import TitanicVisualizer


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    data_path = project_root / "data" / "raw" / "titanic.csv"
    output_path = project_root / "reports" / "titanic_dashboard.html"

    dataset = TitanicDataset(data_path)
    analyzer = TitanicAnalyzer(dataset)
    visualizer = TitanicVisualizer(analyzer)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    visualizer.build_dashboard(output_path)
    print(f"Dashboard guardado en: {output_path}")


if __name__ == "__main__":
    main()
