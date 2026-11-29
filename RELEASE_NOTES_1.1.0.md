# TermColor Manager — Atualização 1.1.0

## Novidades

- Escolha cores por hexadecimal, RGB (`255, 80, 120`) ou entre 40 presets nomeados.
- Novo banner ASCII no menu.
- Gradiente rainbow no Cava; como os demais handlers aplicam uma cor única, o rainbow é restrito a ferramentas com suporte explícito a gradiente. Atualmente, somente Cava é compatível; as outras ferramentas são ignoradas nesse modo.
- Verificação automática e silenciosa de tags semânticas do GitHub ao iniciar o app. Se uma versão mais nova estiver disponível, o programa atualiza a instalação e pede para reiniciar; se a rede estiver indisponível ou não houver tag mais nova, abre o menu normal sem interromper o uso.
- Restaurar configurações recupera o backup mais antigo (estado anterior à primeira alteração), em vez do backup mais recente, que podia conter a cor aplicada. Se o TermColor criou a configuração do Cava do zero, restaurar remove esse arquivo.

## Como usar

Ao aplicar cor, selecione Hex, RGB, preset ou Rainbow no menu. Os presets aceitam número ou nome. RGB aceita `r,g,b` ou `rgb(r,g,b)`, com canais de 0 a 255. Rainbow configura o gradiente do Cava.

A atualização automática instala tags versionadas mais novas. Para conferir manualmente, use `termcolor update`; `termcolor version` exibe a versão instalada.

> Nota: a versão do código foi preparada como 1.1.0. Uma tag Git só pode ser publicada depois que as alterações forem integradas ao branch de lançamento.
