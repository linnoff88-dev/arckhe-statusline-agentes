# Instalar e conferir o Statusline Agentes

Você vai ligar o rodapé nativo do Codex, configurar a barra do Claude Code quando ele ainda não tiver uma e carregar, nas sessões interativas do Codex, o mesmo arquivo que define os avisos do Claude.

```text
Codex CLI → barra nativa → projeto, modelo, contexto e limites
Codex CLI → SessionStart → regra de avisos ← hook-longrun ← Claude Code
Claude Code → statusLine → barra_claude.py → projeto, ramo, modelo, contexto e limites
```

## Requisitos

Use Linux, Python 3.11 ou posterior e Codex CLI. A barra do Claude precisa do Claude Code. O primeiro teste no terminal usou Codex CLI 0.175.0. O instalador e os testes rodam sem chamadas de rede. O uso interativo depende do login do seu cliente.

## Arquivos

| Arquivo | Função |
| --- | --- |
| `instalar.py` | Registra as opções da barra e o hook no perfil escolhido. |
| `avisos_terminal.py` | Lê a regra e a entrega ao Codex quando a sessão é do terminal. |
| `barra_claude.py` | Monta a barra do Claude Code com os campos que ele envia ao `statusLine`. |
| `skills/session-handoff/` | Skill de handoff ligada no Claude (`~/.claude/skills`) e no Codex (`~/.agents/skills`). |
| `tests/test_instalacao.py` | Confere instalação, preservação de configuração e execução do hook. |
| `README.md` | Explica o fluxo de uso. |

## Montar do zero

