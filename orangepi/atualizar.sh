#!/bin/bash
# A cidade que somos: atualiza o jogo do Orange Pi a partir do GitHub, sem senha e sem tela.
# Lê orangepi/manifesto.txt, baixa só os arquivos que mudaram para uma pasta à parte e, se tudo chegou inteiro,
# troca de uma vez. Sem internet ou com download pela metade, o jogo que já estava na placa fica como está.
# Uso:  atualizar.sh          baixa em segundo plano e deixa pronto (não mexe no jogo aberto)
#       atualizar.sh aplicar  troca pelos arquivos prontos, se houver (o abrir.sh faz isso antes de abrir o jogo)
# O abrir.sh chama os dois a cada vez que a placa liga: a versão baixada hoje vale a partir da próxima vez que ligar.
REPO="${REPO:-https://raw.githubusercontent.com/cintiavtrno/acidadequesomos/main}"
JOGO="${JOGO:-$HOME/jogo}"
NOVO="$JOGO/.atualizando"
LOG="$JOGO/atualizacao.log"
PRONTO="$JOGO/.pronto"
mkdir -p "$JOGO"
aplicar() {
  [ -f "$PRONTO/manifesto.txt" ] || return 0
  [ -d "$PRONTO/arq" ] && cp -a "$PRONTO/arq/." "$JOGO/"
  chmod +x "$JOGO/orangepi/atualizar.sh" "$JOGO/orangepi/desligar_controle.py" 2>/dev/null
  cp "$JOGO/orangepi/atualizar.sh" "$JOGO/atualizar.sh" 2>/dev/null && chmod +x "$JOGO/atualizar.sh"
  cp "$JOGO/orangepi/desligar_controle.py" "$JOGO/desligar_controle.py" 2>/dev/null
  mv "$PRONTO/manifesto.txt" "$JOGO/manifesto.txt"; rm -rf "$PRONTO"
  echo "== $(date '+%d/%m %H:%M') versão nova aplicada" >> "$LOG"
}
if [ "$1" = "aplicar" ]; then aplicar; exit 0; fi
exec 9>"$JOGO/.trava"; flock -n 9 || exit 0                     # uma atualização por vez
{
echo "== $(date '+%d/%m %H:%M') atualizando"
for i in $(seq 1 30); do                                         # espera a internet subir depois de ligar
  wget -q --spider --timeout=5 "$REPO/orangepi/manifesto.txt" && break; sleep 4
done
rm -rf "$NOVO"; mkdir -p "$NOVO"
if ! wget -q --timeout=20 -O "$NOVO/manifesto.txt" "$REPO/orangepi/manifesto.txt" || [ ! -s "$NOVO/manifesto.txt" ]; then
  echo "sem internet ou sem resposta do GitHub; fica a versão atual"; rm -rf "$NOVO"; exit 0
fi
if cmp -s "$NOVO/manifesto.txt" "$JOGO/manifesto.txt" || cmp -s "$NOVO/manifesto.txt" "$PRONTO/manifesto.txt"; then echo "já está na versão mais nova"; rm -rf "$NOVO"; exit 0; fi
FALTOU=0; N=0
while read -r SHA TAM CAM; do
  [ -z "$CAM" ] && continue
  if [ -f "$JOGO/$CAM" ] && [ "$(sha1sum "$JOGO/$CAM" | cut -d' ' -f1)" = "$SHA" ]; then continue; fi
  mkdir -p "$NOVO/arq/$(dirname "$CAM")"
  if wget -q --timeout=30 --tries=3 -O "$NOVO/arq/$CAM" "$REPO/$CAM" && [ "$(sha1sum "$NOVO/arq/$CAM" | cut -d' ' -f1)" = "$SHA" ]; then
    N=$((N + 1))
  else
    echo "falhou: $CAM"; FALTOU=1; break
  fi
done < "$NOVO/manifesto.txt"
if [ "$FALTOU" = 1 ]; then echo "download incompleto; fica a versão atual"; rm -rf "$NOVO"; exit 0; fi
rm -rf "$PRONTO"; mv "$NOVO" "$PRONTO"
echo "baixados $N arquivo(s); a versão nova entra na próxima vez que a placa ligar"
} >> "$LOG" 2>&1
tail -n 200 "$LOG" > "$LOG.tmp" 2>/dev/null && mv "$LOG.tmp" "$LOG"
