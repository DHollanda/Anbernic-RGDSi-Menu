# Anbernic RGDSi Menu

**Português** · [English](README.en.md)

Menu no estilo do Nintendo DSi para o EmulationStation do **ROCKNIX** no **Anbernic RG DS**. O menu ocupa as duas telas
(um canvas de 1920×480). O pacote também traz ajustes de sistema: LED de bateria, volume rápido, animação de boot e mais.

Baseado no tema comunitário [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye) (MIT), adaptado para o RG DS
por Claude e Codex.

## O que muda

**No menu**
- Título "Anbernic RGDSi Menu" na fonte do DSi; fundo claro com linhas finas.
- Barra superior com nome, data, hora (24 h), volume e bateria em 4 segmentos (com ícone de carregando).
- Sons do DSi: voltar, rolar e selecionar, som de início e música do menu.
- Animação de boot com fade nas duas telas, sincronizada, e fade-in do menu.
- Aba **3DS** sempre visível, mesmo vazia (aceita `.3ds` e `.cia`).

**No sistema** (tudo com backup e reversível pelo desinstalador)
- **LED de bateria** (LED de cima, fora do carregador):

  | Bateria | LED |
  |---|---|
  | acima de 20% | verde |
  | 20% a 16% | vermelho |
  | 15% a 11% | vermelho piscando devagar |
  | 10% a 6% | vermelho piscando mais rápido |
  | 5% a 3% | vermelho piscando bem rápido |
  | 2% ou menos | vermelho fixo |

  No carregador ele não pisca, e o LED âmbar (de baixo) mostra que está carregando. O estado é lido a cada 0,25 s,
  então o LED reage na hora ao ligar ou tirar o carregador.
- **Volume rápido**: o volume muda assim que você aperta + ou −, e os botões repetem mais rápido e sem travadas.
  Um aviso de volume no estilo DSi aparece só no menu; durante os jogos não aparece nada.
- **Interface original oculta**:
  - o popup de volume do EmulationStation e o aviso "Volume: X%" do ROCKNIX dão lugar ao aviso DSi;
  - a tela de carregamento do EmulationStation é substituída pela animação de boot;
  - o menu de opções não cobre mais a tela inteira, e os sliders (como os de volume) não passam por cima dos
    textos;
  - a tela de baixo não é mais desligada no menu;
  - sistemas sem jogos ficam ocultos e reaparecem sozinhos quando recebem jogos (os que você ocultou à mão continuam
    ocultos).
- **Economia de energia do menu desligada**: o menu não espera depois de ficar parado.
- **DraStic (Nintendo DS)** abre ocupando as duas telas, sem barra de título.
- **Cores do RetroArch**: o boot recria `/tmp/cores`. Sem isso, alguns jogos voltavam direto ao menu.

## Requisitos

- Anbernic RG DS com ROCKNIX, testado na versão `20261001`.
- Ter ligado o aparelho pelo menos uma vez, para o ROCKNIX criar as configurações.
- Rede (SSH ou compartilhamento) **ou** acesso ao cartão para copiar os arquivos.

## Instalação

Baixe o repositório (**Code → Download ZIP**) e extraia. A pasta pode se chamar `Anbernic-RGDSi-Menu` ou
`Anbernic-RGDSi-Menu-main`.

### Opção A: pelo menu, sem SSH

1. Copie a pasta inteira para dentro de `roms` (fica `/storage/roms/Anbernic-RGDSi-Menu`). Você pode usar o
   compartilhamento de rede do ROCKNIX (`\\IP-DO-RG-DS\roms` no Windows) ou o cartão.
2. Copie **só** o arquivo `ports/Install RGDSi Menu.sh` para `roms/ports`.
3. No RG DS: **Start → Game Settings → Update Gamelists** (ou reinicie). Depois abra **Ports → Install RGDSi Menu**.
4. O menu reinicia sozinho em alguns segundos, já com o tema.

### Opção B: por SSH

```sh
# no PC (troque o IP):
scp -r Anbernic-RGDSi-Menu root@IP-DO-RG-DS:/storage/roms/
# no RG DS:
ssh root@IP-DO-RG-DS
bash /storage/roms/Anbernic-RGDSi-Menu/install.sh --name "Seu nome"
```

### Opções do instalador

