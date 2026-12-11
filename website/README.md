# ChatLens — website estático (pré-visualização interna)

Website PT-MZ/EN com tema claro/escuro, galeria de cinco capturas **reais**
da aplicação Qt (dados sintéticos isolados), ampliação por teclado, FAQ e
layout adaptativo. A direcção visual segue os tons de ardósia, âmbar e
papel da proposta 03. Sem CDN, análise de tráfego, formulários de dados,
pagamentos ou ligações para versões privadas.

## Abrir localmente

```sh
python -m http.server 8080 --directory website
```

O site também funciona directamente a partir de `website/index.html`.
A versão HTML autónoma é destinada à revisão, inclui as imagens em base64,
não efectua pedidos externos nem pede acesso a conversas.

## Factos e limites

- Importações manuais de textos autorizados, formatos WhatsApp TXT/ZIP
  (um TXT), Telegram Desktop JSON, Slack JSON/ZIP e esquema CSV manual Teams.
- Pesquisa offline, perguntas locais determinísticas suportadas e
  relatórios Word/PDF com evidência. As respostas não certificam autenticidade.
- Modo visual apenas lê por etapas o arquivo importado. WhatsApp Web é
  simulação identificada, sem controlo real de aplicações ou monitorização.
- IA externa opcional desligada por omissão, confirmação por pedido,
  custos do fornecedor e cofre do sistema suportado. Nenhuma chamada foi feita.
- Arquivo SQLite em texto claro local: não anunciar cifra própria.
- Distribuição pública Windows pendente, sem instalador, preço ou checkout.
- **Nome ChatLens provisório para revisão interna**: concorrência/confusão
  de marca por resolver antes do lançamento público. Meta noindex,nofollow
  intencional; não constitui protecção de acesso. Não publicar em produção
  ou remover noindex enquanto a autorização e as condições de lançamento
  estiverem pendentes.

## QA

```sh
node --check website/app.js
node --check website/tests/visual-qa.cjs
electron website/tests/visual-qa.cjs --headless --ozone-platform=headless
```

404 verificações passaram no renderer local Electron/Chromium com sandbox
activo e pedidos HTTP externos bloqueados. Testes PT-MZ/EN e ambos os temas
a 2048×679, 1920×1080, 1638×543 (125% efectivo de 2048×679), 1366×768,
1440×900, 1024×768, 768×1024, 390×844 e 320×740. Sem overflow horizontal,
imagens quebradas, links internos inválidos ou erros JS. Testadas as cinco
capturas da galeria, teclas de navegação, ampliação/modal, FAQ, menu móvel,
preferências persistentes e espaçamento do hero (juntamente com faixa de
princípios) no ecrã desktop. As imagens foram inspeccionadas visualmente,
sendo todas exemplos fictícios; nenhuma conversa verdadeira foi utilizada.
Windows nativo, publicações e serviços externos não foram testados por
este website.
