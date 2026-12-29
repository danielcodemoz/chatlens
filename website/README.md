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
- Download: `/download/ChatLens-Setup.exe`
- Release: [https://github.com/danielcodemoz/chatlens/releases/latest](https://github.com/danielcodemoz/chatlens/releases/latest)
- Apoiar: [https://danielpro.dev/#apoiar](https://danielpro.dev/#apoiar)
- Projecto: [https://danielpro.dev](https://danielpro.dev)

O binário `ChatLens-Setup.exe` é produzido pelo workflow de release Windows
e deve ser colocado em `website/download/` na publicação do sítio.

## QA

```sh
node --check website/app.js
node --check website/tests/visual-qa.cjs
electron website/tests/visual-qa.cjs --headless --ozone-platform=headless
```
