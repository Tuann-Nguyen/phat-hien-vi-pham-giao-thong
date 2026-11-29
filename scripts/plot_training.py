"""Plot recorded Ultralytics epochs without extrapolation or synthetic epoch zero."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path


def plot_training(results, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.ticker as ticker

    results, output = Path(results), Path(output)
    with results.open(encoding="utf-8-sig", newline="") as file:
        rows = [{key.strip(): value.strip() for key, value in row.items()}
                for row in csv.DictReader(file)]
    if not rows:
        raise ValueError("results.csv has no completed epochs")
    epochs = [int(row["epoch"]) for row in rows]
    if any(epoch < 1 for epoch in epochs) or epochs != sorted(set(epochs)):
        raise ValueError("Expected unique increasing completed epoch numbers starting at 1 or later")
    panels = [
        ("Box loss", ["train/box_loss", "val/box_loss"]),
        ("Classification loss", ["train/cls_loss", "val/cls_loss"]),
        ("Distribution focal loss", ["train/dfl_loss", "val/dfl_loss"]),
        ("Detection metrics on validation", ["metrics/mAP50(B)", "metrics/mAP50-95(B)"]),
    ]
    values = {}
    for _, columns in panels:
        for column in columns:
            values[column] = [float(row[column]) for row in rows]
            if not all(math.isfinite(value) for value in values[column]):
                raise ValueError(f"Invalid numeric values in {column}")
    output.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), layout="constrained")
    for ax, (title, columns) in zip(axes.flat, panels):
        for column in columns:
            label = column.replace("metrics/", "").replace("(B)", "")
            ax.plot(epochs, values[column], marker="o", linewidth=1.7, markersize=5, label=label)
        ax.set_title(title)
        ax.set_xlabel("Completed epoch")
        ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))
        ax.set_xlim(epochs[0]-.5,epochs[-1]+.5)
        if len(epochs) <= 15:
            ax.set_xticks(epochs)
        ax.grid(alpha=.2)
        ax.legend(fontsize=8)
    axes[1, 1].set_ylim(0, 1.05)
    fig.suptitle(f"{results.parent.name} | {len(rows)} recorded epoch(s), last epoch {epochs[-1]}")
    target = output / "training-curves.png"
    fig.savefig(target, dpi=180)
    plt.close(fig)
    summary = dict(source=str(results.resolve()),
                   source_sha256=hashlib.sha256(results.read_bytes()).hexdigest(),
                   recorded_epochs=epochs, last_recorded_epoch=epochs[-1],
                   note="Only CSV observations plotted. One epoch gives isolated points. No unmeasured epoch zero.",
                   plot=target.name)
    (output / "training-curves.json").write_text(json.dumps(summary, indent=2), encoding="utf8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", required=True, help="Ultralytics run/results.csv")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    print(json.dumps(plot_training(args.results, args.output), indent=2))
