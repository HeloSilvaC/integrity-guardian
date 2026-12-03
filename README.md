# Guardião de Integridade

Trabalho 2 de Sistemas Operacionais (BCC5002), UTFPR - Campus Campo Mourão.

Integrantes: Heloísa da Silva Contrera e Paola Miyuki Ukuma Precinotto.

## Requisitos

- Linux
- Python 3
- Bash

## Uso

```bash
chmod +x guardiao guardiao.sh

# Cadastra os arquivos de um diretório
./guardiao cadastrar <diretorio>

# Verifica o diretório cadastrado
./guardiao verificar <diretorio>

# Também é possível usar o script
./guardiao.sh cadastrar <diretorio>
./guardiao.sh <diretorio>
```

O cadastro calcula o SHA-256 de cada arquivo e salva os caminhos relativos e
os hashes em `.guardiao/referencia.json`. A referência fica na pasta do
projeto. Para substituí-la, use `--forcar` no comando `cadastrar`.

O relatório mostra arquivos modificados, novos, removidos e inacessíveis. As
execuções são registradas em `.guardiao/guardiao.log`.

## Códigos de saída

- `0`: execução concluída sem alterações;
- `1`: alterações detectadas;
- `2`: erro ou verificação incompleta sem outras alterações.

## Teste

Faça uma cópia dos arquivos de teste e use a mesma pasta em todos os comandos:

```bash
cp -r testes/arquivos /tmp/guardiao-teste
./guardiao.sh cadastrar /tmp/guardiao-teste --forcar
./guardiao.sh /tmp/guardiao-teste

echo "alteração" >> /tmp/guardiao-teste/documentos/notas.txt
touch /tmp/guardiao-teste/novo.txt
rm /tmp/guardiao-teste/vazio.txt
./guardiao.sh /tmp/guardiao-teste

# Testa um erro
./guardiao.sh /tmp/pasta-inexistente
```

O hash detecta mudanças no conteúdo dos arquivos. Como a referência é salva
localmente, ela também pode ser alterada; o programa não garante a proteção
da referência.