| Opção | O que faz |
|---|---|
| `--name NOME` | Nome no canto superior esquerdo (até 10 letras; padrão `RG DS`). Fica salvo para as próximas instalações. |
| `--keep-3ds-extensions` | Não reduz a lista de extensões da aba 3DS para `.3ds`/`.cia` |
| `--no-restart` | Não reinicia o menu ao terminar |
| `--force` | Instala mesmo se não detectar RG DS + ROCKNIX (por sua conta) |

O registro fica em `/storage/.config/rgdsi-menu/install.log`.

### Boot mais rápido (opcional, por SSH)

O U-Boot do ROCKNIX espera 2 s antes de carregar o sistema, e o LED só acende depois disso. Esta ferramenta troca
essa espera para 0 (muda 1 byte do U-Boot no cartão e a verificação sha256 dele). Ela não roda no instalador:

```sh
T=/storage/.config/emulationstation/themes/dii-ess-aye/tools
python3 $T/uboot_bootdelay.py check          # só mostra o valor atual
python3 $T/uboot_bootdelay.py set 0 --yes    # grava; antes salva um backup em /storage/.config/rgdsi-menu/
python3 $T/uboot_bootdelay.py restore /storage/.config/rgdsi-menu/uboot-backup-<data>.img   # volta ao original
```

Ela mexe na área de boot do cartão: guarde uma cópia do backup no PC. Se algo der errado, o aparelho não liga até
o backup ser regravado a partir do setor 64 do cartão. Uma atualização do ROCKNIX que troque o U-Boot volta a espera
de 2 s.

## Depois de atualizar o ROCKNIX

Quase tudo fica em `/storage` e sobrevive às atualizações. Se algo voltar ao padrão (por exemplo, o volume rápido, que
é gerado a partir do script do próprio ROCKNIX), rode de novo:

```sh
bash /storage/.config/emulationstation/themes/dii-ess-aye/scripts/enable_theme_rgds.sh
```

Se o script do ROCKNIX mudar e não der para ajustá-lo, o volume rápido é desligado sozinho, o volume padrão continua
funcionando e o resto do tema não é afetado.

## Desinstalar

- Pelo menu: copie `ports/Uninstall RGDSi Menu.sh` para `roms/ports` e abra-o em **Ports**.
- Por SSH: `bash /storage/roms/Anbernic-RGDSi-Menu/uninstall.sh` (com `--purge` apaga também a pasta do tema e os
  backups).

O desinstalador:
- remove os overrides do systemd (launcher, volume, LED);
- volta o tema `system-theme`, o popup de volume e os sistemas ocultos;
- restaura a lista de extensões do 3DS, a configuração do sway e as notificações como estavam antes da primeira
  instalação.

## Onde fica cada coisa

| No repositório | No RG DS |
|---|---|
| `theme/` | `/storage/.config/emulationstation/themes/dii-ess-aye` |
| — (criado pelo instalador) | `/storage/.config/system.d/{essway,input,batteryledstatus}.service.d/rgdsi-menu.conf` |
| — | `/storage/.config/sway/config` (bloco "DSi dual-screen theme window placement"). O ROCKNIX recria esse arquivo em todo boot, então o launcher do tema reaplica o bloco antes de abrir o menu. |
| `theme/assets/mako/config` | `/storage/.config/mako/config` |
| — | `/storage/.config/rgdsi-menu/` (backups, `original/`, nome, log) |
| `theme/tools/rgdsi_config.py` | ajustes do `es_settings.cfg`, do `es_systems.cfg`, do sway e do volume |
| `rocknix-config/` | só referência: cópia das configurações do RG DS de quem criou o tema (não é usada pelo instalador) |
| `extras/` | prévias, pacotes intermediários e sons originais usados na criação |

## Problemas comuns

- **Menu sem resposta aos botões**: rode `enable_theme_rgds.sh` de novo. Ele recoloca a regra de foco no sway.
- **Volta ao tema antigo depois de reiniciar**: confira se existe
  `/storage/.config/system.d/essway.service.d/rgdsi-menu.conf`.
- **Jogo abre e volta ao menu**: veja `/var/log/es_launch_stderr.log`. Os links em `/tmp/cores` são recriados a cada
  boot.

## Créditos e licenças

- Tema base: [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye), licença MIT (`theme/LICENSE`).
- Fonte NDS12, de Caveras: CC BY-NC-SA, **uso não comercial** (`theme/assets/fonts/nds12/`).
- Sons e fonte do DSi são da Nintendo e foram incluídos para uso pessoal. Não redistribua comercialmente.
- Scripts de sistema baseados nos do ROCKNIX (GPL-2.0).
