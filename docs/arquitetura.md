# Arquitetura — Biblioteca Comunitária

![Diagrama de arquitetura](arquitetura.png)

A mesma visão em Mermaid (o GitHub desenha automaticamente):

```mermaid
flowchart LR
  Dev[Desenvolvedor edita no GitHub] --> Repo[(Repositório Devops-AV3)]
  Repo -->|todo push| Check[Actions: fmt -check e validate]
  Repo -->|pull request| Plan[Actions: fmt, validate e plan]
  Repo -->|merge na main + aprovação no Environment production| Apply[Actions: terraform apply]
  Apply -->|API da Aiven| PG[(PostgreSQL na Aiven: equipe-N-pg / database biblioteca)]
  Apply -->|lê e grava o state| State[(State remoto no GitLab)]
  Plan -->|lê o state| State
  Repo -->|push em app/| CI[Actions: flake8, pytest e deploy hook]
  CI -->|deploy hook| Render[Render: Flask + gunicorn em Docker]
  CI -->|GET /healthz| Render
  Render -->|AIVEN_DB_URL, SSL| PG
  Usuario[Usuário] -->|HTTPS| Render
```

## Fluxo

1. Toda alteração entra no GitHub. Em **todo push** o workflow *Terraform -
   Check* roda `terraform fmt -check` e `terraform validate`.
2. Em **todo pull request** o workflow *Terraform - Plan* mostra o plano no
   resumo da execução, lendo o state remoto do GitLab.
3. Quando algo em `terraform/` chega na `main`, o *Terraform - Apply* espera a
   **aprovação de um revisor** no Environment `production` e só então aplica.
4. Alterações em `app/` disparam o *App - Testes e deploy*: lint (flake8) e
   testes (pytest) contra um PostgreSQL de teste; na `main`, chama o deploy hook
   do Render e confere o `/healthz` até a aplicação responder 200.
5. O *Terraform - Destroy* é manual, exige digitar `DESTRUIR` e também passa
   pela aprovação do Environment.

## Caminho dos segredos

| Segredo | Onde fica | Quem usa |
|---|---|---|
| `AIVEN_API_TOKEN`, `AIVEN_PROJECT` | Secrets do GitHub (Actions) | Workflows do Terraform (`TF_VAR_*`) |
| `TF_STATE_ADDRESS`, `TF_STATE_USERNAME`, `TF_STATE_PASSWORD` | Secrets do GitHub (Actions) | Workflows do Terraform (`TF_HTTP_*`) |
| `RENDER_DEPLOY_HOOK_URL`, `APP_HEALTHCHECK_URL` | Secrets do GitHub (Actions) | Workflow do app |
| `AIVEN_DB_URL` | Variável de ambiente no Render | Aplicação Flask |
| Senha do `avnadmin` e URI completa | Console da Aiven e output `app_db_uri` (marcado `sensitive`) | Quem configura o Render |

Valores **não sensíveis** ficam em *Variables* do GitHub: `PG_PLAN`
(`free-1-1gb`), `CLOUD_NAME` e `SERVICE_NAME`. Nenhum segredo aparece no
código, nos arquivos `.tf`, nos logs do pipeline ou no histórico do Git.
