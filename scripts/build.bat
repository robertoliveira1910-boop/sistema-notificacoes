@echo off
REM Compila, testa e executa o projeto (Windows). Requer JDK 17+.
chcp 65001 >nul
cd /d "%~dp0.."

if exist out rmdir /s /q out
mkdir out\main
mkdir out\test

echo ^>^> Compilando codigo-fonte...
javac --release 17 -encoding UTF-8 -sourcepath src\main\java -d out\main src\main\java\br\unicatolica\notificacoes\Main.java
if errorlevel 1 exit /b 1

echo ^>^> Compilando testes...
javac --release 17 -encoding UTF-8 -cp out\main -d out\test src\test\java\br\unicatolica\notificacoes\NotificationSystemTest.java
if errorlevel 1 exit /b 1

echo ^>^> Executando testes...
java -cp "out\main;out\test" br.unicatolica.notificacoes.NotificationSystemTest
if errorlevel 1 exit /b 1

echo ^>^> Executando a demonstracao...
java -cp out\main br.unicatolica.notificacoes.Main
