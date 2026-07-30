# 🤖 Agência-Agents

**Multi-Agent AI CRM System** — 7 AI agents that automate the complete commercial pipeline for tech agencies: prospecting → qualification → closing → delivery → post-sale.

## Architecture

```
BDR (research) → SDR (WhatsApp) → BDR (10 questions) → AE (close)
                                                        ↓
AM (post-sale) ← Analyst (QA) ← Builder (builds site) ←
```

## Agents

| Agent | Role | Tools |
|-------|------|-------|
| **BDR** | Prospect research & deep qualification | Google scraping, BANT scoring, 10 discovery questions |
| **SDR** | Initial outreach | WhatsApp messages, lead qualification |
| **AE** | Deal closing | Proposal generation, negotiation, contracts |
| **Builder** | Site generation | HTML/CSS/JS responsive site creation |
| **Analyst** | Quality assurance | SEO, accessibility, performance scoring |
| **AM** | Account management | Onboarding, upsell, health checks, retention |
| **WhatsApp** | Communication | Evolution API integration, bulk messaging |

## Pipeline Stages

`NEW → CONTACTED → QUALIFIED → PROPOSAL → NEGOTIATION → CLOSED_WON / CLOSED_LOST → CHURNED`

## Quick Start

```bash
pip install -r requirements.txt
python cli.py pipeline      # View pipeline
python cli.py agents         # List agents
python cli.py --help         # All commands
```

## Dashboard

```bash
python run_dashboard.py
# Open http://localhost:5001
```

## Tech Stack

- **Language:** Python 3.11+
- **Framework:** Pydantic (data models), Flask (dashboard)
- **AI:** Compatible with any LLM (Anthropic, OpenAI, Ollama)
- **Communications:** Evolution API (WhatsApp)
- **Storage:** JSON file-based (pluggable to PostgreSQL/Supabase)

## Sample Output

```
📊 PIPELINE COMERCIAL
Total de leads: 14
Leads ativos: 14
Taxa de conversão: 0.0%

📍 Por estágio:
   🆕 new:          5 ████████████
   📞 contacted:    3 ███████
   ✅ qualified:    2 █████
   📄 proposal:     2 █████
   💰 negotiation:  1 ██
   🎉 closed_won:   1 ██
```

---

*Built by [GTM Dev](https://github.com/gtmdev-br)*
