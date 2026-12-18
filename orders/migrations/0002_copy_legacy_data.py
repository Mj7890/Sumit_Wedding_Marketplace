from django.db import migrations


def copy_legacy_orders(apps, schema_editor):
    existing_tables = schema_editor.connection.introspection.table_names()
    with schema_editor.connection.cursor() as cursor:
        if 'cards_cartitem' in existing_tables and 'orders_cartitem' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM orders_cartitem')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO orders_cartitem (id, quantity, added_at, card_id, customization_id, user_id)
                    SELECT id, quantity, added_at, card_id, customization_id, user_id
                    FROM cards_cartitem
                    """
                )

        if 'cards_order' in existing_tables and 'orders_order' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM orders_order')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO orders_order (id, status, total, created_at, updated_at, user_id)
                    SELECT id, status, total, created_at, updated_at, user_id
                    FROM cards_order
                    """
                )

        if 'cards_orderitem' in existing_tables and 'orders_orderitem' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM orders_orderitem')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO orders_orderitem (id, quantity, price, card_id, customization_id, order_id)
                    SELECT id, quantity, price, card_id, customization_id, order_id
                    FROM cards_orderitem
                    """
                )

        if 'cards_printercardorder' in existing_tables and 'orders_printercardorder' in existing_tables:
            cursor.execute('SELECT COUNT(*) FROM orders_printercardorder')
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """
                    INSERT INTO orders_printercardorder (
                        id, card_type, status,
                        primary_name, primary_father_name, primary_dada_name, primary_address,
                        secondary_name, secondary_father_name, secondary_address,
                        sagaai_date, sagaai_time, sagaai_preetibhoj,
                        shaadi_date, barat_swagat, shaadi_preetibhoj, vivah_sthal,
                        ghudchadi_time, barat_prasthan, barat_destination,
                        reception_date, reception_preetibhoj, reception_sthal,
                        extra_info, bal_aakanksha, phone, darshanaabhilashi, vineet,
                        created_at, updated_at, user_id
                    )
                    SELECT
                        id, card_type, status,
                        primary_name, primary_father_name, primary_dada_name, primary_address,
                        secondary_name, secondary_father_name, secondary_address,
                        sagaai_date, sagaai_time, sagaai_preetibhoj,
                        shaadi_date, barat_swagat, shaadi_preetibhoj, vivah_sthal,
                        ghudchadi_time, barat_prasthan, barat_destination,
                        reception_date, reception_preetibhoj, reception_sthal,
                        extra_info, bal_aakanksha, phone, darshanaabhilashi, vineet,
                        created_at, updated_at, user_id
                    FROM cards_printercardorder
                    """
                )


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0001_initial'),
        ('cards', '0007_detach_modular_models'),
    ]

    operations = [
        migrations.RunPython(copy_legacy_orders, migrations.RunPython.noop),
    ]
