# ChatLens 0.1.0 — MVP local / local desktop MVP

**O ChatLens é 100% Open Source (Licença MIT).** Código-fonte: [https://github.com/danielcodemoz/chatlens](https://github.com/danielcodemoz/chatlens)

**ChatLens is 100% Open Source (MIT License).** Source: [https://github.com/danielcodemoz/chatlens](https://github.com/danielcodemoz/chatlens)

Sítio oficial: [https://chatlens.danielpro.dev](https://chatlens.danielpro.dev)

ChatLens é um arquivo local de conversas e estúdio de evidências. A interface PT/EN segue a proposta visual 03, inclui modos claro/escuro e permite experimentar os fluxos com dados totalmente fictícios. Não é uma aplicação de vigilância de mensagens nem um agente de controlo universal do ambiente de trabalho.

## Instalação de desenvolvimento

Obtenha o código a partir do repositório público:

```sh
git clone https://github.com/danielcodemoz/chatlens.git
cd chatlens
```

Python 3.11+ com suporte SQLite FTS5 (Windows/Linux/macOS):

```sh
python -m venv .venv
# Windows: .venv\Scripts\python.exe -m pip install -e ".[test]"
# Linux/macOS:
.venv/bin/python -m pip install -e ".[test]"
python -m chatlens.main --demo
```

Depois de activar o ambiente virtual (`.venv\Scripts\Activate.ps1` no Windows ou `source .venv/bin/activate` em Linux/macOS), `python -m chatlens.main` abre o arquivo normal; `--demo` activa dados sintéticos isolados. `--data-dir PATH` utiliza um directório específico. As dependências são necessárias na primeira instalação; arquivo, pesquisa, perguntas locais e exportações não requerem Internet.

## Importação manual autorizada

- **WhatsApp:** TXT de exportação, ou ZIP contendo exactamente um TXT. Formatos com cabeçalhos Android/iOS, 24 h/AM-PM, mensagens multilinha. O utilizador selecciona título, ordenação de dias/meses e fuso IANA (por exemplo `Africa/Maputo`) ou desvio `+02:00`. Se a data for ambígua, a aplicação exige uma escolha; não adivinha. Anexos não são extraídos ou processados.
- **Telegram:** JSON exportado do Telegram Desktop, conversa individual ou conjunto de chats; texto simples e segmentos textuais. Aceita `date_unixtime` em segundos ou milissegundos.
- **Slack:** ZIP de exportação de canais com ficheiros JSON datados e metadados opcionais `users.json`/`channels.json`; também JSON de mensagens de um canal, com título escolhido.
- **Teams:** CSV manual UTF-8 com cabeçalhos `chat,sender,timestamp,text,message_id` (ID opcional). Espaços nos cabeçalhos são aceites. Data/hora ISO 8601 completa; se não houver desvio explícito, usa o fuso seleccionado. Não é uma integração com a exportação proprietária Teams.
- Limites de importação: 64 MB de ficheiro, 32 MB de conteúdo expandido, 100 mil registos e 128 KB por mensagem. Não usar ficheiros de origem desconhecida. Apenas importe conversas que tem autorização para tratar.

## Arquivo, pesquisa e evidências

Pesquisa local FTS5 (até 30 termos), com filtros por chat, plataforma, remetente e intervalo UTC, ordenação e paginação local. A mesma origem não é duplicada (SHA-256); exportações sobrepostas são conciliadas conservadoramente, preservando ocorrências idênticas dentro de uma origem. IDs externos com conteúdo/hora/remetente divergente são reportados como conflitos, sem sobrescrever a versão anterior. Mensagens indistinguíveis sem ID podem ser conciliadas por engano em exportações parciais; a origem e número de referências são conservados. A pesquisa apresenta até 100 mensagens por operação, com opção de mostrar mais até 200.

A página inicial mostra actividade recente e insights locais (remetentes mais activos, primeiro/último registo e volume por dia). Cada cartão permite copiar uma citação com proveniência. Atalhos: Ctrl+F pesquisa, Ctrl+1–5 páginas, Ctrl+D tema, Ctrl+L idioma.

Perguntas determinísticas sobre contagem, últimas mensagens, expressões citadas, tarefas, prazos, decisões e resumo extractivo. O resultado é sempre acompanhado pela evidência exacta, remetente, hora original e UTC, nome, localizador e SHA-256 da origem. Candidatos por palavras explícitas não são conclusões semânticas; perguntas não suportadas são recusadas. Exportação PDF e Word com origem e limites; o Word é preferível para alfabetos/emojis não cobertos pelas fontes PDF disponíveis. Nenhum relatório prova a autenticidade ou completude externa das conversas.

## Agente visual supervisionado

Escolha uma tarefa, uma conversa e opcionalmente o intervalo UTC, confirme e avance manualmente (máximo de cinco passos, até 20 mensagens por passo). A sessão tem contorno ciano, pausa e paragem visíveis, não lê quando perde foco e exige retoma explícita. O adaptador real lê exclusivamente o arquivo ChatLens importado. O modo «WhatsApp Web» é apenas uma simulação explicitamente assinalada, sem ligar ao WhatsApp. Não há acesso directo a WhatsApp, Telegram, Slack ou Teams em execução, monitorização de fundo, captura oculta, mensagens enviadas, sessão remota ou acesso a cookies/credenciais.

## Privacidade e IA opcional

Desactivada por omissão. As chaves, se introduzidas nas definições, vão exclusivamente para o cofre nativo Windows Credential Manager/macOS Keychain via keyring; o backend Linux é recusado nesta versão. Não são armazenadas no ficheiro de configuração. O estado da chave e os pedidos de validação são actos explícitos. Não existe OAuth de subscrição pessoal.

A revisão opcional permite seleccionar até 10 excertos, pré-visualizar o texto exacto a enviar a um único fornecedor escolhido e confirmar cada pedido (OpenAI ou Anthropic, APIs oficiais). A pergunta e textos escolhidos são os únicos dados da conversa enviados; não envia remetentes/datas/nome da origem como metadados. O limite é 16 KB de pedido e 500 tokens de saída. O custo depende do modelo e das tabelas actuais do fornecedor. A IA apenas selecciona IDs de evidências pertinentes: não inventa mensagens, não é detector de autoria ou autenticidade, não envia conteúdo automaticamente. Os testes simulam respostas locais e não fazem pedidos pagos.

Documentação oficial: [OpenAI API](https://platform.openai.com/docs/api-reference), [Anthropic API](https://docs.anthropic.com/en/api/overview).

**O arquivo SQLite contém textos importados em claro no disco local.** Use um perfil de sistema protegido e cifragem de disco se necessário; os relatórios que guardar também podem conter dados sensíveis. A aplicação não possui cifra própria, sincronização ou partilha automática nesta versão. A demonstração utiliza um arquivo separado.

## Testes

```sh
python -m pytest tests -v
```

No Linux sem ecrã: `QT_QPA_PLATFORM=offscreen QT_QUICK_BACKEND=software python -m pytest tests -v`. Ver `docs/QA.md` para validação observada.

## Licença

O ChatLens é distribuído sob a [Licença MIT](LICENSE). Consulte o texto completo em [https://github.com/danielcodemoz/chatlens](https://github.com/danielcodemoz/chatlens).

## Compilação Windows

Veja [docs/WINDOWS-BUILD.md](docs/WINDOWS-BUILD.md) para a receita de compilação e verificação Windows x64, instalador `ChatLens-Setup.exe`, atalhos e hashes. O workflow [`.github/workflows/release-windows.yml`](.github/workflows/release-windows.yml) corre os testes, compila o instalador, gera `SHA256SUMS.txt` e publica a GitHub Release em tags `v*` ou por `workflow_dispatch`. O sítio aponta o botão principal para `/download/ChatLens-Setup.exe` e a ligação secundária para [a última release](https://github.com/danielcodemoz/chatlens/releases/latest).