1. 🧠 Obtenha o arquivo `regras/avisos-terminal.md` do projeto `execucao-longa`. Se já usa o `hook-longrun`, passe o mesmo arquivo que ele lê. Se também estiver configurando o Claude do zero, siga a seção de instalação no README daquele projeto. [Instalação do hook no Claude](https://github.com/linnoff88-dev/execucao-longa#instalar-uma-vez-por-m%C3%A1quina)

   ```bash
   git clone https://github.com/linnoff88-dev/execucao-longa.git "$HOME/projetos/execucao-longa"
   ```

   Use o comando de clone se ainda não tiver uma cópia. Confira se a regra já inclui a linha de situação.

   ```bash
   regra_avisos="$HOME/projetos/execucao-longa/regras/avisos-terminal.md"
   sed -n '/Situação:/p' "$regra_avisos"
   ```

   Se o comando não mostrar nada, edite esse arquivo compartilhado. Substitua o item que começa com **Fim da sua parte** pelo texto abaixo e atualize a última linha do exemplo para `+ Situação: aguardando sua decisão. Pode fechar o terminal.` Repita o comando para confirmar a mudança.

   > Fim da sua parte. Comece a última linha com "Situação:" e diga se terminou, falhou, aguarda resposta ou segue em execução. Use `+ ` com "Pode fechar o terminal" quando nada depende dele. Use `! ` com "NÃO feche o terminal" quando um processo ainda depende da sessão. Uma pergunta pendente pode esperar no histórico quando a sessão puder ser retomada.
2. 🧠 Abra a raiz do kit e instale primeiro em uma pasta temporária.

   ```bash
   regra_avisos="$HOME/projetos/execucao-longa/regras/avisos-terminal.md"
   perfil_teste=$(mktemp -d)
   claude_teste=$(mktemp -d)
   python3 instalar.py --codex-home "$perfil_teste" --claude-home "$claude_teste" --skills-codex "$claude_teste/skills-codex" --regra "$regra_avisos"
   python3 -m json.tool "$perfil_teste/hooks.json"
   sed -n '/^status_line/p' "$perfil_teste/config.toml"
   readlink "$perfil_teste/hooks/avisos-terminal.md"
   python3 -m json.tool "$claude_teste/settings.json"
   echo '{"workspace": {"project_dir": "/tmp/exemplo"}, "model": {"display_name": "Modelo"}, "context_window": {"remaining_percentage": 80}}' | python3 "$claude_teste/statusline-agentes.py"
   ```

   Ajuste `regra_avisos` se o arquivo estiver em outro lugar. O último comando deve mostrar o caminho do arquivo compartilhado. O comando deve mostrar um grupo `SessionStart` com o caminho do hook. Em `config.toml`, a seção `[tui]` deve conter `status_line`. O `settings.json` do Claude deve ter `statusLine` apontando para `statusline-agentes.py`, e o último comando deve mostrar `exemplo · Modelo · contexto 80% livre até compactar`.

3. 🤖 Rode `python3 -m unittest discover -s tests -v`. A suíte monta perfis temporários e verifica a leitura da regra, a execução sem aviso fora do terminal e a preservação dos hooks e da barra configurada.
4. 🧠 Instale no perfil que você usa. Se ele compartilhar `hooks.json` com outro perfil, o hook vai para o arquivo compartilhado e a barra é configurada no `config.toml` do perfil escolhido.

   ```bash
   perfil_codex="${CODEX_HOME:-$HOME/.codex}"
   python3 instalar.py --codex-home "$perfil_codex" --regra "$regra_avisos"
   CODEX_HOME="$perfil_codex" codex
   ```

   Se o Codex pedir login, entre com a sua conta antes do teste. Para um hook novo, digite `/hooks` no Codex. Revise o comando de `SessionStart`, confira se ele aponta para o hook deste kit e marque a entrada como confiável. Confira que ela aparece habilitada. O instalador usa `CLAUDE_CONFIG_DIR` ou `~/.claude` para o Claude. Se o `settings.json` já tiver `statusLine`, ele mantém a sua barra e avisa. Para não mexer no Claude, acrescente `--sem-claude`. O instalador também liga a skill `session-handoff` nas duas pastas de skills e mantém uma que já exista com esse nome. `--sem-skill` pula essa parte.
5. 🧠 Abra uma sessão nova do Codex e outra do Claude Code e peça para rodar `python3 -m unittest discover -s tests -v` na raiz do kit. Confira o rodapé de cada uma e procure o bloco com `Terminei` ou `Falhou`, `Próximo` quando houver, `Sua resposta` quando depender de você e `Situação` na última linha.

   ```diff
   - Terminei: rodei os testes do kit.
   + Próximo: instalar no perfil habitual após sua decisão.
   ! Sua resposta: qual perfil deve receber a instalação?
   + Situação: aguardando sua decisão. Pode fechar o terminal.
   ```

   Diga que o terminal pode ser fechado quando nenhum processo depende dele. Se houver um processo preso à sessão, escreva `! Situação: NÃO feche o terminal` e explique o que ainda depende dela. Uma decisão pendente pode esperar no histórico quando a sessão puder ser retomada.

## Operação e recuperação

A barra atualiza enquanto a sessão está aberta. O hook é um comando local disparado por um evento. O evento `SessionStart` roda na abertura, retomada, limpeza ou compactação da sessão. Nenhum timer é necessário. Se quiser conferir um aviso já emitido, abra o histórico da sessão.

Se o rodapé aparecer e o fechamento faltar, confira se o hook está habilitado e se `hooks/avisos-terminal.md`, ao lado do `hooks.json` real, aponta para um arquivo legível. O hook identifica o terminal pela origem registrada na sessão, inclusive quando ela roda pelo daemon. `LONGRUN_AVISOS=0` desliga o aviso quando definido no ambiente que executa o hook.

O instalador mantém `config.toml.antes-statusline`, `hooks.json.antes-statusline` e, no Claude, `settings.json.antes-statusline` ao lado dos arquivos originais que altera, inclusive quando o perfil os acessa por links. Para desfazer sem perder mudanças posteriores, use essas cópias como referência para remover o grupo instalado e, se foram acrescentados pelo kit, a lista `status_line` do Codex e o `statusLine` do Claude.

O aviso de sessão parada fica fora deste kit. Depois de uma hora sem uso, o cache vence e ele lembra que o handoff já está salvo para você retomar com `/clear` e `/prime`. Esse aviso vem do `hook-longrun`, do projeto [execucao-longa](https://github.com/linnoff88-dev/execucao-longa#sess%C3%A3o-parada-h%C3%A1-xh-o-cache-venceu--n%C3%A3o-%C3%A9-erro), e por enquanto só funciona no Claude Code. Instale-o seguindo o README daquele projeto.
