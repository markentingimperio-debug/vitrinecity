@echo off
REM Vitrine City — atualizacao das paginas de Loterias (Agendador de Tarefas).
REM Roda o runner em Python da mesma pasta; o log fica em execucao-pc.log.
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 rodar_no_pc.py
) else (
  python rodar_no_pc.py
)
exit /b %errorlevel%
