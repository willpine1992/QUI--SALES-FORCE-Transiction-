# Rumo Salesforce — painel de transição de carreira

Painel em Streamlit para acompanhar a transição de carreira de Química para Desenvolvedor Salesforce:
plano por fases com checklist, horas de estudo, funil de oportunidades, radar de vagas compatíveis
com o currículo e renda extra contra a meta. Tema escuro e claro.

## Rodar localmente

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Arquivos

- `app.py` — o painel
- `plano.py` — fases, itens e metas (edite à vontade)
- `storage.py` — salvamento em `dados/estado.json` (fora do Git)
- `dados/radar.json` — vagas do radar e buscas salvas

## Observação sobre hospedagem

No Streamlit Community Cloud o disco é temporário: o `dados/estado.json` é apagado quando o app reinicia.
Para uso contínuo na nuvem, os dados precisam ir para um banco externo.
