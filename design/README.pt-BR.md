# Merry: documento de design

[English](README.md) | **Português**

Documento vivo. Registra **o que o jogo quer fazer o jogador sentir** e
**por que** cada mecânica é como é. Os números servem de referência e podem
mudar; a fonte da verdade é sempre o código (cada seção aponta onde).

Quando uma decisão mudar, atualize a seção correspondente e acrescente uma
linha no [registro de decisões](#registro-de-decisões). Atualize também a
versão em inglês: o CI falha se um commit mudar só uma das duas (veja
[Traduções](#traduções)).

**O jogo em resumo:** um tiro com visão de cima feito de fases rápidas e
letais, sem pontos de retorno, em que morrer manda o jogador de volta ao
início da fase. Termina numa luta longa contra o chefe que testa o domínio:
decorar os ataques, desviar e atacar nas brechas.

## Pilares

Toda mecânica nova deve servir a pelo menos um deles e não contrariar nenhum.

1. **Sentir-se como a Merry.** Ela mata criaturas para não ter que parar e
   refletir. O jogo recompensa seguir em frente matando, não parar.
2. **Uma mulher, uma arma.** Ela invade o paraíso só com uma magnum. A arma
   já é letal por si só: nada no jogo aumenta o dano dela.
3. **Embalo.** O jogador pega ritmo no começo da fase e corre para manter a
   adrenalina cheia até o fim.

**As mortes são secas, de propósito.** Sem tremor de tela, sem pausa no
acerto, sem corpos voando: a criatura só morre. É o ponto de realidade
na visão distorcida da Merry: tudo pode ser morto, até no paraíso. O que
recompensa uma morte é o que ela faz com a Merry (a barra, a velocidade,
a sequência, a música), nunca a morte em si.

## Merry

Código: `src/entities/characters/player.py`, `src/entities/characters/merry.py`

| | Valor |
|---|---|
| Vida | 100 |
| Velocidade base | 300 px/s |
| Invencibilidade após um golpe | 0,5 s (não vale para dano contínuo, como o raio) |

- Movimento em 8 direções, com a mesma velocidade na diagonal.
- A colisão com o cenário usa a metade de baixo do sprite (os pés,
  `src/utils/feet.py`); pisar numa espada caída e chegar à saída também.
- **Sprite atual é placeholder.** A versão final está em produção e deve ser
  salva em `assets/images/characters/merry/merry.png`. O formato esperado da
  folha (tamanho dos quadros, linhas por direção) está em
  `src/graphics/skin/character_skin.py`; se mudar, o `CharacterSkin` precisa ser
  ajustado.

## Magnum

Código: `src/entities/weapons/magnum.py`, `src/entities/weapons/weapon.py`

| | Valor |
|---|---|
| Dano por tiro | 25 (fixo, ver pilar 2) |
| Tambor | 6 balas |
| Reserva inicial | 6 balas |
| Munição no chão | +6 balas |
| Intervalo entre tiros | 0,55 s |
| Recarga | 1,5 s (mais rápida com adrenalina) |
| Velocidade do projétil | 1800 px/s |

## Adrenalina

Código: `src/entities/characters/player.py`

**Intenção:** com a barra cheia, o jogador se sente imparável. Com a barra
vazia, se sente só uma humana sobrevivendo. Na lore, é o espetáculo sangrento
que mantém a Merry engajada.

- **Ganho só por morte**, nunca por acerto ou esquiva (pilar 1).
- **Perda rápida e constante, de propósito:** depois de 1 s sem matar, cai
  2 pontos por segundo. Parar é punido (pilar 3).
- **Efeitos proporcionais à barra** (metade da barra, metade do bônus):

| Adrenalina | Velocidade | Recarga |
|---|---|---|
| 0 | 300 px/s | 1,5 s |
| 50 | 450 px/s | 1,0 s |
| 100 | 600 px/s | 0,75 s |

- **Não aumenta o dano** (pilar 2).
- **É o volume da música** na fase (veja Som): o espetáculo é ouvido
  conforme cresce.
- **Sequência de mortes:** cada morte soma um à sequência. Depois da
  última morte, a sequência cai um por um, cada número durando 1 s, e a
  próxima morte continua do que sobrou (uma morte no "x4" depois de uma
  pausa curta pode dar "x4" de novo, não "x5"). A sequência aparece como "x2", "x3"... ao lado
  da barra, e esse é o bônus: "x3" dá 30% a mais de adrenalina sobre a
  base, até o dobro no "x10" (10, 12, 13, 14, 15, 16... com borboletas).
  A primeira morte, que não mostra contador, dá só a base. Ela premia ir
  direto para a próxima morte, sem parar para decidir.
- **Recarregar nunca é uma aposta.** É só uma pausa, sem nada para
  acertar ou ganhar. A Merry mata para não precisar pensar no que sente;
  parar deve ser vazio, não mais uma tarefa.
- **A visão não muda.** Uma visão que se abria com a barra foi testada
  e descartada: ficou pior.

**Ritmo necessário:** uma borboleta (10 pontos) cobre 6 s de barra (1 s de
espera mais 5 s de perda). Para manter a barra estável, o jogador precisa
matar uma borboleta a cada 6 s, no mínimo. Para encher do zero, são 7
borboletas numa sequência (10 + 12 + 13 + 14 + 15 + 16 + 17), contra 10 sem
ela; um tambor inteiro dá 80 em vez de 60.

## Inimigos

Código: `src/entities/enemies/enemy.py`

**Os inimigos dormem** até a Merry chegar a 500 px deles (cerca de metade
da diagonal da tela, então acordam ao entrar na visão) ou atirar neles. A
partir daí, eles a perseguem. Sem isso, todas as criaturas de uma fase
longa iriam atrás dela ao mesmo tempo.

### Borboleta ciano

Código: `src/entities/enemies/butterflies/`

| | Valor |
|---|---|
| Vida | 1 (qualquer tiro mata) |
| Dano por contato | 10 |
| Velocidade | 120 px/s, sempre em direção à Merry |
| Adrenalina ao morrer | 10 |

É o "combustível" da adrenalina: fraca, numerosa, vem até o jogador.

### Anjo

Código: `src/entities/enemies/angel/`

Inimigo com duas formas. Dá 25 de adrenalina ao morrer. Voa: atravessa
obstáculos, mas não sai da área do piso.

**Fraco de perto:** o raio só toca o chão na ponta, então não consegue
acertar a Merry quando ela está perto do anjo. Por isso ele mantém
distância nas duas formas.

**Forma 1: espadas em órbita**

- Quatro espadas giram em volta dele. Encostar nelas causa 20 de dano.
- **Distância:** fica entre 190 e 250 px da Merry. Longe o bastante para ela
  não encostar nas espadas em órbita (alcance de cerca de 145 px), perto o
  bastante para a estocada alcançá-la.
- **Estocada (ataque ativo):**
  1. A espada mais próxima da Merry sai da órbita. A posição em que ela
     deveria estar continua girando com as outras.
  2. Ela gira em volta do anjo até apontar para a Merry.
  3. Trava por 0,4 s: é a janela para o jogador desviar.
  4. Estoca, avançando 110 px, e causa 20 de dano.
  5. Recolhe e volta para a sua posição na órbita.
  - O anjo fica parado durante a estocada, para o ataque ser legível. Há 1 s
    de intervalo entre estocadas.
- As espadas bloqueiam tiros.
- **Cai com 3 tiros.** Ao cair, solta as espadas, que ficam no chão. Só
  a lâmina corta, e só os pés da Merry nela: andar sobre uma espada
  caída fere quando os pés dela tocam a lâmina. Os pés são os mesmos do
  cenário, a metade de baixo do sprite (`src/utils/feet.py`); a guarda, o cabo e o pomo, e o resto do corpo passando por
  cima, não ferem. Enquanto giram e atacam, a espada inteira fere em
  qualquer parte dela.

**Forma 2: o olho**

- O olho acompanha a Merry com o olhar.
- **Distância:** se afasta e fica entre 320 e 440 px da Merry.
- **Ciclo:** 1 s parado, 1 s carregando, 1,5 s disparando.
- **Carga:** uma esfera de luz cresce sobre a íris. A mira fica travada.
- **Raio:** a esfera se estica até onde a Merry estava no disparo, com a
  largura da íris. Causa 25 de dano por segundo, sem invencibilidade.
  - O anjo voa, então o raio desce inclinado e **só toca o chão na ponta**.
    O resto passa por cima da Merry sem machucar.
  - A área de dano é um círculo em volta da ponta, com raio igual à altura
    da Merry, medido a partir dos pés dela. O raio mira nos pés.
  - O raio gira atrás da Merry a no máximo 25° por segundo.
  - A ponta cresce ou encolhe atrás dela a no máximo 150 px por segundo.
  - Os dois limites existem para o raio poder acertar, mas não garantir o
    acerto: quem fica parado leva o raio inteiro (37,5 de dano). Quem corre
    de lado, recua ou passa por baixo do raio em direção ao anjo escapa com
    parte do dano.
- **Um tiro no olho mata, de propósito.** O olho vai ganhar um tipo de
  defesa, ainda em projeto. Hoje qualquer tiro conta como tiro no olho.

### Chefe final: Cupido e Afrodite (planejado, ainda não existe no código)

**Conceito:** a Merry chega à área final e encontra o Cupido. Ela dá três
tiros na cabeça dele, e ele cai. Uma pausa dramática; então o corpo começa a
se mexer, e dele sai o verdadeiro chefe final: **Afrodite**, o verdadeiro
símbolo do amor naquele mundo, a encarnação da luxúria.

**Cena do Cupido (semiautomática)**

- O jogador controla o tiro, mas não o desfecho.
- A Merry dá **dois tiros automaticamente** e o Cupido cai.
- Uma instrução de atirar aparece na tela: o **terceiro tiro é
  obrigatório** e faz a cena seguir.
- A instrução continua na tela depois disso: a Merry atira uma vez a cada
  aperto, quantas vezes o jogador quiser.

**Afrodite**

- **Visual:** chefe gigante, que ocupa grande parte da tela. Em contraste
  com a aparência inocente do Cupido, tem um visual apelativo, no estilo
  fan service. Deve ser inequivocamente adulta, o que também reforça o
  contraste com o Cupido.
- **Barra de vida** na tela, como um chefe clássico.
- **Vida: 2500** (ponto de partida, a ajustar nos testes). São 100 tiros.
  Com a adrenalina cheia, a Merry causa no máximo cerca de 42,5 de dano por
  segundo, então a luta dura cerca de 1 minuto atirando sem parar, ou perto
  de 3 minutos se o jogador conseguir atacar em cerca de 35% do tempo.
- **Morrer recomeça a luta do início,** mesmo perto do fim. Não há pontos
  de retorno entre as fases.
- **Sem munição na arena.** A última fase antes do chefe é cheia de
  munição; quem não se abastecer precisa voltar para buscar. A reserva não
  tem limite, então comporta as 100 balas que a luta exige.
- **Voltar:** o jogador só pode voltar para a fase imediatamente anterior
  ao chefe, e a joga de novo desde o início.
- **Munição depois de morrer:** volta para a que a Merry tinha no save do
  início da luta. Ficar sem balas numa tentativa não estraga a próxima; o
  jogador só precisa voltar se o estoque com que chegou não bastar.
- **A forma dela nunca muda.** Se a luta tiver fases, são fases só do
  conjunto de ataques. No máximo, o corpo dela mantém as marcas do dano
  sofrido.
- **Vulnerável em todos os pontos:** não há pontos fracos; qualquer acerto
  no corpo conta.
- **Ataques:** quase todos físicos, clássicos de chefe gigante. Cada um tem
  um **sinal visível e um atraso** antes de acertar.
- **Golpe de 200 de dano:** mata a Merry com um único golpe, já que ela tem
  100 de vida.
- **O teste de domínio do jogo:** o jogador decora o conjunto de ataques e
  ataca nas brechas entre eles. Um erro basta para perder.
- **Adrenalina travada em 100%** durante toda a luta: não há criaturas para
  matar e manter a barra, e a barra cheia (velocidade máxima, recarga mais
  rápida) ajuda o jogador a desviar e punir.
- **Arena:** um espaço fechado, como um templo. A câmera mostra a arena
  inteira de uma vez.
- **Nota sobre lojas:** conteúdo sexual precisa ser declarado em lojas como
  Steam e itch.io e, dependendo do nível declarado, a página pode ficar
  oculta por padrão para parte dos usuários. Decidir cedo o quanto a arte
  vai mostrar.

### Observer (em parte no código)

Código: `src/entities/characters/observer.py`

**Conceito:** depois de zerar o jogo uma vez, uma pequena figura branca
passa a acompanhar a Merry. É o Observer do Humanity Simulator, mas o jogo
nunca diz isso nem explica de onde ele vem. Ele não luta, não dá recursos,
não abre caminhos e não oferece nenhuma vantagem mecânica (pilar 2).
Apenas está ali.

- **A inversão:** no Humanity Simulator, ele observava pessoas que nunca
  o percebiam. Aqui, acompanha alguém que o vê e questiona sua existência.
- **A Merry tenta entendê-lo:** aproxima o rosto, acena diante dos olhos
  dele, pergunta de onde ele veio, tenta descobrir se ele entende suas
  palavras, espera que pisque. Nenhuma resposta: ele não tem nada além de
  olhos, e não pisca.
- **Com o tempo,** ela talvez se acostume com a companhia dele,
  justamente porque ele não parece querer nada dela.
- **A Merry fala com ele, com legendas,** enquanto a fase continua. A
  única resposta dele é o silêncio: "...", na caixa. Cada fala tem um gatilho próprio e acontece uma vez
  por jogo: morrer ou usar Continue não a repete, New game repete. Uma
  fala só conta como dita depois que a caixa a mostra por inteiro; se
  morrer ou sair do jogo a interrompe, o gatilho a traz de novo. A
  caixa no rodapé da tela mostra quem fala acima do texto, tem espaço
  para pelo menos duas linhas de texto e nunca pausa o jogo. O texto é
  digitado, 40 letras por segundo, com pausas curtas depois da
  pontuação, então "..." aparece um ponto de cada vez; o tempo da fala na
  tela só começa quando ela termina de ser digitada, para a digitação
  nunca roubar tempo de leitura.
- **Primeira fala:** a primeira vez que o jogador atira nele. A bala
  atravessa e, logo depois, a Merry diz "..." e então "What are you?".
  Ele responde "...". Na caixa ele é sempre "???", por enquanto, para o
  jogador saber que algo respondeu sem saber o quê.
- **Ele nunca faz a Merry parar.** O jogador pode parar por curiosidade,
  e aí a adrenalina cai como em qualquer outra parada: o jogo não pede
  essa pausa, só deixa que ela custe alguma coisa (pilar 1).
- **Cutscenes breves** podem vir depois, como um sistema futuro.
- **Nenhuma palavra dele, sem habilidades, sem explicação oficial.** O
  nome fica só Observer. A verdadeira motivação dele pertence ao jogador.
- **Atirar nele não faz nada:** a bala atravessa sem atingi-lo,
  danificá-lo ou interferir no comportamento dele.
- **Visual:** o mesmo sprite do Humanity Simulator
  (`assets/sprites/characters/observer.png` lá): 4 quadros de 16 × 16, um
  por direção, na escala 3 (48 × 48 na tela), um passo acima da escala 2
  da Merry, para o olho dele ser lido de relance. Flutua com o mesmo
  sobe e desce de lá, uma onda senoidal de 2 pixels nativos com
  `BOB_SPEED` 2,5 (cerca de 2,5 s por ciclo), e ignora o terreno.
  Flutua 40 px acima do seu ponto no chão, fica a 70 px dos pés da
  Merry, diminuindo a distância um pouco a cada quadro, para ficar para
  trás quando ela corre, e sempre olha para ela.
- **Desbloqueio:** terminar a última fase grava `unlocks.json`, ao lado
  do save. Ao contrário do save, ele é mantido quando o jogo termina e em
  New game. A partir daí, o Observer está em todas as fases. **Ele não
  pode ser desativado, de propósito:** nenhuma configuração ou opção o
  remove. Ele é independente; o Observer não está subordinado à
  vontade da Merry.
- **Falas no código:** a caixa fica em `src/ui/dialogue_box.py`; as falas,
  por gatilho, ficam em `src/dialogue/lines.py`, em inglês, prontas para
  receber traduções com os mesmos ids. Cada fala é (quem fala, texto,
  segundos na tela). Quais falas já foram ditas fica no save, junto com
  o jogo em andamento.
- **Ainda não está no código:** as outras tentativas da Merry de
  entendê-lo, as outras falas e as cutscenes. Elas esperam as animações
  dela e os pontos em aberto abaixo.

## Level design

**Objetivo:** o jogador pega embalo no começo da fase e corre para manter a
barra de adrenalina cheia no restante dela (pilar 3). A distribuição dos
inimigos deve sustentar o ritmo calculado na seção de adrenalina.

- **Nenhuma fase tem pontos de retorno.** Morrer recomeça a fase do início.
- **O jogo salva no início de cada fase** e no início da luta contra o
  chefe final. Ao morrer, a Merry volta com o estado do último save,
  munição incluída.
- **Toda fase termina numa saída, e a saída está sempre aberta.** Basta a
  Merry pisar nela (os pés tocarem nela); ela nunca precisa limpar a fase antes (pilar 3). A
  munição com que ela chega à saída passa para a fase seguinte, e morrer
  recomeça a fase com essa mesma munição. Código: `exit_area` em
  `src/maps/level.py`, `next_level` em `src/game.py`.
- **Tela de fim de fase:** no estilo da tela de morte, a fase escurecida
  atrás de um texto centralizado: um título, "You killed X creatures" e
  as teclas (Enter continua, Esc vai ao menu). Só o total, nunca "X de Y", para ninguém voltar para caçar as
  últimas criaturas (pilar 3). Uma barra branca no rodapé conta 5 s
  (`LEVEL_END_COUNTDOWN`) e começa a próxima fase quando acaba; nada a
  pausa. Depois da última fase, o título é "TO BE CONTINUED", não há
  contagem e R começa um jogo novo. O save só muda quando a próxima fase
  começa, então ir ao menu daqui continua a fase que acabou de terminar.
  Código: `src/ui/level_end.py`.
- **Tela de morte:** o mesmo estilo, com "LOVE WINS" e as teclas (R tenta
  de novo, Esc vai ao menu), e sem contagem: o jogo espera o jogador. É o
  único momento em que o jogo para de verdade, e esse é o preço de
  morrer.
- **Arquivo de save:** um arquivo só, `save.json`, na pasta de dados do
  usuário (`%APPDATA%\Merry` no Windows, `~/Library/Application
  Support/Merry` no macOS, `~/.local/share/merry` no Linux), nunca na
  pasta do jogo. Guarda a fase, a munição da Merry no começo dela e
  quais falas já foram ditas, e é gravado toda vez que uma fase começa
  ou uma fala é dita; New game o substitui. A opção Continue do menu carrega
  o save; não há escolha de fases. Terminar a última fase apaga o
  save. Um arquivo ausente, estragado ou de outra versão conta como sem
  save e começa um jogo novo. Código: `src/utils/save.py`.
- **Menu:** fundo preto, com o título e as opções à esquerda. A opção
  selecionada fica branca, como o título; as outras ficam com opacidade
  menor. Título e opções formam um bloco centralizado na vertical, a 80 px
  da borda esquerda. Continue (só quando existe save), New game,
  Settings e Quit.
  Setas ou W/S e Enter, ou o mouse. New game sobrescreve o save sem
  perguntar. Esc durante uma fase pausa a fase (veja Pausa); nas
  telas de fim de fase e de morte, volta ao menu.
  O espaço vazio à direita fica para uma imagem da Merry, planejada para
  o futuro;
  nenhum sprite do jogo aparece no menu, então o Observer nunca é
  mostrado lá. No dia 25 de dezembro, pelo relógio do computador do
  jogador, o título vira "Merry Christmas" (`CHRISTMAS_TITLE`); nada mais
  muda, e o título da janela continua "Merry". Código: `src/ui/menu.py`.
- **Pausa:** Esc durante uma fase congela a fase onde ela está e abre o
  menu de pausa por cima, diferente do principal: a fase aparece através
  de um fundo translúcido, como na tela de fim de fase, e o texto é
  centralizado. Resume (Continuar, ou Esc de novo), Settings e Main menu
  (Menu principal). Continuar volta ao mesmo momento, com a mesma vida,
  munição, criaturas e barra: todo cronômetro da fase lê o relógio do
  jogo (`src/utils/clock.py`), que para durante a pausa, então a adrenalina
  não cai e nenhum intervalo corre. A música fica como a fase deixou.
  Menu principal encerra a tentativa; depois, Continue recomeça a fase,
  já que o save guarda o começo dela. A pausa é o jogador saindo do
  jogo, não a Merry parando, então não vai contra o pilar 3.
- **Configurações:** uma página do menu, no mesmo estilo, mas
  centralizada, já que não tem imagem ao lado. Parte das configurações
  do Humanity Simulator: Screen (janela ou tela cheia), Window size
  (800 × 600, 1200 × 900 ou 1600 × 1200, só os tamanhos que cabem na
  tela do jogador, escondido na tela cheia), Volume (de 0 a 100%, de 10
  em 10, tocando um tiro para o jogador ouvir) e Language (idioma). As setas para os lados
  (ou A/D) mudam o valor e param nas pontas; Enter ou um clique avança e
  recomeça depois do último. Esc ou Back volta ao menu de onde veio,
  principal ou de pausa; vindo da pausa, mantém o fundo translúcido. O mundo é
  desenhado com 600 de altura e ampliado, então a pixel art continua
  pixel art; a interface é desenhada na resolução real da tela, então o
  texto fica nítido em qualquer tamanho. Todo texto usa a DejaVu Sans
  Bold, que vai junto com o jogo em `assets/fonts/`, com a própria
  licença livre, para ficar igual em todo computador. A janela é 4:3 e mostra os mesmos
  800 × 600 da fase em todo tamanho. A tela cheia usa a resolução da
  própria tela, sem faixas: numa tela mais larga, a visão mantém a
  altura e se alarga (cerca de 1067 de largura em 16:9), então mostra
  mais da fase dos lados, nunca menos. Há um só volume, para os efeitos
  e a música. Fica em
  `settings.json`, ao lado do save, e nunca é apagado.
- **Idiomas:** inglês, português e espanhol, cada um listado no próprio
  idioma. A primeira vez que o jogo abre, usa o idioma do computador, se
  o jogo o tiver, e inglês se não. Todo texto é escrito em inglês no
  código e traduzido por um catálogo por idioma em `locales/`
  (`src/utils/i18n.py`, a partir do do Humanity Simulator); um texto que
  falta no catálogo continua em inglês. As falas da Merry são traduzidas
  na hora em que ela as diz, e "LOVE WINS" também ("O AMOR VENCEU", "EL
  AMOR VENCIÓ"). O nome do jogo, o título de Natal e o nome da Merry
  continuam em inglês em todos os idiomas. Os dois
  catálogos são um par traduzido, então o CI falha se só um mudar.
- **Portões (planejado, aguardando a pixel art):** um portão marca cada
  saída e cada entrada. As saídas ficam abertas; a entrada se fecha atrás
  da Merry, mostrando que não tem volta. A exceção é a entrada da arena do
  chefe: ela fica aberta, para o jogador poder voltar e buscar munição, e
  só se fecha quando a luta começa. Enquanto a arte não existe, a saída é
  desenhada como um retângulo amarelo e não há portão de entrada.

- O **nível 1** (`src/maps/level_01.py`) é uma **arena de teste**: com 3
  borboletas e 1 anjo, a barra não passa de cerca de 25.
- O **nível 2** (`src/maps/level_02.py`) é a primeira **fase de embalo**, e é
  nela que o jogo começa (`START_LEVEL` em `src/settings.py`):
  1. Uma sala inicial com 10 borboletas enche a barra.
  2. Corredores com grupos pequenos a mantêm, com uma luta a cada poucas
     centenas de pixels.
  3. Uma praça e uma arena final, cada uma com um anjo e borboletas, e
     pilares para se proteger.
  - No total: 39 borboletas, 2 anjos e 10 caixas de munição (60 balas,
    mais as 12 com que a Merry começa).
  - **Corrida simulada:** a barra passa de 80 em cerca de 4 s e fica acima
    de 80 até o fim; a fase leva cerca de 35 s. O jogador simulado não
    desvia, então o dano foi ignorado. A dificuldade real, principalmente
    perto dos anjos, ainda precisa ser testada jogando.

## Som

- **Feito em código.** Todo som é sintetizado quando o jogo abre
  (`src/audio/`), com as mesmas ondas e o mesmo ruído dos sons do Humanity
  Simulator.
- **Música:** uma música de circo que deu errado
  (`src/audio/music.py`). Um calíope toca uma melodia cromática sobre um
  baixo "oom-pah" (o baixo nos tempos, alternando tônica e quinta, o
  acorde nos contratempos), em ré menor a 172 batidas por minuto,
  enquanto uma batida breakbeat frenética tropeça por baixo: bumbos a
  mais, caixas fantasmas, rufos, gaguejos que aceleram e varreduras
  filtradas, postos ao acaso. O loop são duas versões de 8 compassos,
  cerca de 22 s, com a mesma melodia e baterias diferentes, para o caos
  não se repetir exatamente. Ela termina levando de volta ao começo: o
  último compasso vai para A7, a melodia sobe cromaticamente até a
  primeira nota, e o que ainda soa no fim continua no começo, então o
  loop não tem emenda. Ela é feita à parte enquanto o menu abre e toca
  em loop o jogo todo, a 45% do volume dos efeitos.
- **Na fase, a música é tão alta quanto a adrenalina da Merry.** No
  menu e nas configurações ela toca cheia. Na fase, a barra vazia é
  silêncio, e só os tiros são ouvidos, o que dá peso a eles; a barra
  cheia é a música cheia. O volume segue a barra, sem saltos: cada
  morte o faz crescer em uma fração de segundo, e ele baixa junto com a
  barra. Ela some quando a Merry morre e na tela de fim de fase.
- **O tiro é o som mais forte do jogo.** Ele é feito como um tiro de
  verdade soa: o clique do cão, o estalo do ar, o estampido da boca do
  cano (ruído em todas as frequências, que some em centésimos de
  segundo), um corpo grave e abafado, alguns ecos nas paredes e uma
  cauda longa e escura, e depois saturado, para bater o mais forte
  possível sem estourar. Nenhum tom desliza nele: um tom que desliza
  soa como laser.
- **Nenhum som se repete exatamente.** Cada um tem 4 versões, cada uma
  com o próprio ruído e um tom um pouco diferente (até 4% no tiro, para
  continuar sendo a mesma arma; até 8% na voz da Merry), e cada vez que
  toca sai até 10% mais baixo, ao acaso. A mesma versão nunca toca duas
  vezes seguidas.
- **Os outros ficam bem abaixo dele:** o clique sem bala, o tambor
  abrindo e fechando na recarga, as balas recolhidas, a bala acertando
  uma criatura ou uma espada bloqueando, uma criatura morrendo, a Merry
  sendo ferida e morrendo.
- **A dor da Merry não é suavizada.** Ser ferida é um golpe na carne, um
  respingo e um gemido abafado; morrer é um golpe mais pesado, um grito
  cortado, sangue caindo no chão, um último fôlego gorgolejante e o corpo
  caindo. O mundo da Merry é escancaradamente brutal, e os sons dela
  dizem isso. O dano contínuo de um raio não tem som, para
  não tocar a cada quadro.
- **Ainda não está no código:** os sons dos próprios inimigos (asas, o
  raio dos anjos).

## A confirmar

Coisas mencionadas, mas ainda não definidas ou lembradas:

- **Defesa do olho (forma 2):** em projeto. O tiro único que mata é
  intencional; a defesa é o que vai dificultar acertá-lo.
- **Conjunto de ataques de Afrodite:** os ataques em si, seus sinais e
  tempos, e qual deles causa o golpe de 200.
- **Se a luta contra Afrodite tem fases de conjunto de ataques.**
- **Retorno visual da adrenalina** além da barra no HUD.
- **Observer:** como aparece que ela se acostumou (ideia: as
  tentativas ficam mais raras até ela só parar ao lado dele); as outras
  falas da Merry e o gatilho de cada uma.

## Registro de decisões

Mais recentes por último. O commit indica onde a decisão foi implementada.
Uma linha adicionada junto com a mudança mostra "—": o commit que adiciona
a linha é o que a implementa (`git log -S` com o texto da linha o encontra).

| Decisão | Motivo | Commit |
|---|---|---|
| Anjo forma 1 cai com 3 tiros; forma 2 morre com um tiro no olho; raio causa dano por segundo | Progressão planejada para o anjo | `686ef75` |
| Jogo baseado em tempo (`dt`), não em frames | Mesma velocidade em qualquer FPS | `686ef75` |
| Forma 2 usa os sprites do olho e da esfera | Substituir os placeholders desenhados em código | `686ef75` |
| Anjo mantém distância; forma 1 ganha a estocada; mira da forma 2 travada na carga e raio com atraso | Ataques que podem acertar, mas não garantem o acerto | `686ef75` |
| Giro do raio reduzido de 40°/s para 25°/s | A 40°/s o raio alcançava a Merry mesmo correndo | `686ef75` |
| Raio começa na distância da Merry e a ponta a segue com atraso | Recuar também é uma forma de escapar | `686ef75` |
| Raio é a esfera de carga esticada, com a largura da íris | Carga e raio como uma coisa só | `686ef75` |
| Personagem renomeada de Harlequin para Merry | Nome da protagonista | `686ef75` |
| Adrenalina com efeito contínuo, sem faixas de 20 pontos; acelera a recarga | Uma morte já deve ser sentida | `0e9b9eb` |
| Adrenalina não aumenta o dano | A magnum já é letal (pilar 2) | `a656aed` |
| Raio só causa dano na ponta, num raio igual à altura da Merry | O anjo voa; o raio desce inclinado e só toca o chão na ponta | `68cd216` |
| Chefe final: o Cupido cai com três tiros e Afrodite sai do corpo dele | Contraste entre inocência e luxúria; o amor como o verdadeiro inimigo | não implementado |
| Cena do Cupido semiautomática: dois tiros automáticos, um terceiro obrigatório, depois a instrução continua e cada aperto atira | O jogador puxa o gatilho sem controlar o desfecho | não implementado |
| Afrodite: gigante, barra de vida, vulnerável em todos os pontos, ataques físicos com sinal, golpe de 200 | Um teste de domínio: decorar os ataques e atacar nas brechas | não implementado |
| Adrenalina travada em 100% na luta contra o chefe final | Sem criaturas para mantê-la; a barra cheia ajuda a desviar e punir | não implementado |
| A forma de Afrodite nunca muda; fases, se houver, só mudam o conjunto de ataques; o corpo mantém as marcas de dano | Manter a luta sobre aprender ataques, não sobre transformações | não implementado |
| Arena do chefe final fechada, como um templo, e a câmera mostra tudo | Um chefe gigante precisa do espaço inteiro visível para os sinais serem lidos | não implementado |
| De perto o anjo é fraco, porque o raio só acerta na ponta | Explica por que as duas formas mantêm distância | `68cd216` |
| Inimigos dormem até a Merry chegar a 500 px ou atirar neles | Numa fase longa, todas as criaturas a perseguiriam desde o início | `25f39e9` |
| Nível 2: uma sala inicial que enche a barra, depois corredores com grupos pequenos, uma praça e uma arena final | Pegar embalo no começo e correr para mantê-lo (pilar 3) | `25f39e9` |
| Afrodite tem 2500 de vida; morrer recomeça a luta; sem munição na arena, a fase anterior é cheia de munição | Uma luta longa que exige domínio; se preparar faz parte do desafio | não implementado |
| Nenhuma fase tem pontos de retorno; saves no início de cada fase e da luta contra o chefe restauram o estado da Merry, munição incluída; o jogador só pode voltar para a fase anterior ao chefe, desde o início | Fases rápidas e letais terminam numa luta de domínio; uma tentativa fracassada nunca deixa a próxima sem munição | não implementado |
| Toda fase termina numa saída sempre aberta; a munição que a Merry tem ali passa adiante e volta quando ela morre | Sair nunca exige parar para limpar a fase (pilar 3); uma tentativa fracassada nunca custa munição | `7a64f75` |
| Tela de fim de fase no estilo da tela de morte, com o total de mortes; uma contagem de 5 s, que nada pausa, começa a próxima fase | Uma pausa para ver o que a Merry fez sem quebrar o embalo; sem "X de Y", para a saída nunca virar limpar a fase | `2784207` |
| Um arquivo de save só, na pasta de dados do usuário, gravado no começo de cada fase; o jogo continua de onde o jogador parou, sem escolha de fases | Simples de manter e de entender; um arquivo estragado só custa o save, nunca trava o jogo | `6b63179` |
| Portões marcam saídas e entradas; a entrada se fecha atrás da Merry, exceto na arena do chefe, que se fecha quando a luta começa | Mostrar que não tem volta, mas ainda permitir voltar para buscar munição antes do chefe | não implementado |
| Depois de zerar, o Observer do Humanity Simulator acompanha a Merry, sem vantagem mecânica, sem diálogo e sem explicação | O único ser que acompanha a Merry sem razão aparente; a motivação dele pertence ao jogador | `52be852` |
| A bala atravessa o Observer sem atingi-lo, danificá-lo ou interferir no comportamento dele | A mesma falta de resposta a tudo o que a Merry tenta, violência incluída | `52be852` |
| O Observer usa o sprite e o sobe e desce do Humanity Simulator | Reconhecível para quem jogou o outro jogo, sem explicar sua origem | `52be852` |
| O Observer nunca faz a Merry parar; ela fala com ele, com legendas, nas primeiras fases em que ele aparece; o jogador pode parar por curiosidade, pagando com adrenalina | A curiosidade é do jogador, nunca obrigatória; o jogo só deixa a pausa custar alguma coisa | não implementado |
| O espaço vazio do menu fica para uma arte futura; nenhum sprite do jogo aparece no menu | Deixa lugar para a arte e mantém o Observer uma surpresa para quem não zerou | não implementado |
| No dia 25 de dezembro o título do menu vira "Merry Christmas", sem mudar mais nada | Uma piada que o nome já pede; irônica perto do tom do jogo, e só por um dia para continuar sendo surpresa | `e66b245` |
| Cada fala da Merry para o Observer tem um gatilho próprio e acontece uma vez por jogo, numa caixa que mostra quem fala, cabe pelo menos duas linhas e nunca pausa o jogo; a primeira vem do tiro nele: "..." e depois "What are you?" | A primeira coisa que ela tenta é o que sempre faz; só quando a bala atravessa é que ela fala | `f96431f` |
| Os sons são sintetizados em código e não há música; o tiro é o som mais forte, em camadas e saturado | A mesma abordagem do Humanity Simulator; o silêncio dá peso à magnum | `9858002` |
| O menu ganha uma página de configurações, centralizada, partindo das do Humanity Simulator: tela, tamanho da janela e um só volume; o jogo é desenhado em 800 × 600 e ampliado | As mesmas configurações que quem jogou o outro jogo conhece, menos a música, que este jogo não tem; o menu principal continua à esquerda por causa da imagem da Merry | `61e0ca4` |
| O jogo está em inglês, português e espanhol, escolhidos nas configurações e, na primeira vez, tirados do computador; o nome e o título de Natal continuam em inglês, "LOVE WINS" é traduzido | Os idiomas que o Humanity Simulator já tem; o nome e o título de Natal funcionam como nomes, enquanto "LOVE WINS" é uma frase que o jogador precisa ler | `d95c10a` |
| Todo som tem 4 versões com ruído e tom próprios, nunca a mesma duas vezes seguidas | Um tiro ouvido dezenas de vezes por fase não pode soar como um loop | `5370163` |
| Uma fala só conta como dita depois que a caixa a mostra por inteiro | O jogador precisa tê-la visto; uma interrompida pela morte volta | `7c31dcc` |
| A tela cheia preenche a tela: a visão mantém a altura e se alarga em telas mais largas; o texto é desenhado na resolução real da tela | As faixas desperdiçavam a tela e o texto ampliado ficava pixelado; alargar mostra mais, em vez de cortar ou esticar a pixel art | `882b0fb` |
| O Observer responde "..." logo depois de "What are you?"; na caixa ele é sempre "???", por enquanto | O silêncio dele vira resposta; "???" diz que algo respondeu sem dizer o quê | `bd9ecea` |
| Todo texto usa a DejaVu Sans Bold, que vai junto com o jogo | A fonte do pygame parecia pixelada mesmo na resolução da tela; a DejaVu continua limpa em tamanhos pequenos, como no HUD | `e62f3f2` |
| O Observer não pode ser desativado; nenhuma configuração o remove | Ele é independente: o Observer não está subordinado à vontade da Merry | `da3c61a` |
| O jogo tem música: um circo sobre uma batida frenética e caótica, cheia no menu | Ela marca o tom antes do primeiro tiro | `53713bb` |
| Na fase, a música é tão alta quanto a adrenalina da Merry | Calma, a Merry só ouve os tiros, o que mantém o peso deles; uma matança faz o espetáculo crescer | `53713bb` |
| A música conta como arte: `src/audio/music.py` tem todos os direitos reservados, fora da MIT | A melodia, os acordes e o arranjo são uma composição, mesmo escritos em código; o sintetizador continua MIT | `39b741e` |
| Cada morte numa sequência (até 1,5 s depois da última) dá 25% a mais de adrenalina, até o dobro | Premia ir direto para a próxima morte, sem parar para decidir | `e1e3d58` |
| Recarregar nunca é uma aposta: sem recarga ativa nem tempo certo | A Merry mata para não precisar pensar no que sente; parar deve ser vazio, não mais uma tarefa | `e1e3d58` |
| A visão não se abre com a adrenalina | Testada, ficou pior | `e1e3d58` |
| O bônus da sequência é o contador na tela: "x3" dá 30% a mais de adrenalina, até o dobro no "x10" | O número na tela diz exatamente o que a morte dá | `2d9c5ad` |
| Esc pausa a fase, com um menu próprio, translúcido e centralizado, e Continuar volta ao mesmo momento | Sair de uma fase não deve jogar a tentativa fora; a pausa é o jogador saindo do jogo, não a Merry parando | `ec7f88f` |
| A sequência cai como a barra: 1 s, depois um a cada 0,5 s; a próxima morte continua do que sobrou | Ela desacelera como a barra em vez de sumir, no mesmo ritmo | — |
| Uma espada caída só fere os pés da Merry na lâmina | É pisar na lâmina que corta; passar pelo cabo ou por cima não deve; os pés são os mesmos do cenário | — |
| Chegar à saída usa os mesmos pés do cenário e das espadas caídas | Uma definição só dos pés da Merry para tudo em que ela pisa | — |
| Cada release publicada recebe o jogo gerado para Windows, macOS e Linux, um executável único compactado para cada | Baixar e jogar, sem instalar o Python | `9b549f0` |
| pygame-ce 2.5.9 e ruff fixados com seus hashes | Os mesmos pacotes em toda máquina, a salvo de um trocado no caminho | `3bbd7e6` |
| O código é formatado pelo ruff, e toda classe e função pública diz o que faz | Uma máquina cuida do estilo, para a revisão não precisar | `811b246` |
| O jogo avança por um passo fixo de 1/60 s, ainda em segundos; um quadro recupera no máximo 0,05 s | Os mesmos passos dão o mesmo jogo em qualquer computador. Os tempos de espera, a adrenalina e os tempos do anjo ainda leem o relógio | `9148865` |
| O CI roda os testes e o ruff a cada mudança, com as actions fixadas por commit | Seguindo o [conventions](https://github.com/felipe-coletti/conventions); por enquanto só há testes do laço | `4c1c84d` |
| O código fica em `src/`, e o jogo acha seus arquivos a partir de uma raiz, `src/resources.py`, também dentro de um executável gerado | A organização do modelo de jogo das convenções; `main.py`, os testes e os scripts ficam no topo | `a9d1099` |
| As mortes são secas: sem tremor de tela, pausa no acerto nem corpos voando | O ponto de realidade na visão distorcida da Merry: tudo pode ser morto, até no paraíso; a recompensa é o que a morte faz com ela, não a morte | — |
| A contagem só vale entre fases; depois de uma morte, o jogo espera o jogador | Parar é o preço de morrer; uma contagem faria a morte virar só mais uma transição | — |
| A sequência cai um por um, cada número durando 1 s | Uma queda constante e fácil de ler, um número por segundo | — |

## Traduções

Este documento existe em inglês (`README.md`) e em português
(`README.pt-BR.md`). Os pares de arquivos traduzidos ficam listados em
`scripts/translation_pairs.txt`, e o workflow `Translations` do GitHub
Actions falha quando um push ou pull request muda só um lado de um par.

Para uma mudança que de fato não precisa de tradução (um erro de digitação
em um idioma só), inclua `[skip translation]` no título (primeira linha) de
algum commit do push ou do pull request.
