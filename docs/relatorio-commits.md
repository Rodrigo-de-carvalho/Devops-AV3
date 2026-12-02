# Relatório de commits — AV3 de DevOps

- **Aluno:** Rodrigo de Carvalho Costa
- **Usuário no GitHub:** [Rodrigo-de-carvalho](https://github.com/Rodrigo-de-carvalho)
- **Repositório:** <https://github.com/Rodrigo-de-carvalho/Devops-AV3>
- **Entrega:** individual. Todos os commits, o pull request, as aprovações no
  Environment `production` e as configurações de Secrets, Aiven, GitLab e
  Render foram feitos pela conta acima.

## Commits na `main`

| # | Commit | Data | O que mudou | Arquivos |
|---|---|---|---|---|
| 1 | [`e5921be`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/e5921be) | 29/11/2026 | Ponto de partida: repositório-modelo do Projeto 0 fornecido pelo professor | 22 arquivos |
| 2 | [`cebe829`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/cebe829) | 29/11/2026 | Primeira versão do tema do app (pedidos de microcrédito), com 5 campos e testes | 6 arquivos |
| 3 | [`0ce8b1b`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/0ce8b1b) | 29/11/2026 | Terraform com validação de plano `free-*` e do nome `equipe-N-pg`; novo workflow *Terraform - Check* (fmt e validate em todo push); plan em todo pull request | 3 arquivos |
| 4 | [`690597a`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/690597a) | 29/11/2026 | README de reprodução, ADR-001 e diagrama de arquitetura | 4 arquivos |
| 5 | [`2338697`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/2338697) | 29/11/2026 | Rodapé do app com links para `/healthz` e para a API | 2 arquivos |
| 6 | [`fdf918b`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/fdf918b) | 29/11/2026 | Correção da região para `do-nyc`: o plano gratuito da Aiven só é criado na DigitalOcean ou na UpCloud | 1 arquivo |
| 7 | [`ee14529`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/ee14529) | 29/11/2026 | **Tema definitivo:** Biblioteca Comunitária (acervo de livros), com 5 campos, validações e testes | 6 arquivos |
| 8 | [`78f7303`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/78f7303) | 29/11/2026 | Database `biblioteca` no Terraform; README, ADR e diagrama do tema novo | 5 arquivos |
| 9 | [`f57290d`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/f57290d) | 29/11/2026 | Outputs não sensíveis `service_name` e `database_name` (branch `infra/outputs-identificacao`) | 1 arquivo |
| 10 | [`cce9176`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/cce9176) | 29/11/2026 | Merge do [pull request #1](https://github.com/Rodrigo-de-carvalho/Devops-AV3/pull/1) | 1 arquivo |

Os commits seguintes a este relatório (documentação final e checklist) também
são do mesmo autor e aparecem em
<https://github.com/Rodrigo-de-carvalho/Devops-AV3/commits/main>.

### Por que o tema mudou no meio do caminho

O primeiro tema escolhido (microcrédito) coincidia com o assunto de um trabalho
de outra disciplina. Para a AV3 ter um tema próprio, ele foi trocado por
**Biblioteca Comunitária** nos commits 7 e 8. A troca passou pelo pipeline
completo: o *Terraform - Apply* substituiu só o database (o serviço
`equipe-1-pg` continuou o mesmo) e os testes rodaram com o tema novo.

## Execuções do pipeline (evidências)

| Workflow | Execução | Resultado | O que mostra |
|---|---|---|---|
| Terraform - Apply | [#1](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46290486415) | falhou no `init` | Primeiro push, antes de configurar os secrets do state remoto |
| Terraform - Apply | [#2](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46300259748) | falhou no `apply` | Aprovado no `production`; a Aiven recusou a região `aws-us-east-1` para plano gratuito (`403 ServiceCreate`) |
| Terraform - Apply | [#3](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46300505368) | sucesso | Aprovado no `production`; criou `equipe-1-pg`, o database e o usuário `app_user` em `do-nyc` |
| Terraform - Apply | [#4](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46302156314) | sucesso | Disparado pelo push em `terraform/`; aprovado; trocou o database para `biblioteca` sem recriar o serviço (state remoto funcionando) |
| Terraform - Plan | [PR #1](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46303608525) | sucesso | `fmt`, `validate` e `plan` no pull request; o plano mostra só os outputs novos e nenhuma mudança de infraestrutura |
| Terraform - Apply | [#5](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46303701425) | sucesso | Merge do PR #1 na `main`, aprovado; aplicou só os outputs, sem recriar o banco |
| Terraform - Destroy | [#1](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46304792886) | sucesso | Exige digitar `DESTRUIR` e aprovação no `production`; removeu o serviço, o database e o usuário (projeto da Aiven ficou vazio) |
| Terraform - Apply | [#6](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46316824435) | sucesso | Aprovado; recriou tudo do zero depois do destroy |
| App - Testes e deploy | [execução](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46302156247) | sucesso (2ª tentativa) | flake8 + pytest com PostgreSQL de teste, deploy hook do Render e health check 200 |
| Terraform - Check | [lista](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/workflows/terraform-check.yml) | sucesso | `fmt -check` e `validate` em todo push, inclusive na branch do PR |

## Resultado

- Aplicação: <https://biblioteca-comunitaria-gz1i.onrender.com>
- Health check: <https://biblioteca-comunitaria-gz1i.onrender.com/healthz>
  (`{"status": "ok"}`, HTTP 200)
- Banco: serviço `equipe-1-pg` (PostgreSQL, plano `free-1-1gb`, DigitalOcean
  Nova York) com o database `biblioteca`, criado e mantido só pelo Terraform.
