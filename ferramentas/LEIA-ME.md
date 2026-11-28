# Site novo – Casa da Borracha

## Publicar (Vercel)
O site é publicado na Vercel a partir deste repositório. Basta fazer commit e push na branch `main`.

- A pasta `ferramentas/` e o `.htaccess` não são publicados (ver `.vercelignore`).
- Os links antigos (`crbst_1.html` … `crbst_16.html`) são redirecionados pelo `vercel.json`.
- **Medição de cliques no WhatsApp:** no painel da Vercel, abra o projeto → *Analytics* → *Enable*.
  O site já envia o evento `whatsapp` (com o tipo de clique e a página). Os eventos personalizados
  só aparecem no plano Pro; as visitas por página aparecem em qualquer plano.
- No Google Search Console, envie `https://www.casadaborrachajpa.com.br/sitemap.xml`.

> Se um dia o site voltar para uma hospedagem Apache comum, o `.htaccess` já tem as mesmas regras.

## Adicionar ou alterar produtos
1. Coloque a foto em `img/produtos/` (de preferência quadrada, fundo branco, formato .webp ou .jpg).
2. Edite `ferramentas/produtos.json`. Cada produto tem:
   - `nome` e `imagem` (obrigatórios);
   - `detalhe` (opcional): uma linha que aparece no card, como medidas, cores, material ou numeração;
   - `tags` (opcional): palavras que o cliente pode digitar na busca e que não estão no nome,
     como sinônimos ou apelidos (ex.: `"galocha bota pvc"`). Não aparecem no site.
3. Rode: `python ferramentas/gerar_site.py`
   (para gerar as imagens de prévia do WhatsApp/Facebook em `img/og/`, é preciso ter o Pillow: `pip install pillow`).
4. Faça commit e push de tudo que mudou.

Telefones, endereços, CEPs, horários, WhatsApp e produtos em destaque ficam no início de `gerar_site.py` (seção `config`).

O CSS e o JS levam um código de versão no link (`style.css?v=…`), gerado automaticamente. Por isso,
sempre que alterar `assets/style.css` ou `assets/app.js`, rode o gerador de novo, senão quem já visitou o
site continua com a versão antiga guardada no navegador.
