"""Group a flat skill list under headings for the PDF. Display only."""

_GROUPS = {
    "Languages": (
        "python, typescript, javascript, c++, c++20, c, c#, sql, java, go, golang, rust, ruby, php, kotlin, "
        "swift, scala, r, matlab, bash, dart, html, css, html/css, perl, lua, haskell, elixir, julia, solidity"
    ),
    "Web & Backend": (
        "rest, rest api, rest apis, fastapi, flask, django, node.js, express, react, react native, next.js, vue, "
        "angular, svelte, redux, tailwind, tailwind css, expo, graphql, grpc, spring, spring boot, .net, websockets, "
        "postgresql, mysql, sqlite, mongodb, redis, supabase, firebase, dynamodb, elasticsearch, sql server, kafka, "
        "microservices"
    ),
    "AI & Data": (
        "llm, llms, llm apis, prompt design, prompt engineering, structured outputs, embeddings, rag, langchain, "
        "ollama, pytorch, tensorflow, keras, onnx, onnx runtime, scikit-learn, opencv, hugging face, "
        "machine learning, deep learning, nlp, computer vision, pandas, numpy, spark, airflow, dbt, snowflake, "
        "bigquery, databricks, tableau, power bi, dax, excel, etl, data modeling, microsoft fabric, jupyter"
    ),
    "Cloud & Tools": (
        "docker, kubernetes, github actions, ci/cd, aws, s3, ecs, ecr, ec2, lambda, azure, microsoft azure, "
        "azure devops, gcp, terraform, ansible, jenkins, linux, git, github, gitlab, cmake, nginx, prometheus, "
        "grafana, datadog, jira, figma, postman, pytest, playwright, jest, cypress, selenium, catch2, libfuzzer, junit"
    ),
}
_LOOKUP = {s.strip(): name for name, skills in _GROUPS.items() for s in skills.split(",")}


def group_skills(skills: list[str]) -> list[dict]:
    """[{name, skills}], keeping the given order inside each group. Every skill
    appears once; ones we don't know go last under Other. If most are unknown,
    grouping would mislead, so everything stays on one Technical line."""
    groups: dict[str, list[str]] = {name: [] for name in [*_GROUPS, "Other"]}
    for skill in skills:
        groups[_LOOKUP.get(skill.strip().lower(), "Other")].append(skill)
    if len(groups["Other"]) * 2 > len(skills):
        return [{"name": "Technical", "skills": list(skills)}]
    return [{"name": n, "skills": s} for n, s in groups.items() if s]
