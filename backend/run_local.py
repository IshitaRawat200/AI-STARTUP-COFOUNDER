from app.db import init_db
from app.graph.workflow import graph


def main():

    init_db()

    project = {
        "project_id": 1,
        "project_name": "AI Fitness Coach",
        "description": (
            "An AI-powered fitness coach for beginners "
            "that creates personalized workout plans "
            "and provides daily guidance."
        ),
        "target_market": "College students and young professionals",
        "budget": "₹5 lakh",
        "timeline": "3 months",
    }

    config = {
        "configurable": {
            "thread_id": "project-1",
        }
    }

    result = graph.invoke(
        project,
        config,
    )

    print("\n=== FINAL REPORT ===")

    print(
        result["final_report"].model_dump_json(
            indent=2
        )
    )


if __name__ == "__main__":
    main()