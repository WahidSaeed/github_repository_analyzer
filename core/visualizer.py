import tkinter as tk
from typing import Any

import matplotlib
matplotlib.use("TkAgg")  # must be set before importing pyplot
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure


# Shared colour palette (consistent across all charts)
PALETTE = [
    "#4C72B0", "#DD8452", "#55A868", "#C44E52",
    "#8172B2", "#937860", "#DA8BC3", "#8C8C8C",
]


class Visualizer:
    """Create and embed matplotlib charts into Tkinter parent widgets."""

    # ── Public chart methods ───────────────────────────────────────────────────

    @staticmethod
    def commits_over_time(
        parent: tk.Widget,
        data: dict[str, int],
        title: str = "Commits over time",
    ) -> FigureCanvasTkAgg:
        """Line chart: date (x) vs commit count (y).

        Args:
            parent: Tkinter widget to embed the figure into.
            data:   {date_string: count} from Analyzer.commits_by_day().
            title:  Chart title.

        Returns:
            The embedded FigureCanvasTkAgg (caller can grid/pack it).
        """
        fig, ax = Visualizer._new_figure()
        if data:
            ax.plot(list(data.keys()), list(data.values()),
                    color=PALETTE[0], linewidth=1.5, marker="o", markersize=3)
            ax.fill_between(list(data.keys()), list(data.values()),
                            alpha=0.15, color=PALETTE[0])
            # Show only every N-th x-label to avoid crowding
            step = max(1, len(data) // 10)
            ax.set_xticks(list(data.keys())[::step])
            ax.tick_params(axis="x", rotation=30, labelsize=8)
        else:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    transform=ax.transAxes)
        ax.set_title(title, fontsize=11, pad=8)
        ax.set_xlabel("Date", fontsize=9)
        ax.set_ylabel("Commits", fontsize=9)
        fig.tight_layout()
        return Visualizer._embed(fig, parent)

    @staticmethod
    def commits_by_weekday(
        parent: tk.Widget,
        data: dict[str, int],
    ) -> FigureCanvasTkAgg:
        """Bar chart: weekday (x) vs commit count (y).

        Args:
            parent: Tkinter parent widget.
            data:   {weekday_name: count} from Analyzer.commits_by_weekday().

        Returns:
            Embedded FigureCanvasTkAgg.
        """
        fig, ax = Visualizer._new_figure(figsize=(5, 3.5))
        if data:
            bars = ax.bar(list(data.keys()), list(data.values()),
                          color=PALETTE[:len(data)], edgecolor="white", linewidth=0.5)
            ax.bar_label(bars, fmt="%d", fontsize=8, padding=2)
            ax.tick_params(axis="x", rotation=20, labelsize=8)
        ax.set_title("Commits by weekday", fontsize=11, pad=8)
        ax.set_ylabel("Commits", fontsize=9)
        fig.tight_layout()
        return Visualizer._embed(fig, parent)

    @staticmethod
    def commits_by_hour(
        parent: tk.Widget,
        data: dict[int, int],
    ) -> FigureCanvasTkAgg:
        """Bar chart: hour of day (x) vs commit count (y).

        Args:
            parent: Tkinter parent widget.
            data:   {hour_int: count} from Analyzer.commits_by_hour().

        Returns:
            Embedded FigureCanvasTkAgg.
        """
        fig, ax = Visualizer._new_figure(figsize=(6, 3.5))
        hours = list(range(24))
        counts = [data.get(h, 0) for h in hours]
        ax.bar(hours, counts, color=PALETTE[2], edgecolor="white", linewidth=0.5)
        ax.set_xticks(hours)
        ax.set_xticklabels([f"{h:02d}" for h in hours], fontsize=7)
        ax.set_title("Commits by hour of day (UTC)", fontsize=11, pad=8)
        ax.set_xlabel("Hour", fontsize=9)
        ax.set_ylabel("Commits", fontsize=9)
        fig.tight_layout()
        return Visualizer._embed(fig, parent)

    @staticmethod
    def top_contributors_bar(
        parent: tk.Widget,
        contributors: list[dict[str, Any]],
        limit: int = 10,
    ) -> FigureCanvasTkAgg:
        """Horizontal bar chart of top contributors.

        Args:
            parent:       Tkinter parent widget.
            contributors: List of contributor dicts with 'login' and 'contributions'.
            limit:        Number of contributors to show.

        Returns:
            Embedded FigureCanvasTkAgg.
        """
        fig, ax = Visualizer._new_figure(figsize=(6, 4))
        top = sorted(contributors, key=lambda c: c.get("contributions", 0),
                     reverse=True)[:limit]
        if top:
            logins = [c.get("login", "?") for c in reversed(top)]
            counts = [c.get("contributions", 0) for c in reversed(top)]
            bars = ax.barh(logins, counts,
                           color=PALETTE[1], edgecolor="white", linewidth=0.5)
            ax.bar_label(bars, fmt="%d", fontsize=8, padding=2)
        else:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    transform=ax.transAxes)
        ax.set_title("Top contributors by commits", fontsize=11, pad=8)
        ax.set_xlabel("Total commits", fontsize=9)
        fig.tight_layout()
        return Visualizer._embed(fig, parent)

    @staticmethod
    def contributor_share_pie(
        parent: tk.Widget,
        contributors: list[dict[str, Any]],
        limit: int = 6,
    ) -> FigureCanvasTkAgg:
        """Pie chart: share of commits per contributor.

        Args:
            parent:       Tkinter parent widget.
            contributors: List of contributor dicts.
            limit:        How many slices before grouping into 'Others'.

        Returns:
            Embedded FigureCanvasTkAgg.
        """
        fig, ax = Visualizer._new_figure(figsize=(5, 4))
        top = sorted(contributors, key=lambda c: c.get("contributions", 0),
                     reverse=True)
        if top:
            slices = top[:limit]
            rest = top[limit:]
            labels = [c.get("login", "?") for c in slices]
            values = [c.get("contributions", 0) for c in slices]
            if rest:
                labels.append("Others")
                values.append(sum(c.get("contributions", 0) for c in rest))
            ax.pie(values, labels=labels, colors=PALETTE[:len(labels)],
                   autopct="%1.1f%%", startangle=140,
                   textprops={"fontsize": 8}, pctdistance=0.82)
        else:
            ax.text(0.5, 0.5, "No data", ha="center", va="center",
                    transform=ax.transAxes)
        ax.set_title("Commit share by contributor", fontsize=11, pad=8)
        fig.tight_layout()
        return Visualizer._embed(fig, parent)

    # ── Helpers ────────────────────────────────────────────────────────────────

    @staticmethod
    def _new_figure(
        figsize: tuple[float, float] = (7, 3.8)
    ) -> tuple[Figure, Any]:
        """Create a new matplotlib Figure with consistent styling."""
        fig = Figure(figsize=figsize, dpi=96, facecolor="#f8f9fa")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#ffffff")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=9)
        return fig, ax

    @staticmethod
    def _embed(fig: Figure, parent: tk.Widget) -> FigureCanvasTkAgg:
        """Embed a matplotlib Figure into a Tkinter widget.

        Args:
            fig:    The matplotlib Figure to embed.
            parent: Tkinter container widget.

        Returns:
            FigureCanvasTkAgg instance (call .get_tk_widget() to place it).
        """
        canvas = FigureCanvasTkAgg(fig, master=parent)
        canvas.draw()
        return canvas

    @staticmethod
    def clear_frame(frame: tk.Widget) -> None:
        """Destroy all child widgets inside *frame* before redrawing.

        Args:
            frame: Tkinter frame to clear.
        """
        for widget in frame.winfo_children():
            widget.destroy()
        plt.close("all")   # prevent matplotlib figure memory leak
