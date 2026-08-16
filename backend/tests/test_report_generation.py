import pytest
from unittest.mock import patch, MagicMock
import tempfile
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from report.chart_builder import (
    generate_competitor_pricing_chart,
    generate_market_sentiment_chart,
    generate_market_size_chart,
    generate_all_charts
)
from report.pdf_assembler import assemble_pdf


class TestChartBuilder:
    def test_generate_competitor_pricing_chart_with_data(self):
        competitor_data = {
            "competitors": [
                {"name": "Competitor A", "price": 29},
                {"name": "Competitor B", "price": 49},
                {"name": "Competitor C", "price": 99}
            ]
        }
        
        chart_path = generate_competitor_pricing_chart(competitor_data)
        
        assert chart_path is not None
        assert os.path.exists(chart_path)
        assert chart_path.endswith(".png")
        assert os.path.getsize(chart_path) > 0
        
        # Cleanup
        os.remove(chart_path)

    def test_generate_competitor_pricing_chart_no_data(self):
        chart_path = generate_competitor_pricing_chart({})
        assert chart_path is None
        
        chart_path = generate_competitor_pricing_chart({"competitors": []})
        assert chart_path is None
        
        chart_path = generate_competitor_pricing_chart({"competitors": [{"name": "A", "price": 0}]})
        assert chart_path is None

    def test_generate_market_sentiment_chart_with_data(self):
        review_summaries = {
            "sentiment_distribution": {
                "Positive": 60,
                "Neutral": 30,
                "Negative": 10
            }
        }
        
        chart_path = generate_market_sentiment_chart(review_summaries)
        
        assert chart_path is not None
        assert os.path.exists(chart_path)
        assert chart_path.endswith(".png")
        assert os.path.getsize(chart_path) > 0
        
        os.remove(chart_path)

    def test_generate_market_sentiment_chart_no_data(self):
        chart_path = generate_market_sentiment_chart({})
        assert chart_path is None
        
        chart_path = generate_market_sentiment_chart({"sentiment_distribution": {}})
        assert chart_path is None
        
        chart_path = generate_market_sentiment_chart({"sentiment_distribution": {"Positive": 0, "Negative": 0}})
        assert chart_path is None

    def test_generate_market_size_chart_with_data(self):
        chart_data = {
            "market_size": {
                "tam": 10000000000,
                "sam": 2000000000,
                "som": 500000000
            }
        }
        
        chart_path = generate_market_size_chart(chart_data)
        
        assert chart_path is not None
        assert os.path.exists(chart_path)
        assert chart_path.endswith(".png")
        assert os.path.getsize(chart_path) > 0
        
        os.remove(chart_path)

    def test_generate_market_size_chart_no_data(self):
        chart_path = generate_market_size_chart({})
        assert chart_path is None
        
        chart_path = generate_market_size_chart({"market_size": {"tam": 0, "sam": 0, "som": 0}})
        assert chart_path is None

    def test_generate_all_charts(self):
        chart_data = {
            "competitors": [
                {"name": "Competitor A", "price": 29},
                {"name": "Competitor B", "price": 49}
            ],
            "market_size": {
                "tam": 10000000000,
                "sam": 2000000000,
                "som": 500000000
            }
        }
        review_summaries = {
            "sentiment_distribution": {
                "Positive": 60,
                "Neutral": 30,
                "Negative": 10
            }
        }
        # Merge for generate_all_charts
        full_chart_data = {**chart_data, **review_summaries}
        
        charts = generate_all_charts(full_chart_data)
        
        assert "competitor_pricing" in charts
        assert "market_size" in charts
        assert "market_sentiment" in charts
        
        for path in charts.values():
            assert os.path.exists(path)
            assert os.path.getsize(path) > 0
            os.remove(path)


class TestPdfAssembler:
    def test_assemble_pdf_generates_valid_pdf(self):
        startup_idea = "AI-powered project management tool for remote teams"
        report_draft = """# Market Research Report

## Executive Summary
This is a test report.

## Market Analysis
TAM: $10B

## Competitor Analysis
Competitor A: $29/month

## Customer Sentiment & Reviews
Positive: 60%

## Strategic Recommendations
Focus on differentiation."""
        
        chart_paths = {}
        competitor_data = {
            "competitors": [
                {"name": "Competitor A", "price": 29, "positioning": "Budget", "features": "Basic PM", "source_url": "https://example.com"}
            ],
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000, "source_url": "https://example.com"}
        }
        review_summaries = {
            "sentiment_distribution": {"Positive": 60, "Neutral": 30, "Negative": 10},
            "key_themes": ["Easy to use", "Good value"],
            "summary": "Generally positive"
        }
        chart_data = {
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000},
            "competitors": [{"name": "Competitor A", "price": 29}]
        }
        
        pdf_path = assemble_pdf(
            startup_idea=startup_idea,
            report_draft=report_draft,
            chart_paths=chart_paths,
            competitor_data=competitor_data,
            review_summaries=review_summaries,
            chart_data=chart_data
        )
        
        assert pdf_path is not None
        assert os.path.exists(pdf_path)
        assert pdf_path.endswith(".pdf")
        assert os.path.getsize(pdf_path) > 1000  # PDF should be at least 1KB
        
        # Verify it's a valid PDF by checking header
        with open(pdf_path, "rb") as f:
            header = f.read(5)
            assert header == b"%PDF-"
        
        os.remove(pdf_path)

    def test_assemble_pdf_with_charts(self):
        startup_idea = "Test idea"
        report_draft = "# Report\n\nTest content"
        
        # Generate actual charts to include
        chart_data = {
            "competitors": [{"name": "A", "price": 29}, {"name": "B", "price": 49}],
            "market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000}
        }
        review_summaries = {
            "sentiment_distribution": {"Positive": 60, "Neutral": 30, "Negative": 10}
        }
        full_chart_data = {**chart_data, **review_summaries}
        
        from report.chart_builder import generate_all_charts
        chart_paths = generate_all_charts(full_chart_data)
        
        competitor_data = {"competitors": [{"name": "A", "price": 29, "positioning": "Budget", "features": "Basic", "source_url": "https://example.com"}]}
        chart_data_full = {"market_size": {"tam": 10000000000, "sam": 2000000000, "som": 500000000}}
        
        pdf_path = assemble_pdf(
            startup_idea=startup_idea,
            report_draft=report_draft,
            chart_paths=chart_paths,
            competitor_data=competitor_data,
            review_summaries=review_summaries,
            chart_data=chart_data_full
        )
        
        assert pdf_path is not None
        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 5000  # With charts should be larger
        
        with open(pdf_path, "rb") as f:
            header = f.read(5)
            assert header == b"%PDF-"
        
        # Cleanup
        os.remove(pdf_path)
        for path in chart_paths.values():
            if os.path.exists(path):
                os.remove(path)

    def test_assemble_pdf_empty_data(self):
        """Test PDF generation with minimal/empty data"""
        pdf_path = assemble_pdf(
            startup_idea="Test idea",
            report_draft="Minimal report",
            chart_paths={},
            competitor_data={},
            review_summaries={},
            chart_data={}
        )
        
        assert pdf_path is not None
        assert os.path.exists(pdf_path)
        assert os.path.getsize(pdf_path) > 0
        
        with open(pdf_path, "rb") as f:
            header = f.read(5)
            assert header == b"%PDF-"
        
        os.remove(pdf_path)