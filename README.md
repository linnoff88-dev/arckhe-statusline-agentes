# Statusline Agentes

Veja o contexto e os limites do Codex enquanto ele trabalha. Ao fechar uma tarefa, saiba o que foi feito, o que vem a seguir, o que depende da sua resposta e se pode fechar o terminal.

A barra usa os campos nativos do Codex. O aviso lê o mesmo arquivo que o Claude usa pelo `hook-longrun`. No Claude, a barra existente e o hook continuam sob a configuração dele.

## Roadmap

1. Veja o projeto, modelo, esforço, contexto e limites na barra do Codex.
2. Leia o fechamento para identificar a próxima ação e sua participação.
3. Edite a regra compartilhada e confira o formato em uma sessão nova de cada agente.

O [playbook](PLAYBOOK.md) mostra como instalar, testar e recuperar a configuração. O kit fica neste repositório.

## O processo, do início ao fim

1. 🧠 Tenha Python 3.11+, Codex CLI e a regra do repositório `execucao-longa`. Escolha um arquivo comum se já tiver uma instalação do Claude que carregue a regra por outro caminho.
2. 🧠 Na raiz deste projeto, rode `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Passe `--codex-home` com a pasta do perfil. O padrão é `~/.codex`.
3. ⚙️ O instalador define a barra caso o perfil ainda use os padrões e registra um hook `SessionStart`. Os links criados apontam para o código aqui e para a regra compartilhada.
4. 🧠 Em uma instalação nova, use `/hooks` no Codex para revisar e confiar no novo hook. Na próxima sessão interativa, confirme a barra e o bloco de fechamento.
5. 🤖 Rode `python3 -m unittest discover -s tests -v` para testar o kit com um perfil temporário.

A barra se atualiza na interface. Os avisos ficam no histórico da sessão. Um trabalho longo pode usar o `CONTINUAR.md` da sua própria pasta para guardar estado de retomada.
