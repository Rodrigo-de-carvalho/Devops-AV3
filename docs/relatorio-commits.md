# Relatório de commits — AV3 de DevOps

- **Repositório:** <https://github.com/Rodrigo-de-carvalho/Devops-AV3>
- **Equipe:** Rodrigo de Carvalho Costa, Gabriel Coelho de Jesus Lopes, Giovana Amaral dos Santos, Victor da Costa Cruz
- **Referência:** histórico da branch `main`.

## Quem enviou o quê

| Integrante | Conta no histórico | Commits | O que enviou |
|---|---|---|---|
| Rodrigo de Carvalho Costa | Rodrigo-de-carvalho | 6 | Aplicação (`app/`) e correção da pasta `.github/workflows` |
| Gabriel Coelho de Jesus Lopes | Gabriel Lopes | 4 | Terraform (`terraform/`) |
| Giovana Amaral dos Santos | AthenaTI22 | 2 | Documentação (`docs/`), README e CHECKLIST |
| Victor da Costa Cruz | VictorCosta18 | 9 | Workflows do GitHub Actions (`.github/`) |

## Commits na `main`

| Commit | Conta | Data (Brasília) | Mensagem |
|---|---|---|---|
| [`3286053`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/3286053) | Rodrigo-de-carvalho | 02/12 10:48 | App: Biblioteca Comunitária (acervo de livros), a partir do modelo da disciplina |
| [`ecca2bc`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/ecca2bc) | AthenaTI22 | 02/12 16:52 | Add files via upload |
| [`5c1ab8c`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/5c1ab8c) | Gabriel Lopes | 02/12 17:21 | Configure remote backend for Terraform state |
| [`8a194c1`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/8a194c1) | Gabriel Lopes | 02/12 17:21 | Add Terraform configuration for Aiven PostgreSQL |
| [`b0e2bbc`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/b0e2bbc) | Gabriel Lopes | 02/12 17:22 | Define PostgreSQL outputs in outputs.tf |
| [`386501b`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/386501b) | Gabriel Lopes | 02/12 17:22 | Add Aiven variables with descriptions and validations |
| [`82873ef`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/82873ef) | AthenaTI22 | 02/12 17:27 | Add files via upload |
| [`dc79ea8`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/dc79ea8) | VictorCosta18 | 02/12 21:59 | Create .github |
| [`e0a4289`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/e0a4289) | VictorCosta18 | 02/12 21:59 | Delete .github |
| [`5d38f02`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/5d38f02) | VictorCosta18 | 02/12 22:00 | Create .github |
| [`66ce53b`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/66ce53b) | VictorCosta18 | 02/12 22:03 | Delete .github |
| [`9dac2dc`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/9dac2dc) | VictorCosta18 | 02/12 22:04 | Add CI/CD workflow for testing and deployment |
| [`ac34f76`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/ac34f76) | VictorCosta18 | 02/12 22:05 | Add GitHub Actions workflow for Terraform apply |
| [`8423fee`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/8423fee) | VictorCosta18 | 02/12 22:06 | Add Terraform check workflow for formatting and validation |
| [`326f3cd`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/326f3cd) | VictorCosta18 | 02/12 22:07 | Add manual Terraform destroy workflow |
| [`a796ec8`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/a796ec8) | VictorCosta18 | 02/12 22:08 | Add Terraform plan workflow for pull requests |
| [`29acf4b`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/29acf4b) | Rodrigo-de-carvalho | 03/12 23:00 | CI: move app-ci-cd.yml para .github/workflows |
| [`aad848a`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/aad848a) | Rodrigo-de-carvalho | 03/12 23:01 | CI: move terraform-apply.yml para .github/workflows |
| [`19a0b6a`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/19a0b6a) | Rodrigo-de-carvalho | 03/12 23:02 | CI: move terraform-check.yml para .github/workflows |
| [`26d86d1`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/26d86d1) | Rodrigo-de-carvalho | 03/12 23:02 | CI: move terraform-destroy.yml para .github/workflows |
| [`57922b8`](https://github.com/Rodrigo-de-carvalho/Devops-AV3/commit/57922b8) | Rodrigo-de-carvalho | 03/12 23:03 | CI: move terraform-plan.yml para .github/workflows |

Os commits posteriores a este relatório aparecem em
<https://github.com/Rodrigo-de-carvalho/Devops-AV3/commits/main>.

## Sobre o histórico

O projeto foi feito em equipe. Em 02/12/2026 o histórico foi reorganizado e os arquivos foram reenviados pelas contas dos integrantes. Por isso, as datas acima são as do reenvio, não as do desenvolvimento, e as execuções do Actions anteriores a essa data (inclusive as citadas no CHECKLIST) se referem ao histórico antigo.

## Aplicação

- <https://biblioteca-comunitaria-gz1i.onrender.com>
- Health check: <https://biblioteca-comunitaria-gz1i.onrender.com/healthz>
