"""
Plotting and Data Visualization Utility for DataVisualizer.
Uses matplotlib and seaborn to render team activity summaries,
specifically bar charts of overall author contributions and daily
cumulative growth compared to yearly cohort averages.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import pathlib

class DataPlotter:
    """
    Renders activity performance graphics and exports them as PNG images.
    """
    
    def __init__(self, output_dir="plots"):
        """
        Initializes the DataPlotter, creating the target plots directory if missing,
        and sets default style/fonts attributes.

        Args:
            output_dir (str): Folder where rendered PNG charts should be saved.
        """
        self.output_path = pathlib.Path(output_dir)
        self.output_path.mkdir(parents=True, exist_ok=True)
        sns.set_theme(style="whitegrid", font_scale=2.0)

    def plot_author_commits(self, df: pd.DataFrame, unique_team_id: str, suffix: str = "", metric_col: str = None, metric_name: str = "Commits", team_display_name: str = None, filename_prefix: str = None):
        """
        Plots a bar chart showing the total commits or metric sum contributed by each author
        in a specific team.

        Args:
            df (pd.DataFrame): Dataframe containing the metric records.
            unique_team_id (str): ID of the team to plot.
            suffix (str, optional): Filename suffix. Defaults to ''.
            metric_col (str, optional): Target numeric column to sum. If None, counts commits.
            metric_name (str): Label string representing the metric. Defaults to 'Commits'.
            team_display_name (str, optional): Display name for the team in chart titles.
            filename_prefix (str, optional): Prefix for saved file name. If None, uses unique_team_id.
        """
        if df.empty:
            print(f"No data to plot for team {unique_team_id}")
            return

        team_df = df[df["unique_team_id"] == unique_team_id]
        if team_df.empty:
            print(f"No data found for team {unique_team_id}")
            return

        if metric_col:
            counts = team_df.groupby("unique_id")[metric_col].sum().sort_values(ascending=False).reset_index(name="metric_count")
        else:
            counts = team_df.groupby("unique_id").size().sort_values(ascending=False).reset_index(name="metric_count")
        
        plt.figure(figsize=(10, 6))
        sns.barplot(data=counts, x="metric_count", y="unique_id", hue="unique_id", palette="viridis", legend=False)
        
        title_team = team_display_name if team_display_name else f"Team: {unique_team_id}"
        plt.title(f"{metric_name} per Author - {title_team}")
        plt.xlabel(f"Number of {metric_name}")
        plt.ylabel("Unique Author ID")
        plt.tight_layout()
        
        prefix = filename_prefix if filename_prefix is not None else unique_team_id
        file_name = self.output_path / f"{prefix}_author_commits{suffix}.png"
        plt.savefig(file_name)
        plt.close()
        print(f"Saved plot to {file_name}")

    def plot_commits_over_time(self, df: pd.DataFrame, unique_team_id: str, suffix: str = "", deadlines: list = None, right_limit: pd.Timestamp = None, metric_col: str = None, metric_name: str = "Commits", team_display_name: str = None, filename_prefix: str = None, anonymize_dates: bool = False):
        """
        Plots a line chart tracking the team's total cumulative commits or metric progress
        over successive days, overlaying vertical deadline milestones.

        Args:
            df (pd.DataFrame): Dataframe containing the metric records.
            unique_team_id (str): ID of the team to plot.
            suffix (str, optional): Filename suffix.
            deadlines (list, optional): List of milestones to mark as vertical lines.
            right_limit (pd.Timestamp, optional): Timestamp limit for the x-axis.
            metric_col (str, optional): Target numeric column to sum. If None, counts records.
            metric_name (str): Label string representing the metric. Defaults to 'Commits'.
            team_display_name (str, optional): Display name for the team in chart titles.
            filename_prefix (str, optional): Prefix for saved file name. If None, uses unique_team_id.
            anonymize_dates (bool): If True, plots days since first commit instead of dates.
        """
        if df.empty:
            return

        team_df = df[df["unique_team_id"] == unique_team_id].copy()
        if team_df.empty:
            return

        team_df["date"] = team_df["AUTHORDATE"].dt.date
        team_min_date = team_df["date"].min()
        if metric_col:
            daily_counts = team_df.groupby("date")[metric_col].sum().cumsum().reset_index(name="cumulative_metric")
        else:
            daily_counts = team_df.groupby("date").size().cumsum().reset_index(name="cumulative_metric")
        
        plt.figure(figsize=(12, 6))
        
        if anonymize_dates:
            daily_counts["days_from_start"] = (daily_counts["date"] - team_min_date).apply(lambda x: x.days)
            x_col = "days_from_start"
            x_label = "Days from First Commit"
        else:
            x_col = "date"
            x_label = "Date"

        sns.lineplot(data=daily_counts, x=x_col, y="cumulative_metric", marker='o', markersize=20, linewidth=5)
        
        # Draw milestones vertical markers if provided
        if deadlines:
            linestyles = [':', '--', '-.', '-']
            for i, dl in enumerate(deadlines):
                if pd.notnull(dl):
                    ls = linestyles[i % len(linestyles)]
                    if anonymize_dates:
                        dl_val = (dl.date() - team_min_date).days
                    else:
                        dl_val = dl.date()
                    plt.axvline(x=dl_val, color='red', linestyle=ls, linewidth=1.5, label=f'Deadline {i+1}')

        title_team = team_display_name if team_display_name else f"Team: {unique_team_id}"
        plt.title(f"Cumulative {metric_name} Over Time - {title_team}")
        plt.xlabel(x_label)
        plt.ylabel(f"Total {metric_name}")
        plt.xticks(rotation=45)
        
        # Set x-axis limits to start from the team's first commit with a 2-day buffer
        if anonymize_dates:
            plt.xlim(left=-2)
            if right_limit:
                r_lim_days = (right_limit.date() - team_min_date).days
                plt.xlim(right=r_lim_days + 2)
        else:
            plt.xlim(left=team_min_date - pd.Timedelta(days=2))
            if right_limit:
                plt.xlim(right=right_limit.date() + pd.Timedelta(days=2))
        
        plt.tight_layout()
        
        prefix = filename_prefix if filename_prefix is not None else unique_team_id
        file_name = self.output_path / f"{prefix}_commits_over_time{suffix}.png"
        plt.savefig(file_name)
        plt.close()
        print(f"Saved plot to {file_name}")

    def plot_author_cumulative_commits(self, df: pd.DataFrame, unique_team_id: str, median_series: pd.Series = None, mean_series: pd.Series = None, std_series: pd.Series = None, suffix: str = "", deadlines: list = None, right_limit: pd.Timestamp = None, metric_col: str = None, metric_name: str = "Commits", team_display_name: str = None, filename_prefix: str = None, anonymize_dates: bool = False):
        """
        Plots a line chart showing individual cumulative activity metrics per student over time,
        overlaying the global yearly cohort median, 1-SD/2-SD margins, and vertical deadlines.

        Args:
            df (pd.DataFrame): Dataframe containing the metric records.
            unique_team_id (str): ID of the team to plot.
            median_series (pd.Series, optional): Median series of the yearly cohort.
            mean_series (pd.Series, optional): Mean series of the yearly cohort.
            std_series (pd.Series, optional): Standard deviation series of the yearly cohort.
            suffix (str, optional): Filename suffix.
            deadlines (list, optional): Milestone deadlines to render.
            right_limit (pd.Timestamp, optional): Timestamp limit for the x-axis.
            metric_col (str, optional): Target numeric column to sum. If None, counts records.
            metric_name (str): Label string representing the metric. Defaults to 'Commits'.
            team_display_name (str, optional): Display name for the team in chart titles.
            filename_prefix (str, optional): Prefix for saved file name. If None, uses unique_team_id.
            anonymize_dates (bool): If True, plots days since first commit instead of dates.
        """
        if df.empty:
            return

        team_df = df[df["unique_team_id"] == unique_team_id].copy()
        if team_df.empty:
            return

        team_df["date"] = team_df["AUTHORDATE"].dt.date
        team_min_date = team_df["date"].min()
        
        # Group by date and unique_id, count or sum metric
        if metric_col:
            daily_counts = team_df.groupby(["date", "unique_id"])[metric_col].sum().reset_index(name="daily_count")
        else:
            daily_counts = team_df.groupby(["date", "unique_id"]).size().reset_index(name="daily_count")
        
        # Sort by date to ensure cumsum is chronological
        daily_counts = daily_counts.sort_values("date")
        
        # Calculate cumulative sum per author
        daily_counts["cumulative_metric"] = daily_counts.groupby("unique_id")["daily_count"].cumsum()
        
        # Map unique_id to Student 1, Student 2, etc. for plotting
        unique_authors = daily_counts["unique_id"].unique()
        author_map = {author: f"Student {i+1}" for i, author in enumerate(unique_authors)}
        daily_counts["student_label"] = daily_counts["unique_id"].map(author_map)

        plt.figure(figsize=(14, 7))
        
        if anonymize_dates:
            daily_counts["days_from_start"] = (daily_counts["date"] - team_min_date).apply(lambda x: x.days)
            x_col = "days_from_start"
            x_label = "Days from First Commit"
        else:
            x_col = "date"
            x_label = "Date"

        sns.lineplot(data=daily_counts, x=x_col, y="cumulative_metric", hue="student_label", style="student_label", markers=True, dashes=False, markersize=20, linewidth=5)
        
        # Draw deadlines if provided
        if deadlines:
            linestyles = [':', '--', '-.', '-']
            for i, dl in enumerate(deadlines):
                if pd.notnull(dl):
                    ls = linestyles[i % len(linestyles)]
                    if anonymize_dates:
                        dl_val = (dl.date() - team_min_date).days
                    else:
                        dl_val = dl.date()
                    plt.axvline(x=dl_val, color='red', linestyle=ls, linewidth=1.5, label=f'Deadline {i+1}')

        # Overlay mean and standard deviations if provided
        if mean_series is not None and std_series is not None and not mean_series.empty:
            clipped_mean = mean_series[mean_series.index >= team_min_date]
            clipped_std = std_series[std_series.index >= team_min_date]
            
            if right_limit:
                clipped_mean = clipped_mean[clipped_mean.index <= right_limit.date()]
                clipped_std = clipped_std[clipped_std.index <= right_limit.date()]
            
            if not clipped_mean.empty:
                if anonymize_dates:
                    x_mean = (clipped_mean.index - team_min_date).map(lambda x: x.days)
                else:
                    x_mean = clipped_mean.index
                
                # Plot 1 SD shading (alpha=0.2)
                lower_1sd = (clipped_mean - clipped_std).clip(lower=0)
                upper_1sd = clipped_mean + clipped_std
                plt.fill_between(x_mean, lower_1sd, upper_1sd, color='black', alpha=0.2, label='1 S.D.')
                
                # Plot 2 SD shading (alpha=0.1)
                lower_2sd = (clipped_mean - 2 * clipped_std).clip(lower=0)
                upper_2sd = clipped_mean + 2 * clipped_std
                plt.fill_between(x_mean, lower_2sd, upper_2sd, color='black', alpha=0.1, label='2 S.D.')

        # Overlay median if provided
        if median_series is not None and not median_series.empty:
            # Filter median to start only from the team's first commit and end at the deadline
            clipped_median = median_series[median_series.index >= team_min_date]
            
            if right_limit:
                clipped_median = clipped_median[clipped_median.index <= right_limit.date()]
            
            if not clipped_median.empty:
                if anonymize_dates:
                    x_median = (clipped_median.index - team_min_date).map(lambda x: x.days)
                else:
                    x_median = clipped_median.index
                sns.lineplot(x=x_median, y=clipped_median.values, 
                             color='black', linestyle='--', linewidth=4.0, label='Yearly Median')

        title_team = team_display_name if team_display_name else f"Team: {unique_team_id}"
        plt.title(f"Cumulative {metric_name} per Author - {title_team}")
        plt.xlabel(x_label)
        plt.ylabel(f"Total {metric_name}")
        plt.xticks(rotation=45)
        
        # Set x-axis limits to start from the team's first commit with a 2-day buffer
        if anonymize_dates:
            plt.xlim(left=-2)
            if right_limit:
                r_lim_days = (right_limit.date() - team_min_date).days
                plt.xlim(right=r_lim_days + 2)
        else:
            plt.xlim(left=team_min_date - pd.Timedelta(days=2))
            if right_limit:
                plt.xlim(right=right_limit.date() + pd.Timedelta(days=2))
        
        ax = plt.gca()
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left', title="Metrics", prop={'size': 18}, title_fontsize=20)
        plt.tight_layout()
        
        prefix = filename_prefix if filename_prefix is not None else unique_team_id
        file_name = self.output_path / f"{prefix}_author_cumulative_growth{suffix}.png"
        plt.savefig(file_name)
        plt.close()
        print(f"Saved plot to {file_name}")
