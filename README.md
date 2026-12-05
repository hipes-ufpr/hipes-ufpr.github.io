# HiPES website

Projeto Hugo sem dependência de tema externo. Português e inglês.

## Executar
Instale Hugo 0.145.0 ou compatível. Execute `hugo server` e abra http://localhost:1313/. `hugo --minify` gera `public/`.

## Publicação
Crie o repositório `hipes-ufpr/hipes-ufpr.github.io`, envie os arquivos para main, e escolha Settings > Pages > Source > GitHub Actions. O workflow incluído gera e publica o site. Para outro repositório, ajuste baseURL em hugo.toml.

## Manutenção
- `content/pt` e `content/en`: páginas Markdown paralelas.
- `data/*.json`: pesquisadores, áreas e software.
- `static/css/site.css`: identidade visual.

## Antes de publicar
Confirme a composição de alunos e egressos, nomes e fotos autorizadas, projetos, bibliografia coletiva, extensão NERD, parceiros e link vigente do PPG. A lista de professores segue os sites institucionais (o nome Luiz segue a página pessoal). Nenhum aluno, parceria ou artigo foi atribuído sem validação. A página inicial utiliza a fotografia real fornecida do laboratório, em WebP, sem alterações de conteúdo. O logotipo oficial permanece no cabeçalho.

Fontes: https://web.inf.ufpr.br/hipes/ ; https://mazalves.github.io/ ; https://secret.pages.c3sl.ufpr.br/ ; https://github.com/hipes-ufpr ; https://www.inf.ufpr.br/albini/ ; https://www.inf.ufpr.br/dagoliveira/

## Versão 3
Layout da primeira versão com paleta amarelo/grafite, cartões e fotografia real. Simone Dominico permanece no cadastro bilíngue.

## Versão 4
Retratos aprovados em WebP 800 × 1200, armazenados em static/img/people. Imagens tratadas por IA; validar autorização institucional antes da publicação. Hero mais compacto e fotografia maior. Incluída linha de bancos de dados e ciência de dados.

## Versão 5
Notícias removidas nos dois idiomas. Faça parte e Contato reformulados. E-mails em data/people.json, reutilizados pelo shortcode facultycontacts. Mapa Google Maps exige internet; há link externo de alternativa.
Fontes de contato: https://web.inf.ufpr.br/dinf/?page_id=63 e https://www.inf.ufpr.br/.

### Publicações automáticas (DBLP)

`data/people.json` contém os PIDs dos docentes. `python3 scripts/update_publications.py` baixa apenas os quatro XMLs individuais, consolida registros pela chave DBLP e gera `data/publications.json`. O workflow roda antes de cada build, inclusive às segundas-feiras às 11:23 UTC (08:23 em Curitiba). Se algum download ou parsing falhar, o deploy é interrompido e o site anteriormente publicado permanece online. Para testar localmente, execute o script antes de `hugo server`. A página informa que a lista não é exaustiva nem restrita ao período de vínculo com o grupo.
