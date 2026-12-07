# Database migrations

```bash
python -m scripts.database_setup
python -m scripts.database_migration.migrate
```

`database_setup` creates tables and the version row; `migrate` applies every migration after the stored version.

## Adding one
Only for changes to existing tables (new tables come from `scripts/database_setup.py`).

1. `migrate_<N>_to_<M>.py` with `def run(db: PostgresqlDatabase) -> int` returning the new version
2. Register it in `migrate.py`'s `migrations`, keyed by `<N>`
3. Bump `version` in `scripts/database_setup.py`
