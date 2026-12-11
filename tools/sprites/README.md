# Personagens e páginas de teste em alta (hi-bit)

Elenco em pixel art 16-bit no estilo SNES, com animação de andar, sentar e ação, e as páginas de teste de cada cenário
na resolução nova (3x).

## Origem das figuras

- `in/` e `limpo/`: quatro vistas de cada personagem (frente, 3/4, lado, costas), já no tamanho do jogo.
- `novas/` e `novas96/`: folhas geradas (fundo magenta) e os scripts que as cortam: `cortar.py` (folhas com grade de 6 px)
  e `cortar96.py` (folhas sem grade fixa, com fileira de ação). `franja.py` limpa a franja magenta do contorno.
- `derivar.py` / `derivar2.py`: Bia, Dona Bela, Dona Zefa, Seu Zé, Júnior e Dona Cícera, derivados das folhas originais.
- `extra_novos.json`: medidas de andar e sentar dos personagens vindos de folhas novas (e o número de quadros de ação).

## Gerar

    python3 animar.py          # folha.png / folha.json: todas as animações de todo o elenco
    python3 montar.py          # padaria
    python3 montar_casa.py     # casa de Seu Raimundo
    python3 montar_quintal.py  # quintal de Dona Zefa
    python3 montar_rua.py      # rua de 1991 (tecla 9 alterna 1994)
    python3 montar_rua96.py    # rua de 1996, com a gravação

As páginas saem em `preview/hibit/`. Os cenários em alta vêm de `assets/hires/`, produzidos pelos scripts
`tools/*_hires.py` (ampliação) e `tools/*_hibit.py` (objetos, placas e fios desenhados direto na escala nova).
