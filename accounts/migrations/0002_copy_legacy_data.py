from django.db import migrations


def copy_legacy_email_otp(apps, schema_editor):
    existing_tables = schema_editor.connection.introspection.table_names()
    if 'cards_emailotp' not in existing_tables or 'accounts_emailotp' not in existing_tables:
        return

    with schema_editor.connection.cursor() as cursor:
        cursor.execute('SELECT COUNT(*) FROM accounts_emailotp')
        if cursor.fetchone()[0] > 0:
            return
        cursor.execute(
            """
            INSERT INTO accounts_emailotp (id, email, otp, is_verified, created_at, expires_at)
            SELECT id, email, otp, is_verified, created_at, expires_at
            FROM cards_emailotp
            """
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0001_initial'),
        ('cards', '0007_detach_modular_models'),
    ]

    operations = [
        migrations.RunPython(copy_legacy_email_otp, migrations.RunPython.noop),
    ]
