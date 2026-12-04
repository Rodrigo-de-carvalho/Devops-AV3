# Checklist de entrega — Projeto 0

Marque cada item só depois de verificar. Cole o link da evidência ao lado.

> As execuções de *Apply* e *Destroy* citadas abaixo são anteriores à reorganização do histórico, em 02/12/2026.

## Infraestrutura
- [x] `terraform apply` a partir de um repositório limpo cria banco, database e usuário — [Apply #3](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46300505368)
- [x] Nenhum valor fixo (token, senha, nome de projeto) nos arquivos `.tf` — [`terraform/`](terraform/) (tudo vem de `TF_VAR_*`)
- [x] Outputs de senha e URI marcados como `sensitive` — [`outputs.tf`](terraform/outputs.tf)
- [x] `terraform destroy` remove tudo o que foi criado — [Destroy #1](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46304792886), seguido do [Apply #6](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46316824435) que recriou tudo

## Pipeline
- [x] Todo pull request roda `fmt -check`, `validate` e `plan` — [Plan do PR #2](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/47249757727)
- [x] O `apply` só roda na `main` e só depois da aprovação de um revisor — Environment `production` com *Required reviewers* ([Apply #4](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46302156314))
- [x] O state persiste: duas execuções seguidas do `apply` não dão erro nem recriam o banco — [Apply #4](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/46302156314); o [Plan do PR #2](https://github.com/Rodrigo-de-carvalho/Devops-AV3/actions/runs/47249757727) mostra *No changes*

## Aplicação
- [x] A URL pública abre e permite criar, listar, editar e excluir — <https://biblioteca-comunitaria-gz1i.onrender.com>
- [x] Os dados continuam lá depois de reiniciar a aplicação — o banco fica na Aiven, fora do container do Render
- [x] `/healthz` responde 200 com banco ativo e 503 sem conexão — [/healthz](https://biblioteca-comunitaria-gz1i.onrender.com/healthz) e teste `test_healthz_sem_banco`

## Segurança e custo
- [x] Todos os serviços usam plano gratuito, sem cartão cadastrado — Aiven `free-1-1gb`, Render Free, GitLab Free, GitHub Free
- [x] Nenhum segredo no histórico do Git (se houve, o token foi revogado)

## Documentação
- [x] O README permite a outra equipe reproduzir o projeto em menos de 1 hora — [README](README.md)
- [x] O ADR-001 compara pelo menos duas alternativas e justifica a escolha — [ADR-001](docs/adr-001.md)
- [x] O diagrama mostra GitHub, Actions, Aiven, Render e o caminho dos segredos — [arquitetura](docs/arquitetura.md)
- [x] Relatório de commits identificando o autor — [relatório](docs/relatorio-commits.md)
