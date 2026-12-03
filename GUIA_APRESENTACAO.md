# Guia de estudo e apresentacao

Este guia descreve o funcionamento atual do Guardiao, os arquivos do projeto e
uma forma de demonstrar os requisitos do Trabalho 2. A ideia e entender o fluxo
do programa e explicar com as proprias palavras, nao decorar termos sem saber o
que significam.

## 1. O que o programa faz

O Guardiao cadastra uma referencia dos arquivos de um diretorio e depois
compara o conteudo atual com essa referencia usando SHA-256. A comparacao
identifica arquivos modificados, novos e removidos. O programa mostra um
relatorio, registra a execucao em um log e devolve um codigo de saida para o
Shell Script.

O programa nao impede que arquivos sejam modificados. Ele detecta diferencas
quando uma verificacao e executada. A referencia fica em um JSON local; o
projeto nao garante que esse JSON esteja protegido contra adulteracao.

## 2. Arquivos do projeto

### `guardiao`

Programa principal em Python. Le argumentos, controla cadastro e verificacao,
chama os modulos de `src/`, imprime erros e registra o resultado.

Constantes principais:

- `PASTA_PROJETO`: diretorio onde esta o proprio programa.
- `PASTA_GUARDIAO`: diretorio `.guardiao/`, usado para os dados gerados.
- `ARQUIVO_REFERENCIA`: caminho de `.guardiao/referencia.json`.
- `ARQUIVO_LOG`: caminho de `.guardiao/guardiao.log`.
- `USO`: instrucoes exibidas quando os argumentos estao incorretos.

Funcoes:

- `erro(mensagem)`: imprime a mensagem em `stderr` e devolve o codigo de erro
  e o texto que sera escrito no log.
- `caminho_relativo(caminho, diretorio)`: transforma o caminho de um arquivo
  em caminho relativo ao diretorio monitorado. Padroniza o separador como `/`
  para guardar os caminhos no JSON.
- `esta_dentro_de(caminho, pasta)`: verifica se um caminho relativo pertence a
  uma pasta que nao pode ser aberta. Isso evita classificar arquivos dessa
  pasta como removidos quando nao foi possivel verifica-los.
- `calcular_hashes(diretorio)`: chama a varredura, calcula o hash de cada
  arquivo acessivel e devolve os hashes, os arquivos inacessiveis e as pastas
  com erro.
- `cadastrar(diretorio, forcar)`: impede sobrescrever uma referencia existente
  sem `--forcar`; verifica se todos os arquivos puderam ser lidos; monta e
  grava o JSON.
- `verificar(diretorio)`: carrega a referencia, confirma que ela pertence ao
  diretorio informado, calcula os hashes atuais, compara os resultados, trata
  itens inacessiveis, mostra o relatorio e escolhe o codigo de saida.
- `main()`: interpreta os argumentos, confere o comando e o diretorio, chama
  `cadastrar` ou `verificar` e grava o resultado no log.

Ao final, o bloco `if __name__ == "__main__"` executa `main()`. Se ocorrer uma
falha inesperada, mostra o erro, tenta registra-la no log e encerra com codigo
`2`.

Variaveis importantes durante a verificacao:

- `referencia`: dados de arquivos lidos do JSON.
- `hashes_referencia`: caminho relativo associado ao hash cadastrado.
- `atual`: caminho relativo associado ao hash calculado agora.
- `modificados`, `novos` e `removidos`: listas devolvidas pela comparacao.
- `inacessiveis`: arquivos ou pastas que nao puderam ser verificados.
- `total_analisados`: quantidade de arquivos acessiveis e arquivos
  inacessiveis contabilizados; a propria pasta inacessivel e exibida como
  pasta, nao como arquivo.

### `guardiao.sh`

Script Bash de interoperabilidade. Aceita:

- `./guardiao.sh DIRETORIO`: verifica o diretorio.
- `./guardiao.sh verificar DIRETORIO`: tambem verifica.
- `./guardiao.sh cadastrar DIRETORIO`: cadastra a referencia.
- `./guardiao.sh cadastrar DIRETORIO --forcar`: substitui a referencia.

A funcao `uso()` imprime os formatos aceitos. O script guarda o comando e o
diretorio, repassa opcoes adicionais ao programa Python, salva o codigo de
saida em `resultado` e usa `case` para apresentar uma mensagem. No final,
devolve o resultado da aplicacao; se for um erro, devolve `2`.

### `src/varredura.py`

