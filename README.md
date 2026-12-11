# Statusline Agentes

[![Statusline Agentes](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/)

**PT** · [EN](README.en.md) · [ES](README.es.md) · [Guia](https://linnoff88-dev.github.io/arckhe-statusline-agentes/guia/)

## O que é

Veja o contexto e os limites do Codex e do Claude Code enquanto eles trabalham. Ao fechar uma tarefa, saiba o que foi feito, o que vem a seguir, o que depende da sua resposta e se pode fechar o terminal.

Cada barra usa os campos nativos do seu agente. O aviso do Codex lê o mesmo arquivo que o Claude usa pelo `hook-longrun`. Se o Claude já tiver uma barra configurada, o kit mantém a sua.

## Comece pela sua IA

> Leia o Statusline Agentes, explique o que a barra mostra e veja se posso usar a mesma regra de fechamento no Claude e no Codex. Antes de modificar arquivos, me diga o que pretende alterar e espere minha autorização. Comece por um perfil de teste.

---

## Roadmap

1. Veja o projeto, modelo, esforço, contexto e limites nas barras do Codex e do Claude Code.
2. Leia o fechamento para identificar a próxima ação e sua participação.
3. Edite a regra compartilhada e confira o formato em uma sessão nova de cada agente.

O [playbook](PLAYBOOK.md) mostra como instalar, testar e recuperar a configuração. O kit fica neste repositório.

## Instalação técnica

Use Linux, Python 3.11 ou posterior, o Codex CLI e, para a segunda barra, o Claude Code. Escolha o mesmo arquivo de regra que o Claude já usa, ou siga o [playbook](PLAYBOOK.md) para preparar a regra compartilhada. Na raiz deste kit, substitua o caminho pelo seu.

```bash
python3 instalar.py --regra /caminho/para/avisos-terminal.md
python3 -m unittest discover -s tests -v
```

Se o Codex solicitar, revise o hook pelo comando `/hooks`. O instalador mantém os campos da barra do Codex e o `statusLine` do Claude que já estiverem definidos. Use `--sem-claude` para configurar só o Codex.

O kit também traz a skill `session-handoff` em `skills/`. O instalador a liga em `~/.claude/skills` e em `~/.agents/skills` (`--skills-codex` muda a pasta do Codex). Se já houver uma skill com esse nome, ela é mantida. Use `--sem-skill` para não instalá-la.

## O processo, do início ao fim

1. 🧠 Tenha Python 3.11+, Codex CLI e a regra do repositório `execucao-longa`. Escolha um arquivo comum se já tiver uma instalação do Claude que carregue a regra por outro caminho.
2. 🧠 Na raiz deste projeto, rode `python3 instalar.py --regra /caminho/para/avisos-terminal.md`. Passe `--codex-home` com a pasta do perfil do Codex. O padrão é `~/.codex`. Passe `--claude-home` com a pasta do Claude. O padrão é `CLAUDE_CONFIG_DIR` ou `~/.claude`.
3. ⚙️ No Codex, o instalador define a barra caso o perfil ainda use os padrões e registra um hook `SessionStart`. No Claude, grava `statusLine` no `settings.json` quando ainda não há barra. Os links criados apontam para o código aqui e para a regra compartilhada.
4. 🧠 Em uma instalação nova, use `/hooks` no Codex para revisar e confiar no novo hook. Na próxima sessão interativa de cada agente, confirme a barra e o bloco de fechamento.
5. 🤖 Rode `python3 -m unittest discover -s tests -v` para testar o kit com um perfil temporário.
6. 🧠 Com a skill `session-handoff`, peça "handoff" antes de limpar a sessão. Ela grava o resumo em `handoffs/history/` e o índice em `handoffs/latest.md`, e uma sessão nova do Claude ou do Codex continua dali.

A barra se atualiza na interface. Os avisos ficam no histórico da sessão. Um trabalho longo pode usar o `CONTINUAR.md` da sua própria pasta para guardar estado de retomada.

O aviso de sessão parada fica fora deste kit. Depois de uma hora sem uso, o cache vence e ele lembra que o handoff já está salvo para você retomar com `/clear` e `/prime`. Esse aviso vem do `hook-longrun`, do projeto [execucao-longa](https://github.com/linnoff88-dev/execucao-longa#sess%C3%A3o-parada-h%C3%A1-xh-o-cache-venceu--n%C3%A3o-%C3%A9-erro), e por enquanto só funciona no Claude Code. Instale-o por lá.
