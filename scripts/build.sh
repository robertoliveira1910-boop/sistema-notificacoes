#!/usr/bin/env bash
# Compila, testa e executa o projeto (Linux/macOS/Git Bash). Requer JDK 17+.
set -euo pipefail
cd "$(dirname "$0")/.."

rm -rf out && mkdir -p out/main out/test

echo ">> Compilando código-fonte..."
javac --release 17 -encoding UTF-8 -sourcepath src/main/java -d out/main \
  src/main/java/br/unicatolica/notificacoes/Main.java

echo ">> Compilando testes..."
javac --release 17 -encoding UTF-8 -cp out/main -d out/test \
  src/test/java/br/unicatolica/notificacoes/NotificationSystemTest.java

echo ">> Executando testes..."
java -cp out/main:out/test br.unicatolica.notificacoes.NotificationSystemTest

echo ">> Executando a demonstração..."
java -cp out/main br.unicatolica.notificacoes.Main
