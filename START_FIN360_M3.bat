@echo off
setlocal
cd /d "%~dp0"
python --version || goto failed
python pipeline.py || goto failed
python -m unittest discover -s tests -v || goto failed
python run_sql.py > output\sql_results.txt || goto failed
python verify_workbook.py || goto failed
pushd legacy\stage3
python -m unittest discover -s tests -v
if errorlevel 1 (popd & goto failed)
pushd legacy\stage2
python -m unittest discover -s tests -v
if errorlevel 1 (popd & popd & goto failed)
pushd legacy\stage1
python -m unittest discover -s tests -v
if errorlevel 1 (popd & popd & popd & goto failed)
popd
popd
popd
echo FIN360 Module 3 research pipeline and tests passed.
start "" "%~dp0output\dashboard.html"
exit /b 0
:failed
echo FIN360 stopped at a failed command. Review the error above. No existing modules were modified.
exit /b 1
