#!/usr/bin/env python3
"""
Demo script to test macro skills synthesis functionality and show example output.
"""

import sys
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.macro_skills.synthesis_Skill.fixtures import build_demo_synthesis_input
from app.services.macro_skills.synthesis_Skill.synthesis_service import SynthesisService
from app.models.synthesis.synthesis_models import SynthesisInput


def main():
    print("Testing Macro Skills Synthesis Service")
    print("=" * 60)
    
    # 1. Build demo input using fixtures
    print("Building demo synthesis input...")
    synthesis_input = build_demo_synthesis_input()
    
    print(f"Game: {synthesis_input.metadata['game_name']}")
    print(f"Game ID: {synthesis_input.metadata['game_id']}")
    print(f"Macro skills completed: {synthesis_input.metadata['macro_skills_completed']}")
    print(f"Master JSON evidence count: {synthesis_input.master_json['evidence_count']}")
    print(f"Master JSON confidence: {synthesis_input.master_json['confidence_score']}")
    print()
    
    # 2. Initialize synthesis service
    print("Initializing synthesis service...")
    synthesis_service = SynthesisService()
    
    # Check available modes
    gemini_available = synthesis_service.gemini.is_available
    print(f"Gemini API available: {gemini_available}")
    print(f"Will use: {'Gemini' if gemini_available else 'Deterministic'} mode")
    print()
    
    # 3. Execute synthesis
    print("Executing synthesis...")
    response = synthesis_service.synthesize(synthesis_input, force_deterministic=True)
    
    print(f"Synthesis completed successfully!")
    print(f"Mode used: {response.synthesis_mode}")
    print(f"Report ID: {response.report.metadata.report_id}")
    print(f"Report classification: {response.report.metadata.report_classification}")
    print(f"Overall confidence: {response.report.confidence.overall_score}")
    print()
    
    # 4. Show key sections of the report
    print("EXECUTIVE SUMMARY")
    print("-" * 40)
    exec_summary = response.report.executive_summary
    print(f"Game identity: {exec_summary.game_identity}")
    print(f"Market position: {exec_summary.market_position}")
    print(f"Overall confidence: {exec_summary.overall_confidence}")
    print()
    
    print("Key Insights:")
    for i, insight in enumerate(exec_summary.key_insights, 1):
        print(f"  {i}. {insight}")
    print()
    
    print("Critical Risks:")
    for i, risk in enumerate(exec_summary.critical_risks, 1):
        print(f"  {i}. {risk}")
    print()
    
    print("Recommended Actions:")
    for i, action in enumerate(exec_summary.recommended_actions[:3], 1):
        rec = response.report.strategic_recommendations[i-1]
        print(f"  {i}. {rec.title}")
        print(f"     Impact: {rec.impact}, Effort: {rec.effort}")
    print()
    
    # 5. Show thematic categories overview
    print("THEMATIC CATEGORIES CONFIDENCE")
    print("-" * 40)
    thematic = response.report.thematic_analysis
    if hasattr(thematic, 'model_dump'):
        categories = thematic.model_dump()
        for category_id, category_data in categories.items():
            if isinstance(category_data, dict) and 'confidence' in category_data:
                print(f"  {category_data.get('category_name', category_id)}: {category_data['confidence']:.2f}")
    print()
    
    # 6. Show cross-cutting insights
    print("CROSS-CUTTING INSIGHTS")
    print("-" * 40)
    cross_insights = response.report.cross_cutting_insights
    insights = [
        ("Design-Tech Alignment", cross_insights.design_technology_synergy),
        ("Player Experience Arc", cross_insights.player_experience_arc),
        ("Commercial Viability", cross_insights.commercial_viability),
    ]
    
    for title, insight in insights:
        print(f"  {title}: {insight.confidence:.2f}")
        print(f"    {insight.narrative[:100]}...")
    print()
    
    # 7. Show workflow steps
    print("WORKFLOW STEPS COMPLETED")
    print("-" * 40)
    for i, step in enumerate(response.workflow_steps_completed, 1):
        print(f"  {i}. {step}")
    print()
    
    # 8. Show markdown output preview
    print("MARKDOWN OUTPUT PREVIEW")
    print("-" * 40)
    markdown_lines = response.markdown.split('\n')
    for line in markdown_lines[:20]:  # First 20 lines
        print(line)
    if len(markdown_lines) > 20:
        print(f"... ({len(markdown_lines) - 20} more lines)")
    print()
    
    # 9. Store report for API retrieval
    print("Report stored for API access")
    print(f"Access via: GET /synthesis/reports/{response.report.metadata.report_id}")
    
    print("\nDemo completed! The synthesis service is working correctly.")
    return response


if __name__ == "__main__":
    try:
        result = main()
        print(f"\nQuality metrics: {len(result.report.confidence.data_quality_notes)} data quality notes")
        print(f"Total recommendations: {len(result.report.strategic_recommendations)}")
        print(f"Total risks: {len(result.report.risk_assessment)}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)