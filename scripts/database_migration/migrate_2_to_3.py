from peewee import PostgresqlDatabase


def run(db: PostgresqlDatabase) -> int:
    db.execute_sql(
        'ALTER TABLE "connect_with_password" '
        'ADD COLUMN IF NOT EXISTS "passwordHash" text'
    )
    db.execute_sql(
        'ALTER TABLE "connect_with_password" '
        'ADD COLUMN IF NOT EXISTS "linkageCode" text'
    )
    db.execute_sql(
        'ALTER TABLE "connect_with_password" '
        'ADD COLUMN IF NOT EXISTS "confirmationCode" text'
    )
    db.execute_sql(
        'ALTER TABLE "connect_with_password" '
        'ADD COLUMN IF NOT EXISTS "confirmationExpiresAt" bigint NOT NULL DEFAULT 0'
    )
    db.execute_sql(
        'DELETE FROM "connect_with_password" a USING "connect_with_password" b '
        'WHERE a."userId" = b."userId" AND a."rowId" < b."rowId"'
    )
    db.execute_sql(
        'CREATE UNIQUE INDEX IF NOT EXISTS "connectwithpassword_userId_unique" '
        'ON "connect_with_password" ("userId")'
    )
    db.execute_sql(
        'CREATE UNIQUE INDEX IF NOT EXISTS "connectwithpassword_linkageCode_unique" '
        'ON "connect_with_password" ("linkageCode") WHERE "linkageCode" IS NOT NULL'
    )
    return 3
