import os
import logging
from typing import Dict, Any
from agent.state import AgentState
from models.factory import openrouter_client
from report.chart_builder import generate_all_charts
from report.pdf_assembler import assemble_pdf
from db.mongo_client import update_job_status, complete_job

logger = logging.getLogger(__name__)


async def report_writer_agent(state: AgentState) -> Dict[str, Any]:
    """Generate the final report and PDF."""
    startup_idea = state["startup_idea"]
    competitor_data = state.get("competitor_data", {})
    review_summaries = state.get("review_summaries", {})
    chart_data = state.get("chart_data", {})
    job_id = state["job_id"]

    update_job_status(job_id, "running", "report_writer_agent")

    context = f"""
Startup Idea: {startup_idea}

Competitor Data: {competitor_data}

Review Summaries: {review_summaries}

Chart Data: {chart_data}
"""

    prompt = f"""You are a professional market research report writer. Generate a comprehensive market research report based on the following data.

{context}

Write a detailed report with these sections:
1. Executive Summary
2. Market Analysis (TAM/SAM/SOM)
3. Competitor Analysis
4. Customer Sentiment & Reviews
5. Strategic Recommendations

Be factual. If data is missing, explicitly state "Data not available" rather than inventing numbers.
Use professional business language. Include specific numbers and citations where available.

Return the full report as markdown."""

    try:
        report_draft = await openrouter_client.call(prompt, model="openai/gpt-4.1", temperature=0.3)
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        report_draft = f"""# Market Research Report: {startup_idea}

## Executive Summary
Report generation encountered an error. Please review the raw data.

## Market Analysis
Data not available due to generation error.

## Competitor Analysis
{competitor_data}

## Customer Sentiment
{review_summaries}

## Strategic Recommendations
Unable to generate recommendations due to report generation failure.
"""

    # Generate charts
    chart_paths = generate_all_charts(chart_data)

    # Assemble PDF into backend/reports/
    reports_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "reports"))
    os.makedirs(reports_dir, exist_ok=True)
    pdf_path = assemble_pdf(
        startup_idea=startup_idea,
        report_draft=report_draft,
        chart_paths=chart_paths,
        competitor_data=competitor_data,
        review_summaries=review_summaries,
        chart_data=chart_data,
        output_dir=reports_dir,
    )

    filename = os.path.basename(pdf_path)
    report_download_url = f"/reports/{filename}"

    # Complete the job
    complete_job(job_id, report_download_url, chart_data)

    return {
        "report_draft": report_draft,
        "chart_data": chart_data,
        "current_node": "completed",
        "job_status": "completed",
    }
