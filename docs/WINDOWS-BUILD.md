# Build Windows x64 — ChatLens 0.1.0

O instalador publicado chama-se `ChatLens-Setup.exe`. O pacote actual contém a receita de compilação, **não um EXE já compilado**. O workflow `.github/workflows/release-windows.yml` corre os testes, compila o instalador, gera `SHA256SUMS.txt` e publica a GitHub Release.

## Ambiente e comandos

Use uma máquina Windows x64 de teste com Python 3.12 x64 e Inno Setup 6.4+ legítimo, instalado previamente a partir da distribuição oficial. A instalação de dependências de Python usa PyPI; não execute em produção nem numa conta com ficheiros de utilizadores. Confirme as licenças aplicáveis antes de distribuição pública.

Na pasta do código-fonte:

```powershell
./packaging/build-windows.ps1
```

O script cria um ambiente Python isolado, instala dependências, executa testes, renderiza o próprio ícone do app em sete resoluções, congela toda a aplicação com PyInstaller (directório único, não um pacote que descompacta a cada execução), verifica o app congelado numa base temporária com dados sintéticos, compila o instalador Inno Setup e calcula SHA-256. Não inicia publicação, nem despesa automática de CI.

- App portátil resultante: `dist/ChatLens/ChatLens.exe` (manter todo o directório).
- Instalador: `dist/installer/ChatLens-Setup.exe`.
- Evidências: `dist/verification/build-dependencies.txt`, `frozen-smoke.json`, `installer-sha256.txt`.
- Pode usar `-SkipInstaller` para apenas congelar e verificar o app.

O instalador é por utilizador (sem privilégios administrativos), usa PT/EN, inclui a opção de atalho no ambiente de trabalho, entrada no Menu Iniciar, ícone próprio e a opção de abrir o app no fim. A desinstalação não deve remover a base de conversas nem as credenciais do cofre.

## CI de release Windows

O workflow `.github/workflows/release-windows.yml` corre em `windows-latest` quando é enviada uma tag `v*` ou por `workflow_dispatch`. Instala o Inno Setup oficial, executa `packaging/build-windows.ps1`, verifica instalação/desinstalação, gera `SHA256SUMS.txt` e publica `ChatLens-Setup.exe` na GitHub Release. A receita antiga `.github/workflows/windows-preview.yml` permanece disponível por disparo manual.

A etapa `verify-installed.ps1` testa instalação silenciosa num directório exclusivo temporário, execução do app instalado com dados sintéticos, e desinstalação. O workflow só guarda o instalador privado se todas as etapas passarem. Retenção de 7 dias, verificação e hash incluídos.

A build não assina o executável, pelo que pode aparecer um aviso SmartScreen. Não se deve desactivar o SmartScreen nem contornar a segurança para o instalar. A assinatura e análise de licenças são gates anteriores à distribuição pública.

## Estado observado neste ambiente

- Linux, sem runtime Windows, Wine, PyInstaller ou compilador Inno Setup.
- O repositório público é [https://github.com/danielcodemoz/chatlens](https://github.com/danielcodemoz/chatlens), com Licença MIT.
- 17/17 testes locais, e o modo smoke executado **a partir do código-fonte** verificou início Qt, renderização, SQLite FTS5, fuso, consulta de evidência, PDF e Word (7/7). Ícone ICO de sete resoluções produzido localmente.
- Validação ainda por executar: congelamento Windows, compilação, instalação/desinstalação, lançamento Windows com ícone no taskbar e cofre nativo, funcionamento num ambiente limpo. Nenhum EXE Windows testado ou criado.

Os testes não acedem a conversas reais, contas privadas ou serviços de IA.
