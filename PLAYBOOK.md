# Instalar e conferir o Statusline Agentes

Você vai ligar o rodapé nativo do Codex e carregar, nas sessões interativas, o mesmo arquivo que define os avisos do Claude.

```text
Codex CLI → barra nativa → projeto, modelo, contexto e limites
Codex CLI → SessionStart → regra de avisos ← hook-longrun ← Claude Code
```

## Requisitos

Use Linux, Python 3.11 ou posterior e Codex CLI. O primeiro teste no terminal usou Codex CLI 0.175.0. O instalador e os testes rodam sem chamadas de rede. O uso interativo depende do login do seu cliente.

## Arquivos

| Arquivo | Função |
| --- | --- |
| `instalar.py` | Registra as opções da barra e o hook no perfil escolhido. |
| `avisos_terminal.py` | Lê a regra e a entrega ao Codex quando a sessão é do terminal. |
| `tests/test_instalacao.py` | Confere instalação, preservação de configuração e execução do hook. |
| `README.md` | Explica o fluxo de uso. |

## Montar do zero

1. 🧠 Obtenha o arquivo `regras/avisos-terminal.md` do projeto `execucao-longa`. Se já usa o `hook-longrun`, passe o mesmo arquivo que ele lê. Se também estiver configurando o Claude do zero, siga a seção de instalação no README daquele projeto. [Instalação do hook no Claude](https://github.com/inematds/execucao-longa#instalar-uma-vez-por-m%C3%A1quina)

   ```bash
   git clone https://github.com/inematds/execucao-longa.git "$HOME/projetos/execucao-longa"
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
   python3 instalar.py --codex-home "$perfil_teste" --regra "$regra_avisos"
   python3 -m json.tool "$perfil_teste/hooks.json"
   sed -n '/^status_line/p' "$perfil_teste/config.toml"
   readlink "$perfil_teste/hooks/avisos-terminal.md"
   ```

   Ajuste `regra_avisos` se o arquivo estiver em outro lugar. O último comando deve mostrar o caminho do arquivo compartilhado. O comando deve mostrar um grupo `SessionStart` com o caminho do hook. Em `config.toml`, a seção `[tui]` deve conter `status_line`.

3. 🤖 Rode `python3 -m unittest discover -s tests -v`. A suíte monta perfis temporários e verifica a leitura da regra, a execução sem aviso fora do terminal e a preservação dos hooks e da barra configurada.
4. 🧠 Instale no perfil que você usa. Se ele compartilhar `hooks.json` com outro perfil, o hook vai para o arquivo compartilhado e a barra é configurada no `config.toml` do perfil escolhido.

   ```bash
   perfil_codex="${CODEX_HOME:-$HOME/.codex}"
   python3 instalar.py --codex-home "$perfil_codex" --regra "$regra_avisos"
   CODEX_HOME="$perfil_codex" codex
   ```

   Se o Codex pedir login, entre com a sua conta antes do teste. Para um hook novo, digite `/hooks` no Codex. Revise o comando de `SessionStart`, confira se ele aponta para o hook deste kit e marque a entrada como confiável. Confira que ela aparece habilitada.
5. 🧠 Abra uma sessão nova e peça para rodar `python3 -m unittest discover -s tests -v` na raiz do kit. Confira o rodapé e procure o bloco com `Terminei` ou `Falhou`, `Próximo` quando houver, `Sua resposta` quando depender de você e `Situação` na última linha.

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

O instalador mantém `config.toml.antes-statusline` e `hooks.json.antes-statusline` ao lado dos arquivos originais que altera, inclusive quando o perfil os acessa por links. Para desfazer sem perder mudanças posteriores, use essas cópias como referência para remover o grupo instalado e, se foi acrescentada pelo kit, a lista `status_line`.
