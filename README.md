# Solana Memecoin Analyzer & Alert Generator

Система анализа мемкоинов Solana и генерации прибыльных alert-фильтров для Fasol Trade.

## Описание

Проект автоматически:
1. Собирает данные о новых мемкоинах Solana (Pump.fun, Raydium)
2. Отслеживает жизненный цикл токенов
3. Сохраняет метрики на ранних стадиях
4. Анализирует успешные и провальные токены
5. Находит статистические паттерны
6. Генерирует оптимальные настройки alert-фильтров

## Структура проекта

```
/workspace
├── src/
│   ├── collectors/      # Сбор данных (WebSocket, API, парсинг)
│   ├── models/          # Модели данных (Token, Snapshot, Lifecycle)
│   ├── analytics/       # Анализ и статистика
│   ├── generators/      # Генерация alert-фильтров
│   ├── api/             # REST API и WebSocket endpoints
│   └── utils/           # Утилиты и вспомогательные функции
├── config/              # Конфигурационные файлы
├── data/                # Локальное хранилище данных
├── tests/               # Тесты
└── README.md
```

## Технологии

- **Backend**: Python 3.10+
- **Database**: PostgreSQL + TimescaleDB
- **Libraries**: pandas, numpy, scikit-learn, sqlalchemy, asyncio, websocket-client
- **Frontend**: Web UI (React/Vue - опционально)

## Установка

```bash
pip install -r requirements.txt
```

## Запуск

```bash
python src/main.py
```

## Компоненты системы

### Collectors
- `pumpfun_collector.py` - сбор данных с Pump.fun
- `raydium_collector.py` - сбор данных с Raydium
- `fasol_collector.py` - интеграция с Fasol Trade

### Models
- `token.py` - модель токена
- `snapshot.py` - снимок состояния
- `lifecycle.py` - жизненный цикл
- `classification.py` - классификация успешности

### Analytics
- `statistics.py` - базовая статистика
- `correlation.py` - корреляционный анализ
- `pattern_finder.py` - поиск паттернов
- `velocity.py` - скоростные метрики
- `anti_scam.py` - Anti-Scam анализ

### Generators
- `alert_generator.py` - генерация alert-фильтров
- `backtester.py` - тестирование на истории

## Классификация токенов

- **Rug**: liquidity removed или падение >90%
- **Weak**: ATH < x1.5
- **Medium**: x1.5–x3
- **Strong**: x3–x10
- **Moonshot**: x10+

## Лицензия

MIT
