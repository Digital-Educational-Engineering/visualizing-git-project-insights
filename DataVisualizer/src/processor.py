"""
Data Processing Logic for DataVisualizer.
Cleans Git commit logs, filters system-generated/bot actions,
constructs distinct identifiers for teams/authors, and computes
daily and yearly growth metrics.
"""

import pandas as pd

class DataProcessor:
    """
    Performs data cleaning, indexing, grouping, and statistical aggregations
    on raw data structures parsed from Git repositories.
    """
    
    def __init__(self, df: pd.DataFrame):
        """
        Initializes the DataProcessor with a copy of the target DataFrame.

        Args:
            df (pd.DataFrame): Dataframe containing the dataset to process.
        """
        self.df = df.copy()
        
    def process_commits(self):
        """
        Cleans commit history by removing automated GitHub Classroom commits,
        parses timestamps to timezone-aware UTC datetime objects, and generates
        unique team and author IDs to avoid naming collisions.

        Returns:
            pd.DataFrame: The preprocessed and cleaned DataFrame.
        """
        if self.df.empty:
            return self.df
            
        # Filter out GitHub Classroom bot commits
        if "AUTHORNAME" in self.df.columns:
            self.df = self.df[self.df["AUTHORNAME"] != "GitHub Classroom"]
        if "AUTHOREMAIL" in self.df.columns:
            self.df = self.df[~self.df["AUTHOREMAIL"].str.contains("github-classroom", case=False, na=False)]
            
        # Ensure dates are datetime objects parsed in mixed formats with UTC zone
        if "AUTHORDATE" in self.df.columns:
            self.df["AUTHORDATE"] = pd.to_datetime(self.df["AUTHORDATE"], format='mixed', utc=True)
        if "COMMITTERDATE" in self.df.columns:
            self.df["COMMITTERDATE"] = pd.to_datetime(self.df["COMMITTERDATE"], format='mixed', utc=True)
            
        # Create unique_team_id: year + "_" + team_name
        # This ensures team-01 in 2021 is distinct from team-01 in 2022.
        if "year" in self.df.columns and "team_name" in self.df.columns:
            self.df["unique_team_id"] = self.df["year"] + "_" + self.df["team_name"]
            
        # Create unique_id: unique_team_id + author_email
        # This ensures that even if author names/emails are identical across teams or years, 
        # they are treated as distinct individuals.
        if "AUTHOREMAIL" in self.df.columns:
            if "unique_team_id" in self.df.columns:
                self.df["unique_id"] = self.df["unique_team_id"] + "_" + self.df["AUTHOREMAIL"]
            elif "team_name" in self.df.columns:
                # Fallback if year is missing
                self.df["unique_id"] = self.df["team_name"] + "_" + self.df["AUTHOREMAIL"]
        
        return self.df

    @staticmethod
    def get_commit_counts(df: pd.DataFrame, group_by="unique_id", metric_col=None):
        """
        Calculates the sum of a metric or count of records grouped by a target column.

        Args:
            df (pd.DataFrame): Dataframe to aggregate.
            group_by (str): Dataframe column to group on. Defaults to 'unique_id'.
            metric_col (str, optional): Numeric column to sum up. If None, computes counts.

        Returns:
            pd.Series: Aggregated counts/sums sorted in descending order.
        """
        if df.empty or group_by not in df.columns:
            return pd.Series(dtype=int)
        if metric_col:
            return df.groupby(group_by)[metric_col].sum().sort_values(ascending=False)
        return df.groupby(group_by).size().sort_values(ascending=False)

    @staticmethod
    def get_daily_commits(df: pd.DataFrame, metric_col=None):
        """
        Pivots the metrics to group the records by date and author.

        Args:
            df (pd.DataFrame): The source dataframe.
            metric_col (str, optional): Metric column to sum. If None, counts records.

        Returns:
            pd.DataFrame: A pivoted table index by date, with authors as columns and
                          metric sums/counts as cell values.
        """
        if df.empty or "AUTHORDATE" not in df.columns:
            return pd.DataFrame()
        
        temp_df = df.copy()
        temp_df["date"] = temp_df["AUTHORDATE"].dt.date
        if metric_col:
            return temp_df.groupby(["date", "unique_id"])[metric_col].sum().unstack(fill_value=0)
        return temp_df.groupby(["date", "unique_id"]).size().unstack(fill_value=0)

    @staticmethod
    def get_yearly_daily_stats(df: pd.DataFrame, metric_col=None):
        """
        Computes yearly cohort statistics for each day (median, mean, standard deviation)
        based on the cumulative metric values of authors.

        Args:
            df (pd.DataFrame): Dataframe containing the records.
            metric_col (str, optional): Column name containing the numeric metric value.

        Returns:
            dict: Nested dictionary structured as:
                  {year: {"median": pd.Series, "mean": pd.Series, "std": pd.Series}}
                  indexing stats over a chronological full-year calendar range.
        """
        if df.empty or "AUTHORDATE" not in df.columns or "unique_id" not in df.columns:
            return {}

        results = {}
        temp_df = df.copy()
        temp_df["date"] = temp_df["AUTHORDATE"].dt.date
        
        for year in temp_df["year"].unique():
            year_df = temp_df[temp_df["year"] == year]
            
            # 1. Daily counts per author
            if metric_col:
                daily_counts = year_df.groupby(["date", "unique_id"])[metric_col].sum().unstack(fill_value=0)
            else:
                daily_counts = year_df.groupby(["date", "unique_id"]).size().unstack(fill_value=0)
            
            # 2. Cumulative sums per author
            cumulative = daily_counts.cumsum()
            
            # 3. Handle missing dates in the range for the whole year (pad days with zero activity)
            full_date_range = pd.date_range(start=daily_counts.index.min(), 
                                            end=daily_counts.index.max(), 
                                            freq='D').date
            cumulative = cumulative.reindex(full_date_range).ffill().fillna(0)
            
            # 4. Calculate stats across all authors (columns) for each day
            results[year] = {
                "median": cumulative.median(axis=1),
                "mean": cumulative.mean(axis=1),
                "std": cumulative.std(axis=1).fillna(0)
            }
            
        return results

    @staticmethod
    def filter_by_time_window(df: pd.DataFrame, days: int):
        """
        Filters records to keep only those within a set number of days from the start.

        Args:
            df (pd.DataFrame): Dataframe to filter.
            days (int): Maximum day duration offset.

        Returns:
            pd.DataFrame: Time-window filtered dataframe.
        """
        if df.empty or "AUTHORDATE" not in df.columns:
            return df
            
        start_date = df["AUTHORDATE"].min()
        end_date = start_date + pd.Timedelta(days=days)
        
        return df[df["AUTHORDATE"] <= end_date]

    @staticmethod
    def filter_by_deadline(df: pd.DataFrame, deadline: pd.Timestamp):
        """
        Excludes records that occur after a set date deadline.

        Args:
            df (pd.DataFrame): Dataframe to filter.
            deadline (pd.Timestamp): Date milestone deadline.

        Returns:
            pd.DataFrame: Deadline filtered dataframe.
        """
        if df.empty or deadline is None or pd.isnull(deadline):
            return df
            
        # Ensure we include the full day by setting time to 23:59:59
        inclusive_deadline = deadline.replace(hour=23, minute=59, second=59)
        
        return df[df["AUTHORDATE"] <= inclusive_deadline]
