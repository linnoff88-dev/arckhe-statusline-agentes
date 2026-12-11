import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

from instalar import CAMPOS, atualizar_json, configurar_barra, instalar


class InstalacaoTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        self.perfil = self.base / "perfil com espaço"
        self.regra = self.base / "regra.md"
        self.regra.write_text("Feito, próximo, sua resposta e situação.\n")

    def test_instala_e_repete_sem_duplicar(self):
        instalar(self.perfil, self.regra, migrar=False)
        config = self.perfil / "config.toml"
        hooks = self.perfil / "hooks.json"
        original = (config.read_bytes(), hooks.read_bytes())
        instalar(self.perfil, self.regra, migrar=False)
        self.assertEqual((config.read_bytes(), hooks.read_bytes()), original)
        self.assertEqual(tomllib.loads(config.read_text())["tui"]["status_line"], CAMPOS)
        self.assertEqual(len(json.loads(hooks.read_text())["hooks"]["SessionStart"]), 1)

    def test_preserva_barra_e_hooks_existentes(self):
        self.perfil.mkdir()
        config = self.perfil / "config.toml"
        config.write_text('[tui]\nstatus_line = ["model"]\n')
        hooks = self.perfil / "hooks.json"
        original = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": "true"}]}]}}
        hooks.write_text(json.dumps(original))
        instalar(self.perfil, self.regra, migrar=False)
        self.assertEqual(config.read_text(), '[tui]\nstatus_line = ["model"]\n')
        self.assertEqual(json.loads(hooks.read_text())["hooks"]["Stop"], original["hooks"]["Stop"])
        self.assertEqual(json.loads(hooks.with_suffix(".json.antes-statusline").read_text()), original)

    def test_preserva_variantes_toml_da_secao_tui(self):
        for original in (
            '[ "tui" ]\nshow_tooltips = false\n',
            'tui = { show_tooltips = false } # comentário com }\n',
            'tui.show_tooltips = false\n',
            "developer_instructions = '''\n[tui]\n'''\n[tui]\nshow_tooltips = false\n",
        ):
            with self.subTest(original=original):
                esperado = tomllib.loads(original)
                esperado["tui"]["status_line"] = CAMPOS
                self.assertEqual(tomllib.loads(configurar_barra(original)), esperado)

    def test_amplia_hook_instalado_sem_mudar_outro_hook_do_grupo(self):
        outro = {"type": "command", "command": "true"}
        aviso = {"type": "command", "command": "python3 aviso.py", "timeout": 10}
        grupo = {"matcher": "resume", "hooks": [outro, aviso]}
        original = json.dumps({"hooks": {"SessionStart": [grupo]}})
        atualizado = json.loads(atualizar_json(original, aviso["command"]))
        self.assertEqual(atualizado["hooks"]["SessionStart"], [
            {"matcher": "resume", "hooks": [outro]},
            {"matcher": "startup|resume|clear|compact", "hooks": [aviso]},
        ])

    def test_perfil_com_hooks_compartilhados_mantem_config_propria(self):
        self.perfil.mkdir()
        dono = self.base / "dono"
        dono.mkdir()
        compartilhado = dono / "hooks.json"
        compartilhado.write_text("{}\n")
        (self.perfil / "hooks.json").symlink_to(compartilhado)

        instalar(self.perfil, self.regra, migrar=False)

        config = (self.perfil / "config.toml").read_text()
        self.assertEqual(tomllib.loads(config)["tui"]["status_line"], CAMPOS)
        self.assertFalse((dono / "config.toml").exists())
        self.assertTrue((self.perfil / "hooks.json").is_symlink())
        self.assertIn("SessionStart", json.loads(compartilhado.read_text())["hooks"])
        self.assertTrue((dono / "hooks/avisos-terminal.py").is_file())

    def test_usa_a_mesma_regra_so_no_cli_interativo(self):
        instalar(self.perfil, self.regra, migrar=False)
        transcript = self.base / "sessao.jsonl"
        env = os.environ.copy()
        env.pop("LONGRUN_AVISOS", None)

        def executar(origem, ambiente):
            transcript.write_text(json.dumps({"type": "session_meta", "payload": {"originator": origem}}))
            return subprocess.check_output(
                [sys.executable, str(self.perfil / "hooks/avisos-terminal.py")],
                input=json.dumps({"transcript_path": str(transcript)}),
                text=True, env=ambiente,
            )

        aviso = executar("codex-tui", env)
        saida = json.loads(aviso)["hookSpecificOutput"]
        self.assertEqual(saida["additionalContext"], self.regra.read_text().strip())
        self.regra.write_text("Texto atualizado.\n")
        self.assertIn("Texto atualizado.", executar("codex-tui", env))
        self.assertEqual(executar("codex_exec", env), "")
        self.assertEqual(executar("codex-tui", {**env, "LONGRUN_AVISOS": "0"}), "")


class BarraClaudeTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.base = Path(pasta.name)
        self.perfil = self.base / "codex"
        self.claude = self.base / "claude com espaço"
        self.regra = self.base / "regra.md"
        self.regra.write_text("Situação.\n")

    def test_configura_barra_e_repete_sem_mudar(self):
        self.claude.mkdir()
        settings = self.claude / "settings.json"
        settings.write_text('{"model": "opus"}\n')
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude)
        dados = json.loads(settings.read_text())
        self.assertEqual(dados["model"], "opus")
        self.assertIn("statusline-agentes.py", dados["statusLine"]["command"])
        self.assertTrue((self.claude / "statusline-agentes.py").is_symlink())
        self.assertTrue(settings.with_suffix(".json.antes-statusline").is_file())
        original = settings.read_bytes()
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude)
        self.assertEqual(settings.read_bytes(), original)

    def test_preserva_barra_existente_sem_criar_arquivo(self):
        self.claude.mkdir()
        settings = self.claude / "settings.json"
        original = '{"statusLine": {"type": "command", "command": "minha-barra"}}\n'
        settings.write_text(original)
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude)
        self.assertEqual(settings.read_text(), original)
        self.assertFalse((self.claude / "statusline-agentes.py").exists())

    def test_erro_no_claude_nao_instala_o_codex(self):
        self.claude.mkdir()
        (self.claude / "settings.json").write_text("[]")
        with self.assertRaises(ValueError):
            instalar(self.perfil, self.regra, migrar=False, claude=self.claude)
        self.assertFalse(self.perfil.exists())

    def test_instala_skill_nos_dois_e_mantem_a_existente(self):
        skills_codex = self.base / "agents/skills"
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude, skills_codex=skills_codex)
        for pasta in (self.claude / "skills", skills_codex):
            skill = pasta / "session-handoff"
            self.assertTrue(skill.is_symlink())
            self.assertTrue((skill / "SKILL.md").is_file())
            self.assertTrue((skill / "scripts/handoff-grava.py").is_file())
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude, skills_codex=skills_codex)

        propria = self.base / "outra/skills"
        (propria / "session-handoff").mkdir(parents=True)
        (propria / "session-handoff/SKILL.md").write_text("minha\n")
        instalar(self.perfil, self.regra, migrar=False, skills_codex=propria)
        self.assertFalse((propria / "session-handoff").is_symlink())
        self.assertEqual((propria / "session-handoff/SKILL.md").read_text(), "minha\n")

    def test_skill_grava_handoff_no_projeto(self):
        projeto = self.base / "projeto"
        (projeto / "handoffs").mkdir(parents=True)
        script = Path(__file__).resolve().parents[1] / "skills/session-handoff/scripts/handoff-grava.py"
        subprocess.run(
            [sys.executable, str(script), "--assunto", "teste", "--raiz", str(projeto), "--sem-commit"],
            input="# Teste da skill\n\n## Objetivo\n" + "Conferir que a skill do kit grava o snapshot e o índice. " * 6 + "\n", text=True,
            capture_output=True, check=True,
        )
        self.assertIn("teste", (projeto / "handoffs/latest.md").read_text())
        self.assertEqual(len(list((projeto / "handoffs/history").glob("*-teste.md"))), 1)

    def test_barra_mostra_campos_nativos(self):
        instalar(self.perfil, self.regra, migrar=False, claude=self.claude)
        comando = json.loads((self.claude / "settings.json").read_text())["statusLine"]["command"]
        payload = {
            "workspace": {"project_dir": str(self.base / "meu-projeto")},
            "model": {"display_name": "Opus 5.5"}, "effort": {"level": "high"},
            "context_window": {"used_percentage": 34, "remaining_percentage": 66},
            "rate_limits": {"five_hour": {"used_percentage": 12.4},
                            "seven_day": {"used_percentage": 25}},
        }

        def executar(entrada):
            return subprocess.run(
                comando, shell=True, input=entrada, text=True,
                capture_output=True, check=True,
            ).stdout.strip()

        self.assertEqual(
            executar(json.dumps(payload)),
            "meu-projeto · Opus 5.5 high · contexto 66% livre até compactar · 5h 12% · semana 25%",
        )
        self.assertEqual(executar("{}"), "Claude")
        self.assertEqual(executar(""), "Claude")
        self.assertEqual(executar("não é json"), "Claude")
        self.assertEqual(executar('{"rate_limits": {"five_hour": null}, "context_window": {}}'), "Claude")


if __name__ == "__main__":
    unittest.main()
