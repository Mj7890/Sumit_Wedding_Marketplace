from django.db import migrations


class Migration(migrations.Migration):
    """
    Detaches modular models (accounts, orders, digital_videos) from the cards app
    migration state ONLY (database_operations=[]), preserving existing SQLite tables untouched.
    """

    dependencies = [
        ('cards', '0006_videoproject_render_progress_and_more'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.DeleteModel(name='GuestRSVP'),
                migrations.DeleteModel(name='VideoProject'),
                migrations.DeleteModel(name='VideoTemplate'),
                migrations.DeleteModel(name='OrderItem'),
                migrations.DeleteModel(name='CartItem'),
                migrations.DeleteModel(name='Order'),
                migrations.DeleteModel(name='PrinterCardOrder'),
                migrations.DeleteModel(name='EmailOTP'),
            ],
            database_operations=[],
        ),
    ]