- `PASTA_IGNORADA`: nome `.guardiao`, que nao deve ser incluido na varredura.
- `listar_arquivos(diretorio)`: usa `os.walk` para percorrer subpastas.
  Devolve uma lista de arquivos e uma lista de pastas que nao puderam ser
  abertas. A funcao interna `guardar_erro(erro)` e chamada pelo `os.walk`
  nesses casos e guarda o caminho para que ele nao seja confundido com uma
  remocao.
- `main()`: permite executar este modulo sozinho para listar os arquivos de
  um diretorio; nao e o fluxo principal do Guardiao.

### `src/hashing.py`

- `TAMANHO_BLOCO`: quantidade de bytes lida por vez (4096).
- `calcular_hash(caminho)`: abre o arquivo em modo binario, atualiza um objeto
  SHA-256 bloco a bloco e devolve o resultado hexadecimal. Ler em blocos evita
  carregar o arquivo inteiro na memoria.
- O bloco `if __name__ == "__main__"` permite calcular e imprimir o hash de um
  arquivo diretamente, fora do fluxo principal.

### `src/referencia.py`

- `salvar_referencia(dados, arquivo)`: cria a pasta pai se necessario e grava
  os dados em JSON com acentos preservados. Se o arquivo ja existe, ajusta a
  permissao para permitir sobrescrita.
- `carregar_referencia(arquivo)`: abre o JSON e devolve os dados convertidos
  para estruturas Python.

O JSON guarda o caminho absoluto do diretorio monitorado e, dentro de
`arquivos`, o caminho relativo, o nome e o hash de cada arquivo.

### `src/comparacao.py`

- `comparar(referencia, atual)`: recebe dois dicionarios de caminho e hash.
  Percorre os arquivos atuais para encontrar novos e modificados; depois
  percorre a referencia para encontrar removidos. Devolve as tres listas.

### `src/relatorio.py`

- `mostrar_lista(titulo, simbolo, arquivos)`: imprime uma lista somente quando
  ela tem itens. Usa `~` para modificados, `+` para novos, `-` para removidos
  e `!` para inacessiveis.
- `mostrar_relatorio(analisados, modificados, novos, removidos,
  inacessiveis)`: imprime as quantidades e as listas; informa se houve
  alteracoes, verificacao incompleta ou nenhuma alteracao.

### `src/log.py`

- `registrar_log(arquivo_log, comando, diretorio, resultado)`: monta uma linha
  com data e hora e acrescenta ao fim do log. Se nao conseguir escrever,
  mostra um aviso.

### `src/codigos.py`

Define os codigos usados pela aplicacao e pelo Shell Script:

- `SEM_ALTERACOES = 0`
- `COM_ALTERACOES = 1`
- `ERRO = 2`

### `src/__init__.py`

Arquivo vazio. Indica que `src` pode ser importado como pacote Python.

### `testes/arquivos/`

Arquivos de exemplo usados para demonstracao. Os comandos abaixo trabalham em
uma copia temporaria, para nao modificar esses arquivos originais.

### `README.md`

Instrucoes resumidas de requisitos, uso, codigos de saida e teste manual.

## 3. Fluxo de cadastro e verificacao

### Cadastro

1. `main()` recebe `cadastrar` e o caminho do diretorio.
2. O programa confirma que o diretorio existe.
3. `calcular_hashes()` chama `listar_arquivos()` e `calcular_hash()` para cada
   arquivo.
4. Se houver arquivo ou pasta inacessivel, nao salva uma referencia
   incompleta e retorna erro.
5. Se a leitura der certo, monta o JSON e `salvar_referencia()` grava em
   `.guardiao/referencia.json`.
6. O log recebe o comando e o resultado. Cadastro concluido retorna `0`.

### Verificacao

1. `main()` recebe `verificar` e o caminho do diretorio.
2. `verificar()` carrega a referencia e confirma que ela e do mesmo diretorio.
3. O programa calcula os hashes atuais e `comparar()` classifica as
   diferencas.
4. Arquivos que nao puderam ser lidos nao sao tratados automaticamente como
   removidos. Se uma pasta nao pode ser aberta, os arquivos conhecidos dentro
   dela tambem nao sao marcados como removidos.
5. `mostrar_relatorio()` imprime o resultado e o log registra a verificacao.

## 4. Cenarios e codigos de saida

- `0`: cadastro concluido ou verificacao sem alteracoes.
- `1`: verificacao concluiu e detectou arquivo modificado, novo ou removido.
- `2`: erro ou verificacao incompleta sem outras alteracoes detectadas.

Se uma verificacao encontra alteracoes e tambem itens inacessiveis, o resultado
e `1`, pois alteracoes foram confirmadas. Se so existem itens inacessiveis, o
resultado e `2`, pois a verificacao nao foi completa.

## 5. Preparar e executar a demonstracao

