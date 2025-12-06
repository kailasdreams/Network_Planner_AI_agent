#!/usr/bin/env python
import sys
import warnings
import os
from datetime import datetime
from pathlib import Path

from f5_load_balancers.crew import F5LoadBalancers
from f5_load_balancers.document_converter import convert_output

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the crew and convert output to DOCX or PDF format.
    Usage: python main.py [docx|pdf]
    Or set OUTPUT_FORMAT environment variable: export OUTPUT_FORMAT=docx
    """
    inputs = {
        'topic': 'F5 Load Balancers',
        'network_requirement': 'Enterprise network design diagram of infrastructure with high availability, security, and scalability requirements. The network needs to support multiple web applications, handle high traffic volumes, provide DDoS protection, implement next-generation firewall capabilities, and ensure 99.9% uptime.',
        'current_year': str(datetime.now().year)
    }

    # Get output format from command line argument, environment variable, or default to PDF
    if len(sys.argv) > 1 and sys.argv[1].lower() in ['docx', 'pdf']:
        output_format = sys.argv[1].lower()
    else:
        output_format = os.getenv('OUTPUT_FORMAT', 'pdf').lower()
        if output_format not in ['docx', 'pdf']:
            output_format = 'pdf'  # Default to PDF if invalid format

    try:
        result = F5LoadBalancers().crew().kickoff(inputs=inputs)
        
        # Convert markdown output to requested format
        markdown_file = 'network_management_plan.md'
        if os.path.exists(markdown_file):
            print(f"\nConverting output to {output_format.upper()} format...")
            output_file = convert_output(markdown_file, output_format)
            print(f"Output saved to: {output_file}")
        else:
            print(f"Warning: Markdown file '{markdown_file}' not found. Skipping conversion.")
        
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "topic": "F5 Load Balancers",
        "network_requirement": "Enterprise network infrastructure with high availability, security, and scalability requirements. The network needs to support multiple web applications, handle high traffic volumes, provide DDoS protection, implement next-generation firewall capabilities, and ensure 99.9% uptime.",
        'current_year': str(datetime.now().year)
    }
    try:
        F5LoadBalancers().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        F5LoadBalancers().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "topic": "F5 Load Balancers",
        "network_requirement": "Enterprise network infrastructure with high availability, security, and scalability requirements. The network needs to support multiple web applications, handle high traffic volumes, provide DDoS protection, implement next-generation firewall capabilities, and ensure 99.9% uptime.",
        "current_year": str(datetime.now().year)
    }

    try:
        F5LoadBalancers().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload and convert output to DOCX or PDF format.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "topic": "F5 Load Balancers",
        "network_requirement": "Enterprise network infrastructure with high availability, security, and scalability requirements. The network needs to support multiple web applications, handle high traffic volumes, provide DDoS protection, implement next-generation firewall capabilities, and ensure 99.9% uptime.",
        "current_year": str(datetime.now().year)
    }

    # Get output format from command line argument, environment variable, or default to PDF
    if len(sys.argv) > 2 and sys.argv[2].lower() in ['docx', 'pdf']:
        output_format = sys.argv[2].lower()
    else:
        output_format = os.getenv('OUTPUT_FORMAT', 'pdf').lower()
        if output_format not in ['docx', 'pdf']:
            output_format = 'pdf'  # Default to PDF if invalid format

    try:
        result = F5LoadBalancers().crew().kickoff(inputs=inputs)
        
        # Convert markdown output to requested format
        markdown_file = 'network_management_plan.md'
        if os.path.exists(markdown_file):
            print(f"\nConverting output to {output_format.upper()} format...")
            output_file = convert_output(markdown_file, output_format)
            print(f"Output saved to: {output_file}")
        else:
            print(f"Warning: Markdown file '{markdown_file}' not found. Skipping conversion.")
        
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
