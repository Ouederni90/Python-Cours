@echo off
REM ==========================================================================
REM lancer_veille.bat - Lance une collecte pour le Planificateur de taches.
REM
REM Creation de la tache (une seule fois, dans un terminal) :
REM   schtasks /Create /TN "VeilleCarburants" /SC DAILY /ST 07:00 /TR "C:\chemin\vers\lancer_veille.bat"
REM Test immediat :
REM   schtasks /Run /TN "VeilleCarburants"
REM ==========================================================================

REM Se placer dans le dossier de ce fichier (%~dp0), quel que soit le dossier de lancement
cd /d "%~dp0"

REM Python de l'environnement virtuel de la formation (.venv a la racine du dossier
REM de la formation, 3 niveaux au-dessus de ce fichier). ADAPTER si votre .venv est ailleurs.
set PYTHON=%~dp0..\..\..\.venv\Scripts\python.exe

REM Mot de passe MySQL passe en 2e argument (lu avec sys.argv) : ADAPTER le mot de passe.
REM Attention : il est ecrit en clair dans ce fichier -> le garder dans un dossier personnel.
"%PYTHON%" main.py collecte ADAPTER

REM Transmet le code de retour de Python (0 = OK, 1 = erreur) au Planificateur
exit /b %ERRORLEVEL%
