# ChatLens — website oficial

Sítio estático previsto para [https://chatlens.danielpro.dev](https://chatlens.danielpro.dev).
PT-MZ (grafia pré-Acordo) e EN, tema claro/escuro, galeria de capturas reais
da aplicação com dados sintéticos, FAQ, download do instalador e anúncio
visível de **100% Open Source (Licença MIT)**.

## Abrir localmente

```sh
python -m http.server 8080 --directory website
```

O site também funciona a partir de `website/index.html`.

## Ligações principais

- Código: [https://github.com/danielcodemoz/chatlens](https://github.com/danielcodemoz/chatlens)
- Download: `https://github.com/danielcodemoz/chatlens/releases/download/v0.1.2/ChatLens-Setup.exe`
- Release: [https://github.com/danielcodemoz/chatlens/releases/latest](https://github.com/danielcodemoz/chatlens/releases/latest)
- Apoiar: [https://danielpro.dev/apoiar/](https://danielpro.dev/apoiar/)
- Projecto: [https://danielpro.dev](https://danielpro.dev)

O site serve o instalador da release verificada em `/windows/v0.1.2/ChatLens-Setup.exe`. O GitHub é a origem e alternativa. O servidor publica commits de main. Para uma nova versão incluir o instalador oficial por PR em website/windows/vX.Y.Z/. Os testes comparam o binário com a release pública e validam a descarga real. Publicar com dots-deploy chatlens e o SHA do merge testado. Ao actualizar a versão, alterar as ligações e o resumo SHA-256, verificar os quatro botões e actualizar as capturas. A pasta download/ do servidor é mantida para compatibilidade.

## QA

```sh
node --check website/app.js
node --check website/tests/visual-qa.cjs
electron website/tests/visual-qa.cjs --headless --ozone-platform=headless
```

## Movimento e demonstração

A cena usa camadas transparentes renderizadas em Blender, com dois símbolos de origem (WhatsApp e Telegram de Simple Icons). São formatos de importação manual. O ciclo de nove segundos e o vídeo param fora de vista e respeitam a preferência de movimento reduzido.

Para actualizar os dois vídeos após uma alteração da aplicação, executar Record ChatLens tour na main e rever os MP4 do ramo codex/chatlens-tour-<id> por PR. Os exemplos são sintéticos, sem áudio nem dados pessoais.
