import chromadb


client = chromadb.PersistentClient(
    path="./chroma_db"
)

collection = client.get_or_create_collection(
    name="startup_projects"
)


def add_project_documents(
    project_id: int,
    project_name: str,
    description: str,
    target_market: str,
    technical_analysis: str = "",
    marketing_analysis: str = "",
    risk_analysis: str = "",
    chief_of_staff_analysis: str = "",
    final_report: str = "",
) -> None:

    documents = [
        f"""
Project Name:
{project_name}

Description:
{description}

Target Market:
{target_market}
""",

        f"""
Technical Analysis:
{technical_analysis}
""",

        f"""
Marketing Analysis:
{marketing_analysis}
""",

        f"""
Risk Analysis:
{risk_analysis}
""",

        f"""
Chief of Staff Analysis:
{chief_of_staff_analysis}
""",

        f"""
Final Report:
{final_report}
""",
    ]

    ids = [
        f"project-{project_id}-basic",
        f"project-{project_id}-technical",
        f"project-{project_id}-marketing",
        f"project-{project_id}-risk",
        f"project-{project_id}-chief-of-staff",
        f"project-{project_id}-final-report",
    ]

    metadatas = [
        {
            "project_id": project_id,
            "type": "project",
        },
        {
            "project_id": project_id,
            "type": "technical",
        },
        {
            "project_id": project_id,
            "type": "marketing",
        },
        {
            "project_id": project_id,
            "type": "risk",
        },
        {
            "project_id": project_id,
            "type": "chief_of_staff",
        },
        {
            "project_id": project_id,
            "type": "final_report",
        },
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
    )


def search_project_context(
    project_id: int,
    question: str,
    n_results: int = 4,
) -> list[str]:

    results = collection.query(
        query_texts=[question],
        n_results=n_results,
        where={
            "project_id": project_id
        },
    )

    return results.get(
        "documents",
        [[]],
    )[0]