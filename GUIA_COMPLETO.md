# 🚀 Guia Completo - Sistema Multi-Agent para Agência

## 📋 Índice
1. [Visão Geral](#visão-geral)
2. [Instalação](#instalação)
3. [Fluxo Completo](#fluxo-completo)
4. [Comandos por Agente](#comandos-por-agente)
5. [Exemplo Prático](#exemplo-prático)

---

## 🎯 Visão Geral

### Os 6 Agentes + WhatsApp

| Agente | Função | Aciona |
|--------|--------|--------|
| 🔍 **BDR Pesquisa** | Busca empresas no Google | Nicho definido |
| 📱 **WhatsApp** | Conecta via QR Code | Início do dia |
| 🎯 **SDR** | Abordagem inicial | Leads novos |
| 📊 **BDR Qualifica** | 10 perguntas | Leads interessados |
| 💼 **AE** | Fecha venda | Leads qualificados |
| 🏗️ **Builder** | Cria sites | Venda fechada |
| 🔍 **Analyst** | QA do site | Site pronto |
| 🤝 **AM** | Pós-venda | Cliente aprovado |

---

## 🚀 Instalação

```bash
cd /Users/gustavo/agencia-agents

# Instalar dependências
pip3 install pydantic click python-dateutil requests beautifulsoup4 lxml qrcode pillow jinja2

# Testar instalação
python3 cli.py --help
```

---

## 🔄 Fluxo Completo

```
┌─────────────────────────────────────────────────────────────────────┐
│ 1. BDR PESQUISA                                                     │
│    python3 cli.py bdr search --niche "clínica" --location "SP"     │
│    → Encontra 20 empresas com WhatsApp                             │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 2. WHATSAPP CONECTA                                                 │
│    python3 cli.py whatsapp connect                                  │
│    → Gera QR Code para escanear                                    │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 3. SDR ABORDA                                                       │
│    python3 cli.py whatsapp send-message <lead_id>                   │
│    → Envia mensagem de prospecção                                  │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 4. BDR QUALIFICA (10 PERGUNTAS)                                     │
│    python3 cli.py qualification questions <lead_id>                 │
│    → Gera 10 perguntas de descoberta                               │
│    python3 cli.py qualification process <lead_id> --answers '{}'   │
│    → Processa respostas e dá score                                 │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 5. AE FECHA                                                         │
│    python3 cli.py sales proposal <lead_id>                          │
│    → Gera proposta                                                  │
│    python3 cli.py sales close <lead_id> --package project --value 85000 │
│    → Registra venda fechada                                        │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 6. BUILDER CRIA SITE                                                │
│    python3 cli.py builder build <lead_id> --answers '{}'           │
│    → Gera site HTML/CSS/JS responsivo                              │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 7. ANALYST FAZ QA                                                   │
│    python3 cli.py analyst analyze <lead_id> <site_path>            │
│    → Analisa site e dá score                                       │
│    python3 cli.py analyst approve <lead_id> <report_path>          │
│    → Aprova ou reprova site                                        │
└─────────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────────┐
│ 8. AM FAZ ONBOARDING                                                │
│    python3 cli.py accounts onboard <lead_id>                        │
│    → Inicia sequência de onboarding                                │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 📖 Comandos por Agente

### 🔍 BDR - Pesquisa de Nichos

```bash
# Pesquisar empresas de um nicho
python3 cli.py bdr search --niche "clínica odontológica" --location "São Paulo" --limit 20

# Pesquisar em todo Brasil
python3 cli.py bdr search --niche "advogado trabalhista"
```

### 📱 WhatsApp - Conexão e Mensagens

```bash
# Conectar ao WhatsApp (gera QR Code)
python3 cli.py whatsapp connect

# Enviar mensagem para 1 lead
python3 cli.py whatsapp send-message <lead_id>

# Enviar mensagens em lote
python3 cli.py whatsapp bulk-send <lead_id_1> <lead_id_2> <lead_id_3>
```

### 🎯 SDR - Abordagem (automático via WhatsApp)

O SDR usa o WhatsApp para enviar mensagens. Comandos acima já acionam o SDR.

### 📊 BDR - Qualificação (10 Perguntas)

```bash
# Gerar 10 perguntas para lead
python3 cli.py qualification questions <lead_id>

# Processar respostas (substitua pelas respostas reais)
python3 cli.py qualification process <lead_id> \
  --answers '{"1": "Somos uma clínica...", "2": "Google e indicação...", ...}'
```

### 💼 AE - Vendas

```bash
# Gerar proposta
python3 cli.py sales proposal <lead_id> --package project

# Fechar venda
python3 cli.py sales close <lead_id> \
  --package dev_team \
  --value 48000
```

### 🏗️ Builder - Criação de Sites

```bash
# Criar site (respostas das 10 perguntas + info adicional)
python3 cli.py builder build <lead_id> \
  --answers '{"tagline": "Soluções em TI", "description": "Especialistas em...", ...}' \
  --references '["https://site-referencia.com"]'
```

### 🔍 Analyst - QA de Sites

```bash
# Analisar site criado
python3 cli.py analyst analyze <lead_id> <caminho_do_site> \
  --answers '{"tagline": "...", ...}'

# Aprovar/reprovar site
python3 cli.py analyst approve <lead_id> <caminho_do_relatorio.json>
```

### 🤝 AM - Pós-Venda

```bash
# Iniciar onboarding
python3 cli.py accounts onboard <lead_id>

# Ver saúde do cliente
python3 cli.py accounts health <lead_id>

# Identificar upsell
python3 cli.py accounts upsell <lead_id> --package project
```

### 📊 Comandos Gerais

```bash
# Ver pipeline completo
python3 cli.py pipeline

# Ver detalhes de lead
python3 cli.py info <lead_id>

# Listar todos os agentes
python3 cli.py agents
```

---

## 📝 Exemplo Prático - Fluxo Completo

### Passo 1: Pesquisar nicho
```bash
python3 cli.py bdr search --niche "clínica odontológica" --location "São Paulo"
```

### Passo 2: Conectar WhatsApp
```bash
python3 cli.py whatsapp connect
# Escaneie o QR Code gerado
```

### Passo 3: Enviar mensagens
```bash
# Pega os lead_ids do resultado da pesquisa
python3 cli.py whatsapp bulk-send lead_1 lead_2 lead_3
```

### Passo 4: Qualificar interessados
```bash
# Gerar perguntas
python3 cli.py qualification questions lead_1

# Cliente respondeu - processar
python3 cli.py qualification process lead_1 \
  --answers '{
    "1": "Clínica OdontoLife",
    "2": "Google e boca a boca",
    "3": "Falta de site profissional",
    "4": "Perdemos pacientes para concorrentes",
    "5": "Temos site antigo",
    "6": "Ultrapassado, não converte",
    "7": "gostamos do site dentalcorp.com.br",
    "8": "Temos 5000-8000 reais",
    "9": "Até final do mês",
    "10": "Eu sou o dono"
  }'
```

### Passo 5: Fechar venda
```bash
python3 cli.py sales proposal lead_1 --package project
python3 cli.py sales close lead_1 --package project --value 85000
```

### Passo 6: Criar site
```bash
python3 cli.py builder build lead_1 \
  --answers '{
    "tagline": "Sua Clínica no Digital",
    "description": "Especialistas em sites para clínicas",
    "clients": "50",
    "projects": "200",
    "years": "5"
  }'
```

### Passo 7: Analisar site
```bash
python3 cli.py analyst analyze lead_1 generated_sites/site_20260418_... \
  --answers '{"tagline": "Sua Clínica no Digital", ...}'

# Se aprovado
python3 cli.py analyst approve lead_1 analysis_reports/report_....json
```

### Passo 8: Onboarding
```bash
python3 cli.py accounts onboard lead_1
```

---

## 📊 Pacotes de Serviços

| Pacote | Descrição | Valor Sugerido |
|--------|-----------|----------------|
| dev_team | Squad dedicado (mensal) | R$ 48.000/mês |
| project | Projeto sob medida | R$ 85.000 |
| consulting | Consultoria técnica | R$ 23.000 |

---

## 🛠️ Estrutura de Pastas

```
agencia-agents/
├── main.py                 # Modelos e CRM
├── orchestrator.py         # Orquestrador principal
├── cli.py                  # Interface CLI
├── requirements.txt        # Dependências
├── agents/
│   ├── sdr.py             # SDR Agent
│   ├── bdr.py             # BDR Agent (pesquisa + qualificação)
│   ├── ae.py              # AE Agent
│   ├── am.py              # AM Agent
│   ├── whatsapp_agent.py  # WhatsApp Agent
│   ├── builder.py         # Builder Agent
│   └── analyst.py         # Analyst Agent
├── generated_sites/       # Sites criados (auto)
├── analysis_reports/      # Relatórios de QA (auto)
├── bdr_results/           # Pesquisas do BDR (auto)
├── agent_memories/        # Memória dos agentes (auto)
└── crm_data.json          # Dados do CRM (auto)
```

---

## 💡 Dicas de Uso

1. **Pesquisa BDR**: Execute uma vez por semana para cada nicho
2. **WhatsApp**: Conecte no início do dia útil
3. **Bulk send**: Envie mensagens em lotes de 20-30 leads
4. **Qualificação**: Responda as 10 perguntas com calma
5. **Builder**: Use referências reais de sites que o cliente gosta
6. **Analyst**: Sempre analise antes de entregar ao cliente

---

## 🚨 Solução de Problemas

### QR Code não aparece
```bash
# Verifique se a pasta foi criada
ls -la whatsapp_session/
```

### Lead não tem WhatsApp
```bash
# O BDR extrai automaticamente, mas você pode adicionar manualmente
# Edite o CRM ou adicione via código
```

### Site não foi gerado
```bash
# Verifique se as respostas estão em JSON válido
python3 -c "import json; json.loads('{\"key\": \"value\"}')"
```

---

Criado para escalar agências de tech com IA 🚀
