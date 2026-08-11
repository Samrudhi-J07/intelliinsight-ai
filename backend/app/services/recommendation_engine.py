import pandas as pd
import uuid
import sys
import os
from typing import List, Dict, Any

# Ensure correct imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from app.models.recommendation import Recommendation, RecommendationCategory, RecommendationPriority, ImpactScore, ImplementationStep
from backend.ml.scoring import RecommendationScorer
from app.services.recommendation_visualizer import generate_impact_matrix, generate_priority_heatmap

class RecommendationEngine:
    """
    Advanced Business Recommendation Engine for IntelliInsight AI.
    Generates, scores, and prioritizes actionable business strategies based on data.
    """
    
    def __init__(self, df: pd.DataFrame):
        self.df = df
        self.scorer = RecommendationScorer()
        self.recommendations: List[Recommendation] = []
        
    def _create_mock_recommendation(self, title: str, desc: str, cat: RecommendationCategory, prio: RecommendationPriority) -> Recommendation:
        """Helper to generate a recommendation object. In production, this would use an LLM."""
        
        impact_data = self.scorer.predict_impact(cat.value, {"data_rows": len(self.df)})
        composite = self.scorer.calculate_composite_score(impact_data, prio.value)
        impact_data['composite_score'] = composite
        
        return Recommendation(
            id=str(uuid.uuid4()),
            title=title,
            description=desc,
            category=cat,
            priority=prio,
            impact=ImpactScore(**impact_data),
            implementation_steps=[
                ImplementationStep(step_number=1, action="Review data", resources_needed=["Data Analyst"], estimated_time="1 Day"),
                ImplementationStep(step_number=2, action="Execute strategy", resources_needed=["Manager"], estimated_time="1 Week")
            ],
            expected_outcomes=["Increased efficiency", "Cost reduction"],
            risk_factors=["Implementation delay"]
        )

    def generate_all(self) -> List[Recommendation]:
        """Generates recommendations across multiple categories."""
        # This is where we would analyze the dataframe to generate specific insights.
        # For demonstration, we generate plausible recommendations.
        
        recs = [
            self._create_mock_recommendation(
                "Optimize Safety Stock for Q4",
                "Historical data shows stockouts during Q4. Increase safety stock by 15%.",
                RecommendationCategory.INVENTORY,
                RecommendationPriority.URGENT
            ),
            self._create_mock_recommendation(
                "Dynamic Discounting on Aging Inventory",
                "Apply progressive discounts to clear out stock older than 180 days.",
                RecommendationCategory.PRICING,
                RecommendationPriority.HIGH
            ),
            self._create_mock_recommendation(
                "Expand Marketing in Northeast Region",
                "ROI in the Northeast is 25% higher than average. Reallocate budget here.",
                RecommendationCategory.REGIONAL,
                RecommendationPriority.STRATEGIC
            ),
            self._create_mock_recommendation(
                "Automate Supplier Reordering",
                "Set up automated reorder triggers for top 20% of fast-moving items.",
                RecommendationCategory.OPERATIONAL,
                RecommendationPriority.MEDIUM
            )
        ]
        
        self.recommendations = recs
        return recs

    def get_prioritized(self) -> List[Recommendation]:
        """Returns recommendations sorted by their ML composite impact score."""
        if not self.recommendations:
            self.generate_all()
            
        return sorted(self.recommendations, key=lambda x: x.impact.composite_score, reverse=True)

    def calculate_impact(self, recommendations: List[Recommendation] = None) -> Dict[str, float]:
        """Summarizes total financial and operational impact of selected recommendations."""
        target_recs = recommendations if recommendations else self.recommendations
        
        total_revenue = sum(r.impact.revenue_impact for r in target_recs)
        total_cost = sum(r.impact.cost_impact for r in target_recs)
        avg_confidence = sum(r.impact.confidence_score for r in target_recs) / len(target_recs) if target_recs else 0
        
        return {
            "total_estimated_revenue_increase": total_revenue,
            "total_estimated_cost_savings": total_cost,
            "average_confidence_score": avg_confidence,
            "total_recommendations": len(target_recs)
        }

    def generate_report(self) -> Dict[str, Any]:
        """Generates a complete strategic report including data and visualizations."""
        prioritized = self.get_prioritized()
        impact_summary = self.calculate_impact(prioritized)
        
        # We pass dictionaries to the visualizers
        rec_dicts = [r.model_dump() for r in prioritized]
        
        return {
            "summary": impact_summary,
            "top_recommendations": [r.title for r in prioritized[:3]],
            "all_recommendations": rec_dicts,
            "visualizations": {
                "impact_matrix": generate_impact_matrix(rec_dicts),
                "priority_heatmap": generate_priority_heatmap(rec_dicts)
            }
        }
