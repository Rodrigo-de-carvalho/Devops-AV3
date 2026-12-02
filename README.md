# Biblioteca Comunitária — CRUD sobre PostgreSQL gerenciado (Aiven + Terraform)

Projeto 0 da disciplina **DevOps — Entrega e Integração Contínua** (UNIJORGE,
2026.2), entregue na **AV3** por **Rodrigo de Carvalho Costa**, **Gabriel Coelho de Jesus Lopes**, **Giovana Amaral Dos Santos** e **Victor Da Costa Cruz**.

Aplicação web para cadastrar o **acervo de livros de uma biblioteca
comunitária**. O banco é um **PostgreSQL gerenciado na Aiven**, criado por
**Terraform** e executado por um **pipeline no GitHub Actions**; a aplicação
roda no **Render**. Tudo foi feito pelo navegador e em planos gratuitos.

- **Aplicação no ar:** <https://biblioteca-comunitaria-gz1i.onrender.com>
- **Health check:** <https://biblioteca-comunitaria-gz1i.onrender.com/healthz> (200 com banco ativo, 503 sem conexão)
- **API:** <https://biblioteca-comunitaria-gz1i.onrender.com/api/livros>
- **Decisão de arquitetura:** [`docs/adr-001.md`](docs/adr-001.md)
- **Arquitetura e caminho dos segredos:** [`docs/arquitetura.md`](docs/arquitetura.md)
- **Checklist de entrega:** [`CHECKLIST.md`](CHECKLIST.md)
- **Relatório de commits:** [`docs/relatorio-commits.md`](docs/relatorio-commits.md)

![Diagrama de arquitetura](docs/arquitetura.png)

## O tema

Entidade principal: **livro** (tabela `livros`).

| Campo | Tipo no banco | Tipo na tela | Regra |
|---|---|---|---|
| `titulo` | `TEXT` | texto | obrigatório |
| `autor` | `TEXT` | texto | obrigatório |
| `ano_publicacao` | `INTEGER` | número | de 1450 até o ano atual |
| `exemplares` | `INTEGER` | número | de 1 a 999 |
| `situacao` | `TEXT` + `CHECK` | lista | disponível, emprestado, reservado ou em manutenção |

Os cinco campos aparecem no banco, no formulário, na listagem, na API
(`/api/livros`) e nos testes. A aplicação oferece as quatro operações:
**criar, listar, editar e excluir**.

## O que há aqui

```
.
├── terraform/                 # Infraestrutura na Aiven
│   ├── main.tf                # provider, serviço PostgreSQL, database e usuário
│   ├── variables.tf           # entradas, com validação (plano free-*, nome equipe-N-pg)
│   ├── outputs.tf             # saídas (a URI é sensitive)
│   └── backend.tf             # state remoto no GitLab (backend http)
├── app/                       # Aplicação Flask (CRUD) e testes
│   ├── app.py  db.py          # rotas, validação e acesso ao banco
│   ├── templates/  static/
│   ├── tests/test_app.py
│   ├── Dockerfile  requirements.txt  .env.example
├── .github/workflows/
│   ├── terraform-check.yml    # todo push: fmt -check e validate
│   ├── terraform-plan.yml     # todo pull request: fmt, validate e plan
│   ├── terraform-apply.yml    # main: apply, só após aprovação
│   ├── terraform-destroy.yml  # manual: remove tudo (digitar DESTRUIR)
│   └── app-ci-cd.yml          # lint, testes, deploy no Render e health check
├── docs/
│   ├── adr-001.md             # por que PostgreSQL gerenciado na Aiven
│   ├── arquitetura.md         # diagrama e caminho dos segredos
│   ├── arquitetura.png
│   └── relatorio-commits.md   # commits e execuções do pipeline
└── CHECKLIST.md               # critérios de aceite
```

## Como reproduzir (menos de 1 hora, só pelo navegador)

Contas necessárias, todas gratuitas e sem cartão: **GitHub**, **Aiven**,
**GitLab** e **Render**.

### 1. Repositório
Faça um fork deste repositório ou crie um novo e envie estes arquivos. Use
repositório **público**: em repositório privado do plano gratuito o GitHub não
permite *Required reviewers* nos Environments.

### 2. Aiven: projeto, token e valores do plano
1. Crie a conta em [aiven.io](https://aiven.io) e um **Project** (aqui:
   `devops-av3`).
2. Em **User information (ícone de pessoa) → Tokens → Generate token**, gere um
   token de API. Copie na hora: ele só aparece uma vez.
3. Valores usados pelo Terraform:
   - plano gratuito: `free-1-1gb`;
   - nuvem: uma região que aceita o plano gratuito. Hoje a Aiven só cria
     serviços gratuitos na **DigitalOcean** ou na **UpCloud**; aqui foi usada
     `do-nyc` (DigitalOcean, Nova York), perto do Render em Virginia. Com uma
     região da AWS o `apply` falha com `403 ServiceCreate`.
   Não crie o serviço pelo console: quem cria é o Terraform.

