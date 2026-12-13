@echo off
echo --- Checking Container Statuses ---

docker ps | findstr marketstar_postgres >nul
if %errorlevel% equ 0 (
    echo [OK] PostgreSQL is running.
) else (
    echo [ERROR] PostgreSQL is not running.
    exit /b 1
)

docker ps | findstr marketstar_kafka >nul
if %errorlevel% equ 0 (
    echo [OK] Kafka is running.
) else (
    echo [ERROR] Kafka is not running.
    exit /b 1
)

docker ps | findstr marketstar_clickhouse >nul
if %errorlevel% equ 0 (
    echo [OK] ClickHouse is running.
) else (
    echo [ERROR] ClickHouse is not running.
    exit /b 1
)

echo --- All Services are Healthy ---
exit /b 0