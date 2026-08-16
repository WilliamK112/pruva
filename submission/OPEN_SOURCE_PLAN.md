# Open Source Plan

- **License:** Apache-2.0
- **What is open:** runtime, schemas, skill registry contract, tool contract, incident example pack, tests, docs
- **What is not bundled:** model API keys, customer data, production credentials
- **Third parties:** Python stdlib + FastAPI/Pydantic/Uvicorn; optional LLM providers; AgentTeams is a *runtime you deploy beside us*, not vendored
- **Contribution:** issues + skill packs under `skills/`; no drive-by cloud lock-in
- **Boundary:** Pruva is the settlement plane. AgentTeams, Higress, Nacos remain upstream projects we adapt to