### 3. State remoto no GitLab
1. Crie a conta em [gitlab.com](https://gitlab.com) e um projeto vazio
   (**New project → Create blank project**). Anote o **Project ID**
   (aparece na página do projeto e em Settings → General).
2. Em **Preferences → Access tokens → Add new token**, crie um token com o
   escopo `api`.
3. O endereço do state fica assim (o nome no final é livre):
   `https://gitlab.com/api/v4/projects/<PROJECT_ID>/terraform/state/<NOME_DO_STATE>`

### 4. Secrets e variáveis no GitHub
Em **Settings → Secrets and variables → Actions**:

| Secret | Valor |
|---|---|
| `AIVEN_API_TOKEN` | token da Aiven (passo 2) |
| `AIVEN_PROJECT` | nome do projeto na Aiven |
| `TF_STATE_ADDRESS` | endereço do state (passo 3) |
| `TF_STATE_USERNAME` | seu usuário do GitLab |
| `TF_STATE_PASSWORD` | token do GitLab |
| `RENDER_DEPLOY_HOOK_URL` | deploy hook do Render (passo 7) |
| `APP_HEALTHCHECK_URL` | URL pública do app, sem barra no fim (passo 7) |

| Variable (não sensível) | Valor |
|---|---|
| `PG_PLAN` | `free-1-1gb` |
| `CLOUD_NAME` | `do-nyc` |
| `SERVICE_NAME` | `equipe-<número>-pg` |

### 5. Environment com aprovação
**Settings → Environments → New environment** `production` → marque
**Required reviewers** e escolha quem aprova. Sem essa aprovação o `apply` e o
`destroy` não começam.

### 6. Criar o banco
1. **Actions → Terraform - Apply (main, com aprovação) → Run workflow**.
2. Na execução, clique em **Review deployments → production → Approve and
   deploy**.
3. Confira o serviço `equipe-<número>-pg` no console da Aiven (status
   *Running*), com o database `biblioteca`.

### 7. Publicar a aplicação no Render
1. **New → Web Service**, conecte o repositório, **Language: Docker**,
   **Root Directory: `app`**, plano **Free**.
2. Em **Environment**, crie `AIVEN_DB_URL` com a **Service URI** do console da
   Aiven, trocando `defaultdb` por `biblioteca` (mantenha `?sslmode=require`).
3. Em **Settings**: **Health Check Path** `/healthz` e **Auto-Deploy: Off**
   (quem faz o deploy é o pipeline).
4. Copie o **Deploy Hook** para o secret `RENDER_DEPLOY_HOOK_URL` e a URL
   pública para `APP_HEALTHCHECK_URL`.

### 8. Trabalhar com pull requests
- Mudanças em `terraform/`: abra um pull request; o **Plan** mostra o que vai
  mudar. Depois do merge, o **Apply** pede aprovação.
- Mudanças em `app/`: o **App - Testes e deploy** sobe um PostgreSQL de teste,
  roda flake8 e pytest e, na `main`, faz o deploy e o health check.

### 9. Destruir tudo (depois da nota)
**Actions → Terraform - Destroy (manual) → Run workflow**, digite `DESTRUIR` e
aprove. Isso remove o serviço, o database e o usuário criados.

## Rodar os testes

Os testes são de integração e precisam de um PostgreSQL em `AIVEN_DB_URL`. No
GitHub Actions isso é automático (serviço `postgres:16`). Eles cobrem o CRUD
completo com os cinco campos, a validação de cada campo (400), os registros
inexistentes (404) e o `/healthz` com e sem banco (200 e 503).

## Segurança e custo

- Todos os serviços usam plano gratuito, sem cartão: Aiven `free-1-1gb`,
  Render Free, GitLab Free e GitHub Free.
- Nenhum segredo no código: tokens e senhas ficam nos Secrets do GitHub e no
  Environment do Render. `.env`, `*.tfvars` e arquivos de state estão no
  `.gitignore`. A variável `pg_plan` só aceita planos `free-*`.
- **Segredo vazou?** Revogue o token na hora, gere outro e atualize o secret.
- O serviço gratuito da Aiven **desliga por inatividade**: antes de apresentar,
  confira o console e religue se preciso.

## Problemas comuns

| Sintoma | Causa provável | O que fazer |
|---|---|---|
| `terraform init` falha no backend | Secret `TF_STATE_*` vazio ou token sem escopo `api` | Conferir endereço, usuário e token do GitLab |
| Erro de validação em `pg_plan` | Plano diferente de `free-*` | Usar `free-1-1gb` |
| `403 ServiceCreate: Creating free services to aws-... is not possible` | Plano gratuito só existe na DigitalOcean ou na UpCloud | Trocar `CLOUD_NAME` para `do-nyc` (ou outra `do-*`/`upcloud-*`) e rodar o Apply de novo |
| "Already exists" no `apply` | State não foi guardado | Revisar o passo 3 |
| O job de apply nunca começa | Aguardando aprovação | Abrir a execução e clicar em **Review deployments** |
| O app responde 503 no `/healthz` | Banco desligado ou URI errada | Religar o serviço na Aiven; conferir a URI com `biblioteca` e `sslmode=require` |

## Créditos

Ponto de partida: repositório-modelo do Projeto 0, fornecido pelo professor
Marcelo Neto Wanderley. Adaptação do tema, validações, testes, pipeline de
checagem em todo push, ADR, diagrama e documentação: Rodrigo de Carvalho Costa.
