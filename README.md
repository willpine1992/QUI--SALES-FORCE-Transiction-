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

## Salvar os dados no Supabase

Sem configuração, o painel salva em `dados/estado.json`. Para salvar na nuvem:

1. Crie um projeto em https://supabase.com.
2. No **SQL Editor**, rode o conteúdo de `supabase/schema.sql`.
3. Em **Project Settings → API**, copie a **Project URL** e a chave **secreta** (`sb_secret_...` ou `service_role`).
4. Preencha os segredos, a partir de `.streamlit/secrets.toml.example`:
   - local: crie `.streamlit/secrets.toml` (fica fora do Git);
   - Streamlit Cloud: cole em **Settings → Secrets** do app.

Na primeira vez que abrir conectado ao Supabase, o que estiver no `dados/estado.json` local é copiado para lá.
O `APP_PASSWORD` é opcional e pede uma senha antes de abrir o painel.

A chave secreta dá acesso total ao banco: nunca coloque em código nem no GitHub.
