import seaborn as sns
import matplotlib.pyplot as plt
from . import sources as s

VIEWS = ["Histogram", "Boxplot by type", "Mean by type", "Scatterplot",
         "Spearman correlations", "Density history"]
TEAL = "#087F80"


def title(key):
    label, unit = s.labels[key]
    return f"{label} ({unit})"


def plot(view, data, summary, key, other=None, series=None):
    fig, ax = plt.subplots(figsize=(9, 4.5), layout="constrained")
    if view == VIEWS[0]:
        sns.histplot(data=data, x=key, bins=30, color=TEAL, ax=ax)
        ax.set(xlabel=title(key), ylabel="Municipalities")
    elif view == VIEWS[1]:
        sns.boxplot(data=data, x=key, y="kind", color="#75C5BD", ax=ax)
        ax.set(xlabel=title(key), ylabel="")
    elif view == VIEWS[2]:
        ax.barh(summary.kind, summary["mean"], color=TEAL)
        ax.axvline(0, color="black", linewidth=0.8)
        ax.set_xlabel("Mean · " + title(key))
    elif view == VIEWS[3]:
        sns.scatterplot(data=data, x=key, y=other, hue="kind", alpha=.6, ax=ax)
        ax.set(xlabel=title(key), ylabel=title(other))
    elif view == VIEWS[4]:
        fig.set_size_inches(12, 10)
        # rank the values within the filtered group
        matrix = data[list(s.labels)].corr(method="spearman", min_periods=3)
        matrix.columns = matrix.index = [label for label, unit in s.labels.values()]
        sns.heatmap(matrix, cmap="vlag", center=0, vmin=-1, vmax=1, square=True,
                    xticklabels=True, yticklabels=True, ax=ax)
        ax.tick_params(labelsize=8)
    else:
        ax.plot(series.year, series.value, color=TEAL, marker="o")
        ax.set(xticks=series.year, xlabel="Year", ylabel=title(s.density))
        ax.ticklabel_format(axis="y", style="plain", useOffset=False)
    return fig
