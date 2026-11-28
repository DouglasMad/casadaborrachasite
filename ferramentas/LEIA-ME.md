# Site novo – Casa da Borracha

## Publicar
1. Faça backup do site antigo na hospedagem.
2. Envie **todo o conteúdo desta pasta** (incluindo o arquivo oculto `.htaccess`) para a raiz do site. A pasta `ferramentas/` fica bloqueada para visitantes pelo `.htaccess` (ou simplesmente não a envie).
3. Os links antigos (`crbst_1.html` … `crbst_16.html`) são redirecionados automaticamente para as páginas novas.
4. Ative o SSL (HTTPS) no painel da hospedagem e depois descomente o bloco "Forçar HTTPS" no `.htaccess`.
5. No Google Search Console, envie `https://www.casadaborrachajpa.com.br/sitemap.xml`.
6. Os arquivos antigos do WebAcappella (`wa_*`, `webacappella_*`, `crbst_*.html`, `wa_admin.php` etc.) podem ser apagados do servidor.

## Adicionar ou alterar produtos
1. Coloque a foto em `img/produtos/` (de preferência quadrada, fundo branco, formato .webp ou .jpg).
2. Edite `ferramentas/produtos.json` (nome, imagem e, se quiser, um campo `"detalhe"`).
3. Rode: `python ferramentas/gerar_site.py`
4. Envie de novo os arquivos `.html` alterados.

Telefones, endereços, horários, WhatsApp e produtos em destaque ficam no início de `gerar_site.py` (seção `config`).
