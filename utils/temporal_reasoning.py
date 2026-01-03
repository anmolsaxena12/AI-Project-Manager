"""Temporal reasoning utilities."""
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import pandas as pd
from dateutil.relativedelta import relativedelta


class TemporalReasoner:
    """Handles temporal reasoning and time-based analysis."""
    
    @staticmethod
    def calculate_velocity_trend(
        velocity_data: List[Dict],
        window_size: int = 3
    ) -> Dict[str, any]:
        """Calculate velocity trend over time."""
        if len(velocity_data) < 2:
            return {
                "trend": "insufficient_data",
                "change_percent": 0.0,
                "velocity_avg": 0.0
            }
        
        # Sort by date
        sorted_data = sorted(velocity_data, key=lambda x: x.get('end_date', datetime.now()))
        
        # Calculate recent vs previous velocity
        recent = sorted_data[-window_size:]
        previous = sorted_data[-window_size*2:-window_size] if len(sorted_data) >= window_size*2 else sorted_data[:-window_size]
        
        recent_avg = sum(d.get('completed_points', 0) for d in recent) / len(recent)
        previous_avg = sum(d.get('completed_points', 0) for d in previous) / len(previous) if previous else recent_avg
        
        change_percent = ((recent_avg - previous_avg) / previous_avg * 100) if previous_avg > 0 else 0.0
        
        if abs(change_percent) < 5:
            trend = "stable"
        elif change_percent > 0:
            trend = "increasing"
        else:
            trend = "decreasing"
        
        return {
            "trend": trend,
            "change_percent": change_percent,
            "velocity_avg": recent_avg,
            "recent_velocity": recent_avg,
            "previous_velocity": previous_avg
        }
    
    @staticmethod
    def predict_completion_date(
        remaining_points: float,
        current_velocity: float,
        start_date: datetime,
        confidence_level: float = 0.8
    ) -> Dict[str, datetime]:
        """Predict completion date based on velocity."""
        if current_velocity <= 0:
            # Fallback: assume minimum velocity
            current_velocity = remaining_points / 10  # 10 days minimum
        
        # Base prediction
        days_needed = remaining_points / current_velocity
        base_completion = start_date + timedelta(days=days_needed)
        
        # Confidence intervals (assuming normal distribution)
        # Higher confidence = wider interval
        std_dev = days_needed * 0.2  # 20% standard deviation
        
        if confidence_level == 0.8:
            multiplier = 1.28  # 80% confidence
        elif confidence_level == 0.9:
            multiplier = 1.65  # 90% confidence
        elif confidence_level == 0.95:
            multiplier = 1.96  # 95% confidence
        else:
            multiplier = 1.28
        
        earliest = start_date + timedelta(days=max(0, days_needed - std_dev * multiplier))
        latest = start_date + timedelta(days=days_needed + std_dev * multiplier)
        
        return {
            "base": base_completion,
            "earliest": earliest,
            "latest": latest,
            "days_needed": days_needed
        }
    
    @staticmethod
    def identify_temporal_patterns(
        tasks: List[Dict],
        date_field: str = "updated_at"
    ) -> Dict[str, any]:
        """Identify temporal patterns in task completion."""
        if not tasks:
            return {}
        
        # Convert to DataFrame for analysis
        df = pd.DataFrame([
            {
                "date": getattr(task, date_field, datetime.now()),
                "points": getattr(task, "story_points", 0) or 0,
                "status": getattr(task, "status", None)
            }
            for task in tasks
        ])
        
        df['date'] = pd.to_datetime(df['date'])
        df['week'] = df['date'].dt.isocalendar().week
        df['month'] = df['date'].dt.month
        
        # Weekly patterns
        weekly_completion = df[df['status'] == 'Done'].groupby('week')['points'].sum()
        
        # Monthly patterns
        monthly_completion = df[df['status'] == 'Done'].groupby('month')['points'].sum()
        
        return {
            "weekly_pattern": weekly_completion.to_dict(),
            "monthly_pattern": monthly_completion.to_dict(),
            "avg_weekly_velocity": weekly_completion.mean() if len(weekly_completion) > 0 else 0,
            "avg_monthly_velocity": monthly_completion.mean() if len(monthly_completion) > 0 else 0
        }
    
    @staticmethod
    def calculate_aging_risk(
        task_created: datetime,
        current_date: datetime,
        estimated_duration_days: float = 5.0
    ) -> float:
        """Calculate aging risk for a task (0.0 to 1.0)."""
        age_days = (current_date - task_created).days
        
        if age_days <= estimated_duration_days:
            return 0.0
        
        # Exponential risk increase after estimated duration
        excess_days = age_days - estimated_duration_days
        risk = min(1.0, excess_days / (estimated_duration_days * 2))
        
        return risk

