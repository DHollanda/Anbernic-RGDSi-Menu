# DSi style theme for ROCKNIX RG DS

Este pacote usa como base o tema comunitário **dii-ess-aye** de Noxwell, com licença MIT. O tema foi feito para dar ao EmulationStation do ROCKNIX uma aparência de menu DSi e distribuir a interface entre as duas telas do RG DS.

## O que inclui

- Canvas de 1920×480 com a composição do menu da imagem de referência: painel de fotos e câmeras na tela superior, título e cartões na inferior.
- Título **Anbernic RGDSi Menu** na fonte DSi; fundo claro com linhas finas; data, hora, bateria em quatro segmentos, volume e perfil Dan no topo.
- Efeitos de voltar/rolar e selecionar do DSi, som de início e música do menu a partir dos arquivos locais em `SOUNDS`.
- Notificação de volume em estilo DSi, exibida apenas quando o EmulationStation está em foco; o aviso de volume some durante os jogos.
- O carrossel de jogos prefere a imagem informada no metadado `image` de cada jogo. Para ter ícones por ROM, associe a arte no `gamelist.xml` do ROCKNIX.
- Instalação específica para RG DS. O script `scripts/enable_theme_rgds.sh` ativa o tema, ajusta o layout das duas telas e cria uma cópia de segurança das configurações antes de editá-las.
- A data é atualizada quando o menu inicia; o relógio do ROCKNIX continua ao vivo em formato de 24 horas.
- A aba nativa **3DS** fica visível mesmo vazia, usa o logo 3DS do tema e aceita `.3ds` e `.cia`. O EmulationStation filtra pela extensão, não verifica a encriptação interna de CIA; coloque nessa pasta apenas CIA não encriptado. Nenhum port foi adicionado, conforme solicitado; os arquivos continuam nos locais atuais.
- O arranque recria em `/tmp/cores` links para os cores RetroArch instalados. Eles estavam ausentes, o que fazia o RetroArch voltar ao menu ao falhar ao carregar o core.
- O modo de economia do menu foi desativado para reduzir a espera após inatividade. A detecção do LED de bateria consulta a carga a cada 250 ms e pisca em vermelho a partir de 15% quando está descarregando.

## Ativar no RG DS

O pacote está instalado em `/storage/.config/emulationstation/themes/dii-ess-aye`. Para reaplicar a configuração após reiniciar o aparelho, execute por SSH:

```sh
bash /storage/.config/emulationstation/themes/dii-ess-aye/scripts/enable_theme_rgds.sh
```

O script reinicia o serviço gráfico `essway` para carregar o canvas 1920×480. Ele preserva as regras existentes em `/storage/.config/sway/config` e guarda os arquivos anteriores em `/storage/.config/dii-ess-aye-backup-AAAAmmdd-HHMMSS/`.
Ele também aplica o estilo DSi às notificações, ativa o aviso de volume apenas no menu, encurta o intervalo de repetição dos botões de volume e coloca o EmulationStation na área de trabalho que abrange as duas telas.

O script `tools/configure_rgds_systems.py`, executado no aparelho, limita a lista do sistema 3DS a `.3ds` e `.cia`; `tools/configure_rgds_visibility.py` mantém o 3DS vazio visível sem mostrar todos os sistemas sem pasta. Para desfazer essas duas alterações, restaure `es_systems.cfg.rgds-backup` e `es_settings.cfg.rgds-backup` em `/storage/.config/emulationstation/` e reinicie `essway`.

Para voltar ao tema padrão, escolha `system-theme` em **Start → UI Settings → Theme Set** e reinicie o frontend.

## Fonte

- Projeto base e autoria: [beebono/dii-ess-aye](https://github.com/beebono/dii-ess-aye)
- Licença MIT em `LICENSE`; mantenha o aviso ao redistribuir o pacote.
- É uma interpretação visual DSi para EmulationStation. O áudio usa os arquivos fornecidos pelo usuário; outros sons do DSi que não estavam na pasta `SOUNDS` não são incluídos.
