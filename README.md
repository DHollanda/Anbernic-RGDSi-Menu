# Anbernic RGDSi Menu

Menu estilo Nintendo DSi para o EmulationStation do ROCKNIX no **Anbernic RG DS** (duas telas, canvas 1920×480).
Feito por Claude e Codex em 2026-11-28, a partir do tema comunitário [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye) (licença MIT, ver `theme/LICENSE`).

Os arquivos de `theme/` e `rocknix-config/` foram copiados **do próprio RG DS** (estado de 2026-11-28 ~20h40), então
incluem os últimos ajustes feitos direto no aparelho.

## Pastas

| Pasta | Conteúdo | Lugar no RG DS |
|---|---|---|
| `theme/` | O tema completo (XML, imagens, fontes, sons, scripts, ferramentas) | `/storage/.config/emulationstation/themes/dii-ess-aye` |
| `rocknix-config/sway/config` | Layout das duas telas, foco do ES, fade-in do menu | `/storage/.config/sway/config` |
| `rocknix-config/mako/config` | Notificações (volume) no estilo DSi | `/storage/.config/mako/config` |
| `rocknix-config/system.d/` | Overrides: LED da bateria pisca a 15% (poll 250 ms); `input` usa `input_sense_rgds.sh` (volume rápido) | `/storage/.config/system.d/` |
| `rocknix-config/emulationstation/` | `es_settings.cfg`, `es_systems.cfg` (aba 3DS: `.3ds`/`.cia`/`.sh`), `es_input.cfg` | `/storage/.config/emulationstation/` |
| `extras/previews/` | Capturas das versões (v2 a v8, prévias do Codex) | — |
| `extras/historico/` | Pacotes intermediários enviados ao aparelho durante o trabalho | — |
| `extras/sounds-originais/` | Sons do DSi fornecidos pelo usuário (fonte dos sons do tema) | — |
| `extras/README-pacote-codex.md` | README original do pacote do Codex (detalhes de instalação) | — |

Notas do Claude sobre botões e pastas: `theme/NOTA_CLAUDE_BOTOES_E_PASTAS.txt`.

## Instalar / reaplicar no RG DS

```sh
# copiar theme/ para /storage/.config/emulationstation/themes/dii-ess-aye e então:
bash /storage/.config/emulationstation/themes/dii-ess-aye/scripts/enable_theme_rgds.sh
```

O script guarda as configurações anteriores em `/storage/.config/dii-ess-aye-backup-AAAAmmdd-HHMMSS/` e reinicia o `essway`.
Os arquivos de `rocknix-config/` são referência do estado do aparelho; o `es_systems.cfg` também tem a entrada do
port de Pokémon ORAS na aba 3DS.

## Principais recursos

- Título "Anbernic RGDSi Menu" na fonte DSi, data/hora, bateria em 4 segmentos, volume e perfil no topo.
- Sons de voltar/selecionar, som de início e música do menu do DSi.
- Boot com APNG/GIF e fade sincronizado nas duas telas; fade-in do menu.
- Lista de pastas centralizada; aba 3DS visível mesmo vazia.
- `start_es_rgds.sh` recria `/tmp/cores` (jogos que voltavam ao menu) e liga `SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS=1`.
- Popup de volume do ES desligado (usa o aviso DSi via mako, só com o ES em foco).