Execute os comandos dentro da pasta do projeto, em Linux ou WSL. E necessario
ter Python 3 e Bash. Primeiro, torne os executaveis:

```bash
chmod +x guardiao guardiao.sh
```

Crie uma pasta temporaria e copie os arquivos de exemplo. Use sempre o mesmo
caminho `DEMO` ate o fim da apresentacao:

```bash
DEMO=$(mktemp -d)/arquivos
mkdir -p "$DEMO"
cp -r testes/arquivos/. "$DEMO/"
```

### Parte 1: cadastro e verificacao sem alteracoes

```bash
./guardiao.sh cadastrar "$DEMO" --forcar
echo "codigo=$?"

./guardiao.sh "$DEMO"
echo "codigo=$?"
```

Esperado: cadastro com codigo `0`; verificacao sem alteracoes com codigo `0`.

### Parte 2: modificacao, inclusao e remocao

```bash
echo "linha nova" >> "$DEMO/documentos/notas.txt"
touch "$DEMO/novo.txt"
rm "$DEMO/vazio.txt"

./guardiao.sh "$DEMO"
echo "codigo=$?"
```

Esperado: o relatorio identifica `documentos/notas.txt` como modificado,
`novo.txt` como novo e `vazio.txt` como removido. Codigo `1`.

### Parte 3: erro

```bash
./guardiao.sh "$DEMO/nao-existe"
echo "codigo=$?"
```

Esperado: mensagem de diretorio inexistente e codigo `2`.

### Parte 4: log

```bash
cat .guardiao/guardiao.log
```

Esperado: linhas com data, comando, diretorio e resultado das operacoes.

Para repetir a demonstracao, crie outro `DEMO` ou volte a cadastrar a mesma
pasta com `--forcar`. O programa grava a referencia e o log dentro da pasta do
projeto, mas a pasta monitorada pode ser a copia temporaria.

## 6. Validacoes executadas

No desenvolvimento, foram executados:

- `python3 -m py_compile guardiao src/*.py`: verificacao de sintaxe Python;
- `bash -n guardiao.sh`: verificacao de sintaxe Bash;
- teste ponta a ponta numa copia temporaria: cadastro (`0`), verificacao sem
  mudancas (`0`), deteccao de modificacao/inclusao/remocao (`1`) e diretorio
  inexistente (`2`).

## 7. Roteiro oral sugerido para duas pessoas

**Integrante 1 — objetivo, cadastro e hash**

> Nosso programa monitora a integridade de arquivos em um diretorio. No
> cadastro, ele percorre os arquivos, calcula SHA-256 e guarda os caminhos
> relativos, nomes e hashes em um JSON. O calculo le o arquivo em blocos de
> 4096 bytes.

Executar o cadastro e apontar para `.guardiao/referencia.json`.

**Integrante 2 — verificacao, relatorio e Shell Script**

> Na verificacao, o programa calcula os hashes atuais e compara com os
> cadastrados. Assim identifica arquivos modificados, novos e removidos. O
> script Bash chama o programa, interpreta o codigo de saida e mostra uma
> mensagem adequada.

Fazer uma verificacao sem mudancas; depois alterar, criar e remover os tres
arquivos e executar a verificacao novamente.

**Juntos — erro, log e limitacao**

> Tambem tratamos diretorio inexistente e arquivos ou pastas inacessiveis. As
> execucoes vao para o log. A referencia fica local em JSON; o sistema detecta
> mudancas nos arquivos comparados, mas nao garante que a propria referencia
> esteja protegida contra adulteracao.

Executar o caso de diretorio inexistente e mostrar o log.

## 8. Perguntas que podem surgir

**Por que usar SHA-256?**  
Ele gera um resumo do conteudo. Se o conteudo muda, o hash calculado tende a
mudar, permitindo comparar com a referencia.

**Por que salvar o caminho relativo?**  
Para localizar arquivos dentro da pasta monitorada e distinguir arquivos com
o mesmo nome em subpastas diferentes.

**O que acontece se um arquivo nao puder ser lido?**  
Ele e listado como inacessivel. O programa evita dizer que foi removido quando
nao conseguiu confirmar sua existencia lendo ou acessando sua pasta.

**O programa impede alteracoes?**  
Nao. Ele detecta alteracoes quando executamos a verificacao; nao bloqueia
edicoes.

**A referencia esta protegida contra adulteracao?**  
Nao completamente. Ela fica em um JSON local e pode ser alterada. O projeto
informa essa limitacao em vez de afirmar que o hash dos arquivos protege a
referencia.

**O que significam os codigos?**  
`0` e sucesso sem alteracoes, `1` e alteracao detectada e `2` e erro ou
verificacao incompleta.
